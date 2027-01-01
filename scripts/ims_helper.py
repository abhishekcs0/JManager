#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shared helper for JManager installers (Telnet & USB ADB):
  - Downloads and SHA-256-verifies the static ARMv7 `jodu-ims` release binary
  - Generates the idempotent on-device setup hook to install/start `jodu-ims`
    and preserve it across reboots inside JODU52040 `boot_restore.sh` & `boot_guard.sh`
"""

import base64
import hashlib
import pathlib
import re
import urllib.request

IMS_VERSION = "v1.0.0"
IMS_BIN_NAME = "jodu-ims-armv7"
IMS_BASE_URL = f"https://github.com/abhishekcs0/jodu-ims/releases/download/{IMS_VERSION}"
IMS_BIN_URL = f"{IMS_BASE_URL}/{IMS_BIN_NAME}"
IMS_SHA_URL = f"{IMS_BASE_URL}/{IMS_BIN_NAME}.sha256"

IMS_REMOTE_DIR = "/data/data_persist/ims"
IMS_REMOTE_BIN = "/data/data_persist/ims/jodu-ims"


def profile_needs_ims(root: pathlib.Path, profile_name: str) -> bool:
    """Return True when the target profile configures an on-device IMS daemon."""
    pf = root / "profiles" / f"{profile_name}.pl"
    if not pf.is_file():
        return False
    txt = pf.read_text(encoding="utf-8", errors="replace")
    has_api = bool(re.search(r"ims_api\s*=>\s*'[^']+'", txt))
    has_vowifi = bool(re.search(r"vowifi\s*=>\s*1\b", txt))
    return has_api and has_vowifi


def _download_bytes(url: str, label: str = "") -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "JManager-Installer/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        chunks = []
        done = 0
        last_pct = -1
        while True:
            buf = resp.read(65536)
            if not buf:
                break
            chunks.append(buf)
            done += len(buf)
            if total > 0 and label:
                pct = int(done * 100 / total)
                if pct >= last_pct + 20 or done == total:
                    print(f"    {label}: {pct}% ({done // 1024} / {total // 1024} KiB)")
                    last_pct = pct
        return b"".join(chunks)


def ensure_ims_binary(dist_dir: pathlib.Path, local_bin: str | None = None) -> tuple[pathlib.Path, str]:
    """
    Locate or download the static ARMv7 jodu-ims binary and return (path, sha256_hex).
    Caches downloaded binary in dist/ so repeat runs do not re-download.
    """
    dist_dir.mkdir(parents=True, exist_ok=True)
    if local_bin:
        p = pathlib.Path(local_bin).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Specified --ims-bin not found: {p}")
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        return p, sha

    cached = dist_dir / IMS_BIN_NAME
    cached_sha_file = dist_dir / f"{IMS_BIN_NAME}.sha256"

    expected_sha = ""
    try:
        sha_txt = _download_bytes(IMS_SHA_URL).decode("utf-8", "replace").strip()
        m = re.search(r"\b([0-9a-fA-F]{64})\b", sha_txt)
        if m:
            expected_sha = m.group(1).lower()
    except Exception as exc:
        if cached.is_file():
            sha = hashlib.sha256(cached.read_bytes()).hexdigest()
            print(f"[!] Could not reach GitHub for {IMS_BIN_NAME} checksum ({exc}); using cached {cached.name}")
            return cached, sha
        raise RuntimeError(
            f"Failed to download jodu-ims checksum from {IMS_SHA_URL}: {exc}\n"
            "Ensure internet access on your PC, pass --ims-bin <path>, or pass --skip-ims."
        ) from exc

    if cached.is_file():
        have_sha = hashlib.sha256(cached.read_bytes()).hexdigest()
        if not expected_sha or have_sha == expected_sha:
            return cached, have_sha

    print(f"[*] Downloading jodu-ims ({IMS_VERSION}) for on-device VoWiFi Calling & SMS...")
    raw = _download_bytes(IMS_BIN_URL, label=IMS_BIN_NAME)
    got_sha = hashlib.sha256(raw).hexdigest()
    if expected_sha and got_sha != expected_sha:
        raise RuntimeError(f"SHA-256 mismatch for downloaded {IMS_BIN_NAME}: got {got_sha}, expected {expected_sha}")

    tmp = dist_dir / f"{IMS_BIN_NAME}.tmp"
    tmp.write_bytes(raw)
    tmp.replace(cached)
    cached_sha_file.write_text(f"{got_sha}  {IMS_BIN_NAME}\n", encoding="utf-8")
    print(f"[+] Verified {cached.name} ({len(raw)} bytes, sha256={got_sha[:12]}...)")
    return cached, got_sha


def build_ims_setup_script(force_restart: bool) -> str:
    """
    Build an idempotent on-device POSIX /bin/sh helper script to:
      1. Wire jodu-ims into /data/data_persist/boot_restore.sh & boot_guard.sh (if present)
      2. Start or restart jodu-ims under systemd-run (or setsid fallback)
      3. Report loopback HTTP :8781 readiness
    """
    restart_flag = "1" if force_restart else "0"
    return rf"""#!/bin/sh
