#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Beginner-friendly installer: builds JManager and pushes it over USB ADB.
Verifies `perl -c` on the device before replacing target CGI path.
"""

import argparse
import hashlib
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build import build  # noqa: E402
from ims_helper import (  # noqa: E402
    IMS_REMOTE_BIN,
    IMS_REMOTE_DIR,
    build_ims_setup_script,
    ensure_ims_binary,
    profile_needs_ims,
)


def run_adb(serial: str | None, *args: str) -> subprocess.CompletedProcess:
    cmd = ["adb"]
    if serial:
        cmd.extend(["-s", serial])
    cmd.extend(args)
    return subprocess.run(cmd, capture_output=True, text=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build & install JManager onto an ODU via USB ADB")
    ap.add_argument("--serial", default=None, help="ADB device serial (optional if only one attached)")
    ap.add_argument("--profile", default="jodu52040", help="Device profile name (default: jodu52040)")
    ap.add_argument("--target-cgi", default="/data/lighttpd/cgi-bin/status.sh", help="Target CGI path on ODU")
    ap.add_argument("--target-persist", default="/data/data_persist/jmanager.sh", help="Persistent copy path (or blank)")
    ap.add_argument("--cgi-uid", type=int, default=1000, help="Owner UID for CGI file (-1 keeps root)")
    ap.add_argument("--skip-ims", action="store_true", help="Skip automatic install of on-device VoWiFi/SMS daemon (jodu-ims)")
    ap.add_argument("--ims-bin", default=None, help="Optional local prebuilt ARMv7 jodu-ims binary path")
    args = ap.parse_args()

    out_path = ROOT / "dist" / "jmanager.cgi"
    print(f"[*] Building JManager ({args.profile})...")
    build(args.profile, out_path, check_syntax=True)
    sha = hashlib.sha256(out_path.read_bytes()).hexdigest()

    need_ims = (not args.skip_ims) and profile_needs_ims(ROOT, args.profile)
    ims_path, ims_sha = (ensure_ims_binary(ROOT / "dist", args.ims_bin) if need_ims else (None, ""))

    dev_chk = run_adb(args.serial, "devices")
    if "device" not in dev_chk.stdout.replace("List of devices attached", ""):
        print("[x] No ADB device connected. Enable USB ADB window or plug in ODU.")
        return 1

    stage = "/tmp/jmanager.cgi.stage"
    print(f"[*] Pushing {out_path.name} to {stage}...")
    p = run_adb(args.serial, "push", str(out_path), stage)
    if p.returncode != 0:
        print(p.stdout, p.stderr)
        return 1

    verify_cmd = f"sha256sum '{stage}' && perl -c '{stage}' 2>&1"
    v = run_adb(args.serial, "shell", verify_cmd)
    if sha not in v.stdout or "syntax OK" not in v.stdout:
        run_adb(args.serial, "shell", f"rm -f '{stage}'")
        print("[x] On-device verification failed:\n", v.stdout, v.stderr)
        return 1
    print("[+] On-device SHA-256 and `perl -c` passed.")

    persist_cmd = ""
    if args.target_persist:
        persist_cmd = f"mkdir -p \"$(dirname '{args.target_persist}')\" && cp -f '{stage}' '{args.target_persist}' && chmod 0755 '{args.target_persist}' && "

    uid_cmd = f"chown {args.cgi_uid}:0 '{args.target_cgi}.tmp' && " if args.cgi_uid >= 0 else ""
    install_cmd = (
        f"mkdir -p \"$(dirname '{args.target_cgi}')\" && "
        f"if [ -f '{args.target_cgi}' ] && ! grep -q 'JManager Core CGI Engine' '{args.target_cgi}' 2>/dev/null; then cp -f '{args.target_cgi}' '{args.target_cgi}.bak'; fi && "
        f"{persist_cmd}"
        f"cp -f '{stage}' '{args.target_cgi}.tmp' && chmod 0755 '{args.target_cgi}.tmp' && "
        f"{uid_cmd}mv -f '{args.target_cgi}.tmp' '{args.target_cgi}' && rm -f '{stage}' && echo INSTALL_OK"
    )
    ins = run_adb(args.serial, "shell", install_cmd)
    print(ins.stdout.strip())
    if "INSTALL_OK" not in ins.stdout:
        print(ins.stderr)
        return 1

    print(f"[+] Installed JManager cleanly to {args.target_cgi}")

    if need_ims and ims_path is not None:
        print("[*] Checking on-device VoWiFi Calling & SMS daemon (jodu-ims)...")
        cur_chk = run_adb(args.serial, "shell", f"sha256sum '{IMS_REMOTE_BIN}' 2>/dev/null || true")
        ims_updated = False
        if ims_sha in cur_chk.stdout:
            print(f"[+] jodu-ims already up-to-date on ODU (sha256={ims_sha[:12]}...)")
        else:
            run_adb(args.serial, "shell", f"mkdir -p '{IMS_REMOTE_DIR}'")
            print(f"[*] Pushing {ims_path.name} ({ims_path.stat().st_size // 1024} KiB) to {IMS_REMOTE_BIN}.tmp...")
            up = run_adb(args.serial, "push", str(ims_path), f"{IMS_REMOTE_BIN}.tmp")
            if up.returncode != 0:
                print(up.stdout, up.stderr)
                return 1
            v_ims = run_adb(args.serial, "shell", f"sha256sum '{IMS_REMOTE_BIN}.tmp' 2>/dev/null")
            if ims_sha not in v_ims.stdout:
                run_adb(args.serial, "shell", f"rm -f '{IMS_REMOTE_BIN}.tmp'")
                print("[x] On-device jodu-ims SHA-256 verification failed:\n", v_ims.stdout)
                return 1
            run_adb(args.serial, "shell", f"chmod 0755 '{IMS_REMOTE_BIN}.tmp' && mv -f '{IMS_REMOTE_BIN}.tmp' '{IMS_REMOTE_BIN}'")
            print("[+] jodu-ims binary installed and verified.")
            ims_updated = True

        with tempfile.NamedTemporaryFile("w", suffix=".sh", encoding="utf-8", delete=False) as tf:
            tf.write(build_ims_setup_script(force_restart=ims_updated))
            hook_local = tf.name
        try:
            run_adb(args.serial, "push", hook_local, "/tmp/jm_ims_hook.sh")
            hr = run_adb(args.serial, "shell", "chmod 0755 /tmp/jm_ims_hook.sh && sh /tmp/jm_ims_hook.sh; rm -f /tmp/jm_ims_hook.sh")
            if "IMS_READY" in hr.stdout:
                print("[+] VoWiFi Calling & SMS daemon (jodu-ims) is RUNNING and boot-persistent.")
            else:
                print("[!] jodu-ims started (waiting for SIM/IMS initialization):\n" + hr.stdout.strip())
        finally:
            if os.path.exists(hook_local):
                os.unlink(hook_local)

    return 0


if __name__ == "__main__":
    sys.exit(main())
