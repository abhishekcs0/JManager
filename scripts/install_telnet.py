#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Beginner-friendly installer: builds JManager and installs it over Telnet.
Stages in /tmp (works even under capability-restricted root shells),
verifies SHA-256 and `perl -c` on the target ODU, and installs atomically.
Stock web UI (/) is left completely untouched.
"""

import argparse
import base64
import getpass
import hashlib
import pathlib
import re
import select
import socket
import ssl
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build import build  # noqa: E402
from ims_helper import (  # noqa: E402
    IMS_REMOTE_BIN,
    IMS_REMOTE_DIR,
    build_ims_setup_script,
    encode_b64_lines,
    ensure_ims_binary,
    profile_needs_ims,
)

IAC_RE = re.compile(rb"\xff[\xf0-\xff](?:[\x00-\xff]{0,2})")


class TelnetShell:
    def __init__(self, host: str, port: int, user: str, password: str, timeout: int = 10):
        self.s = socket.create_connection((host, port), timeout=timeout)
        self.s.settimeout(0.5)
        self._login(user, password)

    def _read_until(self, pats, secs: int = 12, exact_line: bool = False, initial: bytes = b"") -> str:
        t0, buf = time.time(), bytearray(initial)
        while True:
            txt = IAC_RE.sub(b"", bytes(buf)).decode("utf-8", "replace")
            if exact_line:
                lines = [ln.strip() for ln in txt.splitlines()]
                if any(p in lines for p in pats):
                    return txt
            else:
                if any(p in txt for p in pats):
                    return txt
            if time.time() - t0 >= secs:
                break
            try:
                d = self.s.recv(4096)
                if not d:
                    break
                buf.extend(d)
            except socket.timeout:
                pass
        return IAC_RE.sub(b"", bytes(buf)).decode("utf-8", "replace")

    def _drain(self) -> None:
        self.s.settimeout(0.15)
        try:
            while self.s.recv(4096):
                pass
        except socket.timeout:
            pass
        self.s.settimeout(0.5)

    def _login(self, user: str, password: str) -> None:
        banner = self._read_until(["login:", "# ", "$ "], 8)
        if "login:" in banner:
            self.s.sendall((user + "\n").encode("utf-8"))
            pw_prompt = self._read_until(["Password:", "# ", "$ "], 6)
            if "Password:" in pw_prompt:
                self.s.sendall((password + "\n").encode("utf-8"))
                after = self._read_until(["# ", "$ ", "incorrect", "failed"], 6)
                if "incorrect" in after.lower() or "failed" in after.lower():
                    raise RuntimeError("Telnet authentication failed — check username/password")

    def upload_b64(self, b64_text: str, remote_path: str, wait: int = 30) -> None:
        self.cmd("stty -echo 2>/dev/null || true", wait=5)
        try:
            self._drain()
            tok = f"__JM_UP_{int(time.time() * 1000) % 1000000}__"
            hdr = f"mkdir -p \"$(dirname '{remote_path}')\" && cat <<'EOB64' | base64 -d > '{remote_path}'\n".encode("utf-8")
            body = b64_text.encode("ascii")
            if not body.endswith(b"\n"):
                body += b"\n"
            trl = f"EOB64\nprintf '\\n%s\\n' '{tok}'\n".encode("utf-8")
            full = memoryview(hdr + body + trl)

            rx_buf = bytearray()
            sent = 0
            total = len(full)
            self.s.setblocking(False)
            try:
                deadline = time.time() + max(60.0, float(wait))
                while sent < total:
                    rem = deadline - time.time()
                    if rem <= 0:
                        raise TimeoutError(f"Timed out uploading {total} bytes (sent {sent})")
                    rlist, wlist, _ = select.select([self.s], [self.s], [], min(1.0, rem))
                    if self.s in rlist:
                        try:
                            d = self.s.recv(4096)
                            if not d:
                                raise RuntimeError("Telnet connection closed during upload")
                            rx_buf.extend(d)
                        except BlockingIOError:
                            pass
                    if self.s in wlist:
                        try:
                            n = self.s.send(full[sent:sent + 32768])
                            sent += n
                        except BlockingIOError:
                            pass
            finally:
                self.s.setblocking(True)
                self.s.settimeout(0.5)

            out = self._read_until([tok], secs=wait, exact_line=True, initial=bytes(rx_buf))
            if tok not in [ln.strip() for ln in out.splitlines()]:
                raise TimeoutError(f"Upload timed out:\n{out[-300:]}")
        finally:
            try:
                self.cmd("stty echo 2>/dev/null || true", wait=5)
            except Exception:
                pass

    def cmd(self, shell_cmd: str, wait: int = 20) -> str:
        self._drain()
        tok = f"__JM_DONE_{int(time.time() * 1000) % 1000000}__"
        self.s.sendall((shell_cmd + f"\nprintf '\\n%s\\n' '{tok}'\n").encode("utf-8"))
        out = self._read_until([tok], secs=wait, exact_line=True)
        if tok not in [ln.strip() for ln in out.splitlines()]:
            raise TimeoutError(f"Command timed out waiting for marker:\n{out[-300:]}")
        return out.split(tok, 1)[0]

    def close(self) -> None:
        try:
            self.s.close()
        except OSError:
            pass


def main() -> int:
    ap = argparse.ArgumentParser(description="Build & install JManager onto an ODU over Telnet")
    ap.add_argument("--host", default="192.168.225.1", help="ODU LAN IP (default: 192.168.225.1)")
    ap.add_argument("--port", type=int, default=23, help="Telnet port (default: 23)")
    ap.add_argument("--user", default="root", help="Telnet username (default: root)")
    ap.add_argument("--password", default=None, help="Telnet password (prompts securely if omitted)")
    ap.add_argument("--profile", default="jodu52040", help="Device profile name (default: jodu52040)")
    ap.add_argument("--target-cgi", default="/data/lighttpd/cgi-bin/status.sh", help="Target web CGI path on ODU")
    ap.add_argument("--target-persist", default="/data/data_persist/jmanager.sh", help="Persistent master copy path (or blank to skip)")
    ap.add_argument("--cgi-uid", type=int, default=1000, help="File owner UID for web server CGI (1000 = system on JODU52040, -1 = keep current)")
    ap.add_argument("--no-backup", action="store_true", help="Skip creating .bak backup of existing CGI")
    ap.add_argument("--skip-http", action="store_true", help="Skip final HTTPS/HTTP check after install")
    ap.add_argument("--skip-ims", action="store_true", help="Skip automatic install of on-device VoWiFi/SMS daemon (jodu-ims)")
    ap.add_argument("--ims-bin", default=None, help="Optional local prebuilt ARMv7 jodu-ims binary path")
    args = ap.parse_args()

    out_path = ROOT / "dist" / "jmanager.cgi"
    print(f"[*] Building JManager ({args.profile})...")
    build(args.profile, out_path, check_syntax=True)
    raw = out_path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    b64 = base64.encodebytes(raw).decode("ascii")
    print(f"[+] Built {len(raw)} bytes (sha256={sha})")

    need_ims = (not args.skip_ims) and profile_needs_ims(ROOT, args.profile)
    ims_path, ims_sha = (ensure_ims_binary(ROOT / "dist", args.ims_bin) if need_ims else (None, ""))

    pw = args.password
    if pw is None:
        pw = getpass.getpass(f"Telnet password for {args.user}@{args.host} (press Enter if none): ")

    print(f"[*] Connecting to {args.user}@{args.host}:{args.port} via Telnet...")
    tel = TelnetShell(args.host, args.port, args.user, pw)

    stage_path = "/tmp/jmanager.cgi.stage"
    print(f"[*] Uploading to staging file {stage_path}...")
    tel.upload_b64(b64, stage_path, wait=30)

    chk = tel.cmd(f"sha256sum '{stage_path}' && perl -c '{stage_path}' 2>&1", wait=25)
    if sha not in chk or "syntax OK" not in chk:
        tel.cmd(f"rm -f '{stage_path}'", wait=5)
        raise RuntimeError(f"On-device verification failed!\n{chk}")
    print("[+] On-device SHA-256 and `perl -c` passed.")

    if not args.no_backup:
        tel.cmd(
            f"if [ -f '{args.target_cgi}' ] && ! grep -q 'JManager Core CGI Engine' '{args.target_cgi}' 2>/dev/null; then "
            f"cp -f '{args.target_cgi}' '{args.target_cgi}.bak'; echo BACKUP_OK; fi",
            wait=10,
        )

    if args.target_persist:
        tel.cmd(
            f"mkdir -p \"$(dirname '{args.target_persist}')\" && cp -f '{stage_path}' '{args.target_persist}.tmp' && "
            f"chmod 0755 '{args.target_persist}.tmp' && mv -f '{args.target_persist}.tmp' '{args.target_persist}'",
            wait=10,
        )

    if args.cgi_uid >= 0:
        inst_cmd = (
            f"perl -e '$<={args.cgi_uid};$>={args.cgi_uid};$(={args.cgi_uid};$)={args.cgi_uid}; "
            f"open(my $i,\"<\",\"{stage_path}\") or die $!; local $/; my $d=<$i>; close $i; "
            f"open(my $o,\">\",\"{args.target_cgi}.tmp\") or die $!; print $o $d; close $o; "
            f"chmod(0755,\"{args.target_cgi}.tmp\") or die $!; "
            f"rename(\"{args.target_cgi}.tmp\",\"{args.target_cgi}\") or die $!; "
            f"print \"INSTALL_OK\\n\";' && rm -f '{stage_path}'"
        )
    else:
        inst_cmd = f"mkdir -p \"$(dirname '{args.target_cgi}')\" && chmod 0755 '{stage_path}' && mv -f '{stage_path}' '{args.target_cgi}' && echo INSTALL_OK"

    res = tel.cmd(inst_cmd, wait=15)
    if "INSTALL_OK" not in res:
        tel.close()
        raise RuntimeError(f"Install step failed:\n{res}")
    print(f"[+] Installed atomically to {args.target_cgi}")

    if need_ims and ims_path is not None:
        print("[*] Checking on-device VoWiFi Calling & SMS daemon (jodu-ims)...")
        cur_chk = tel.cmd(f"sha256sum '{IMS_REMOTE_BIN}' 2>/dev/null || true", wait=10)
        ims_updated = False
        if ims_sha in cur_chk:
            print(f"[+] jodu-ims already up-to-date on ODU (sha256={ims_sha[:12]}...)")
        else:
            print(f"[*] Uploading {ims_path.name} ({ims_path.stat().st_size // 1024} KiB) to {IMS_REMOTE_DIR}...")
            ims_b64 = encode_b64_lines(ims_path.read_bytes())
            tel.upload_b64(ims_b64, f"{IMS_REMOTE_BIN}.tmp", wait=120)
            v_ims = tel.cmd(f"sha256sum '{IMS_REMOTE_BIN}.tmp' 2>/dev/null", wait=25)
            if ims_sha not in v_ims:
                tel.cmd(f"rm -f '{IMS_REMOTE_BIN}.tmp'", wait=5)
                tel.close()
                raise RuntimeError(f"On-device jodu-ims SHA-256 verification failed!\n{v_ims}")
            tel.cmd(f"chmod 0755 '{IMS_REMOTE_BIN}.tmp' && mv -f '{IMS_REMOTE_BIN}.tmp' '{IMS_REMOTE_BIN}'", wait=10)
            print("[+] jodu-ims binary installed and verified.")
            ims_updated = True

        hook_b64 = encode_b64_lines(build_ims_setup_script(force_restart=ims_updated).encode("utf-8"))
        tel.upload_b64(hook_b64, "/tmp/jm_ims_hook.sh", wait=20)
        hook_out = tel.cmd("chmod 0755 /tmp/jm_ims_hook.sh && sh /tmp/jm_ims_hook.sh; rm -f /tmp/jm_ims_hook.sh", wait=30)
        if "IMS_READY" in hook_out:
            print("[+] VoWiFi Calling & SMS daemon (jodu-ims) is RUNNING and boot-persistent.")
        else:
            print("[!] jodu-ims started (waiting for SIM/IMS initialization):\n" + hook_out.strip())

    tel.close()

    if not args.skip_http:
        url_tail = "/cgi-bin/" + pathlib.Path(args.target_cgi).name
        ctx = ssl._create_unverified_context()
        for scheme in ("https", "http"):
            test_url = f"{scheme}://{args.host}{url_tail}"
            try:
                req = urllib.request.Request(test_url, headers={"Accept": "text/html"})
                with urllib.request.urlopen(req, context=ctx, timeout=8) as r:
                    html = r.read().decode("utf-8", "replace")
                if r.status == 200 and "JManager" in html:
                    print(f"[+] Live WebUI verified OK: {test_url}")
                    break
            except Exception:
                continue

    return 0


if __name__ == "__main__":
    sys.exit(main())