set -u
IMS_BIN="{IMS_REMOTE_BIN}"
RESTART="{restart_flag}"
SYSRUN=$(command -v systemd-run 2>/dev/null)

# 1. Idempotently wire reboot persistence into boot_restore.sh & boot_guard.sh (if toolkit installed)
BR=/data/data_persist/boot_restore.sh
if [ -f "$BR" ]; then
  /usr/bin/perl -e '
    use strict; use warnings;
    my $f = $ARGV[0];
    open my $in, "<", $f or exit 0;
    local $/; my $txt = <$in>; close $in;
    my $orig = $txt;

    if ($txt !~ /JM_BOOT_ELEVATED/) {{
      my $elev = <<'\''ELEV'\'';
# Auto-elevate via systemd-run when invoked without CAP_SYS_ADMIN
CAP_CHECK=$(awk '\''/^CapEff:/{{print $2}}'\'' /proc/self/status 2>/dev/null)
SYSRUN=$(command -v systemd-run 2>/dev/null)
if [ -n "$CAP_CHECK" ] && [ "${{JM_BOOT_ELEVATED:-0}}" != "1" ] && [ -n "$SYSRUN" ]; then
  if ! perl -e '\''exit((hex($ARGV[0]) & 0x200000) ? 0 : 1)'\'' "$CAP_CHECK" 2>/dev/null; then
    exec "$SYSRUN" --unit="jodu-boot-restore-$$" --wait --setenv=JM_BOOT_ELEVATED=1 /bin/sh "$0" "$@"
  fi
fi
ELEV
      $txt =~ s/^(\#\!\/bin\/sh[^\n]*\n(?:\#[^\n]*\n)*)/$1$elev/s;
    }}

    if ($txt !~ /data_persist\/ims\/jodu-ims/) {{
      my $blk = <<'\''IMSBLK'\'';
# 8b. On-device VoWiFi IMS + LAN SIP daemon (/data/data_persist/ims/jodu-ims)
SYSRUN=${{SYSRUN:-$(command -v systemd-run 2>/dev/null)}}
if [ -x /data/data_persist/ims/jodu-ims ]; then
  if ! netstat -tln 2>/dev/null | grep -q '\'':8781 '\'' || ! ps w | grep -q "[d]ata_persist/ims/jodu-ims"; then
    if [ -n "$SYSRUN" ]; then
      systemctl reset-failed jodu-ims 2>/dev/null || true
      systemctl stop jodu-ims 2>/dev/null || true
      "$SYSRUN" --unit=jodu-ims --property=Restart=always --property=RestartSec=5 /bin/sh -c '\'': > /tmp/jodu-ims.log; exec /data/data_persist/ims/jodu-ims >> /tmp/jodu-ims.log 2>&1'\'' >/dev/null 2>&1
    else
      /data/data_persist/ims/jodu-ims >> /tmp/jodu-ims.log 2>&1 &
    fi
  fi
fi

IMSBLK
      if ($txt !~ s/(^\# 9\. Ensure lighttpd)/$blk$1/m && $txt !~ s/(^touch \/tmp\/boot_restore_done)/$blk$1/m) {{
        $txt .= "\n" unless $txt =~ /\n$/;
        $txt .= $blk;
      }}
    }}

    if ($txt ne $orig) {{
      open my $out, ">", "$f.tmp" or exit 1;
      print $out $txt; close $out;
      chmod 0755, "$f.tmp";
      rename "$f.tmp", $f;
      print "BOOT_RESTORE_UPDATED\n";
    }} else {{
      print "BOOT_RESTORE_OK\n";
    }}
  ' "$BR"
fi

BG=/data/data_persist/boot_guard.sh
if [ -f "$BG" ]; then
  /usr/bin/perl -e '
    use strict; use warnings;
    my $f = $ARGV[0];
    open my $in, "<", $f or exit 0;
    local $/; my $txt = <$in>; close $in;
    if ($txt !~ /:8781 /) {{
      my $chk = "  elif [ -x /data/data_persist/ims/jodu-ims ] && ! netstat -tln 2>/dev/null | grep -q '\'':8781 '\''; then\n    NEED_RESTORE=1\n";
      if ($txt =~ s/(^\s*fi\s*\n\s*if \[ "\$NEED_RESTORE" -eq 1 \];)/$chk$1/m) {{
        open my $out, ">", "$f.tmp" or exit 1;
        print $out $txt; close $out;
        chmod 0755, "$f.tmp";
        rename "$f.tmp", $f;
        print "BOOT_GUARD_UPDATED\n";
      }}
    }}
  ' "$BG"
fi

# 2. Start or restart jodu-ims now
RUNNING=0
if netstat -tln 2>/dev/null | grep -q ':8781 ' && ps w | grep -q '[d]ata_persist/ims/jodu-ims'; then
  RUNNING=1
fi

if [ "$RESTART" = "1" ] || [ "$RUNNING" = "0" ]; then
  if [ -n "$SYSRUN" ]; then
    systemctl stop jodu-ims 2>/dev/null || true
    systemctl reset-failed jodu-ims 2>/dev/null || true
    pkill -f '/data/data_persist/ims/jodu-ims' 2>/dev/null || true
    "$SYSRUN" --unit=jodu-ims --property=Restart=always --property=RestartSec=5 \
      /bin/sh -c ': > /tmp/jodu-ims.log; exec /data/data_persist/ims/jodu-ims >> /tmp/jodu-ims.log 2>&1' >/dev/null 2>&1
  else
    pkill -f '/data/data_persist/ims/jodu-ims' 2>/dev/null || true
    setsid /bin/sh -c ': > /tmp/jodu-ims.log; exec /data/data_persist/ims/jodu-ims >> /tmp/jodu-ims.log 2>&1' </dev/null >/dev/null 2>&1 &
  fi
fi

# 3. Wait up to 8s for loopback control API (:8781)
I=0
while [ "$I" -lt 8 ]; do
  if /usr/bin/curl -fsS --max-time 2 http://127.0.0.1:8781/status 2>/dev/null | grep -q '"ok":true'; then
    echo "IMS_READY"
    exit 0
  fi
  I=$((I + 1))
  sleep 1
done
echo "IMS_STARTED_CHECK_LOG"
tail -n 10 /tmp/jodu-ims.log 2>/dev/null || true
"""


def encode_b64_lines(raw: bytes) -> str:
    return base64.encodebytes(raw).decode("ascii")
