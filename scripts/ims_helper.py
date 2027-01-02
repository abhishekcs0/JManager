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
  /usr/bin/perl - "$BR" <<'EOFPERL'
    use strict; use warnings;
    my $f = $ARGV[0];
    open my $in, "<", $f or exit 0;
    local $/; my $txt = <$in>; close $in;
    my $orig = $txt;

    if ($txt !~ /JM_BOOT_ELEVATED/) {{
      my $elev = <<'ELEV';
# Auto-elevate via systemd-run when invoked without CAP_SYS_ADMIN
CAP_CHECK=$(awk '/^CapEff:/{{print $2}}' /proc/self/status 2>/dev/null)
SYSRUN=$(command -v systemd-run 2>/dev/null)
if [ -n "$CAP_CHECK" ] && [ "${{JM_BOOT_ELEVATED:-0}}" != "1" ] && [ -n "$SYSRUN" ]; then
  if ! perl -e 'exit((hex($ARGV[0]) & 0x200000) ? 0 : 1)' "$CAP_CHECK" 2>/dev/null; then
    exec "$SYSRUN" --unit="jodu-boot-restore-$$" --wait --setenv=JM_BOOT_ELEVATED=1 /bin/sh "$0" "$@"
  fi
fi
ELEV
      $txt =~ s/^(\#\!\/bin\/sh[^\n]*\n(?:\#[^\n]*\n)*)/$1$elev/s;
    }}

    if ($txt !~ /custom-telnetd23/) {{
      my $s7 = <<'EOFS7';
# 7. Root Telnet on port 23 (via busybox telnetd + tel_auth.pl) & backup :8023
if netstat -tlnp 2>/dev/null | grep ':23 ' | grep -q 'xinetd'; then
  uci_restful -r /restful/engtool/telnet_enb PUT '{{"enable":"0"}}' >/dev/null 2>&1
  sleep 1
fi
SYSRUN=${{SYSRUN:-$(command -v systemd-run 2>/dev/null)}}
if ! netstat -tlnp 2>/dev/null | grep ':23 ' | grep -q 'busybox'; then
  if [ -x /data/data_persist/tel_auth.pl ]; then
    if [ -n "$SYSRUN" ] && [ "$HAS_SYSADMIN" -eq 1 ]; then
      systemctl reset-failed custom-telnetd23 2>/dev/null || true
      systemctl stop custom-telnetd23 2>/dev/null || true
      "$SYSRUN" --unit=custom-telnetd23 --property=Restart=always --property=RestartSec=5 --property=KillMode=process /bin/busybox telnetd -F -l /data/data_persist/tel_auth.pl -p 23 >/dev/null 2>&1
    else
      busybox telnetd -l /data/data_persist/tel_auth.pl -p 23 2>/dev/null
    fi
  fi
fi
if ! netstat -tlnp 2>/dev/null | grep ':8023 ' | grep -q 'busybox'; then
  if [ -n "$SYSRUN" ] && [ "$HAS_SYSADMIN" -eq 1 ]; then
    systemctl reset-failed custom-telnetd8023 2>/dev/null || true
    systemctl stop custom-telnetd8023 2>/dev/null || true
    "$SYSRUN" --unit=custom-telnetd8023 --property=Restart=always --property=RestartSec=5 --property=KillMode=process /bin/busybox telnetd -F -l /bin/sh -p 8023 >/dev/null 2>&1
  else
    busybox telnetd -l /bin/sh -p 8023 2>/dev/null
  fi
fi
EOFS7
      chomp $s7;
      $txt =~ s/# 7\. Root Telnet on port 23.*?busybox telnetd -l \/bin\/sh -p 8023 2>\/dev\/null\nfi/$s7/s;
    }}

    if ($txt !~ /custom-sshd/) {{
      my $sshd_blk = <<'EOFSSHD_SUP';
    SYSRUN=${{SYSRUN:-$(command -v systemd-run 2>/dev/null)}}
    if [ -n "$SYSRUN" ]; then
      systemctl reset-failed custom-sshd 2>/dev/null || true
      systemctl stop custom-sshd 2>/dev/null || true
      "$SYSRUN" --unit=custom-sshd --property=Restart=always --property=RestartSec=5 /usr/sbin/sshd -D -f /data/data_persist/sshd/sshd_config >/dev/null 2>&1
    else
      /usr/sbin/sshd -f /data/data_persist/sshd/sshd_config
    fi
EOFSSHD_SUP
      $txt =~ s/^\s*\/usr\/sbin\/sshd -f \/data\/data_persist\/sshd\/sshd_config\n/$sshd_blk/m;
    }}

    if ($txt !~ /data_persist\/ims\/jodu-ims/) {{
      my $blk = <<'IMSBLK';
# 8b. On-device VoWiFi IMS + LAN SIP daemon (/data/data_persist/ims/jodu-ims)
SYSRUN=${{SYSRUN:-$(command -v systemd-run 2>/dev/null)}}
if [ -x /data/data_persist/ims/jodu-ims ]; then
  if ! netstat -tln 2>/dev/null | grep -q ':8781 ' || ! ps w | grep -q "[d]ata_persist/ims/jodu-ims"; then
    if [ -n "$SYSRUN" ]; then
      systemctl reset-failed jodu-ims 2>/dev/null || true
      systemctl stop jodu-ims 2>/dev/null || true
      "$SYSRUN" --unit=jodu-ims --property=Restart=always --property=RestartSec=5 /bin/sh -c ': > /tmp/jodu-ims.log; exec /data/data_persist/ims/jodu-ims >> /tmp/jodu-ims.log 2>&1' >/dev/null 2>&1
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
EOFPERL
fi

BG=/data/data_persist/boot_guard.sh
if [ -f "$BG" ]; then
  BG_OUT=$(/usr/bin/perl - "$BG" <<'EOFBG'
    use strict; use warnings;
    my $f = $ARGV[0];
    open my $in, "<", $f or exit 0;
    local $/; my $txt = <$in>; close $in;
    my $orig = $txt;

    if ($txt !~ /JM_GUARD_ELEVATED/) {{
      my $gelev = <<'GELEV';
# Self-elevate into an independent systemd unit so lighttpd httpd_t caps never restrict watchdog checks
CAP_CHECK=$(awk '/^CapEff:/{{print $2}}' /proc/self/status 2>/dev/null)
SYSRUN=$(command -v systemd-run 2>/dev/null)
if [ -n "$CAP_CHECK" ] && [ "${{JM_GUARD_ELEVATED:-0}}" != "1" ] && [ -n "$SYSRUN" ]; then
  if ! perl -e 'exit((hex($ARGV[0]) & 0x200000) ? 0 : 1)' "$CAP_CHECK" 2>/dev/null; then
    if ! systemctl is-active jodu-boot-guard >/dev/null 2>&1; then
      systemctl reset-failed jodu-boot-guard 2>/dev/null || true
      exec "$SYSRUN" --unit=jodu-boot-guard --property=Restart=always --property=RestartSec=10 --setenv=JM_GUARD_ELEVATED=1 /bin/sh "$0" "$@"
    fi
    exit 0
  fi
fi

GELEV
      if ($txt !~ s/^(echo \$\$ > "\$PIDF"\n)/$gelev$1/m) {{
        $txt =~ s/^(\#\!\/bin\/sh[^\n]*\n(?:\#[^\n]*\n)*)/$1$gelev/s;
      }}
    }}

    if ($txt =~ /netstat -tlnp[^;\n]*:23/) {{
      $txt =~ s/^(\s*if )! netstat -tlnp 2>\/dev\/null \| grep ':23 ' \| grep -q 'busybox';( then\n)/${{1}}! netstat -tln 2>\/dev\/null | grep -q ':23 ' || ! ps w | grep -q '[b]usybox.*telnetd.*-p 23';$2/m;
    }}

    if ($txt !~ /:8781 /) {{
      my $chk = "  elif [ -x /data/data_persist/ims/jodu-ims ] && ! netstat -tln 2>/dev/null | grep -q ':8781 '; then\n    NEED_RESTORE=1\n";
      $txt =~ s/(^\s*fi\s*\n\s*if \[ "\$NEED_RESTORE" -eq 1 \];)/$chk$1/m;
    }}

    if ($txt !~ /ata_persist\/sshd\/sshd_config/) {{
      my $schk = "  elif ! ps w | grep -q \"[d]ata_persist/sshd/sshd_config\"; then\n    NEED_RESTORE=1\n";
      $txt =~ s/(^\s*fi\s*\n\s*if \[ "\$NEED_RESTORE" -eq 1 \];)/$schk$1/m;
    }}

    if ($txt !~ /CLAT_HEAL/) {{
      $txt =~ s/(^TICK=0\n)/${{1}}V4_STUCK_CNT=0\nLAST_CLAT_HEAL_UP=0\nCLAT_HEAL_TRIES=0\n/m;
      my $clat = <<'EOFCLAT';
      # CLAT_HEAL: Auto-recover post-powercut stuck IPv6-only PDN (router mode, no default IPv4 route / CLAT)
      if ip route 2>/dev/null | grep -q '^default '; then
        V4_STUCK_CNT=0
        CLAT_HEAL_TRIES=0
      else
        CLAT_COND=0
        if uci_restful -r /restful/CoreM/opmode GET 2>/dev/null | grep -q '"mode":"1"'; then
          if uci_restful -r /restful/lte/airplane_mode GET 2>/dev/null | grep -q '"enable":"0"'; then
            if uci_restful -r /restful/qcmap/v6_internet_info GET 2>/dev/null | grep -q '"connect_status":"0"'; then
              V4_STAT=$(uci_restful -r /restful/qcmap/v4_internet_info GET 2>/dev/null)
              if echo "$V4_STAT" | grep -q '"connect_status":"3"' && echo "$V4_STAT" | grep -q '"clat_capable":"0"'; then
                CLAT_COND=1
              fi
            fi
          fi
        fi
        if [ "$CLAT_COND" -eq 1 ]; then
          V4_STUCK_CNT=$((V4_STUCK_CNT + 1))
          NOW_UP=$(cut -d. -f1 /proc/uptime 2>/dev/null || echo 0)
          [ "$NOW_UP" -eq "$NOW_UP" ] 2>/dev/null || NOW_UP=0
          UP_DIFF=$((NOW_UP - LAST_CLAT_HEAL_UP))
          CAN_HEAL=0
          [ "$LAST_CLAT_HEAL_UP" -eq 0 ] && CAN_HEAL=1
          [ "$UP_DIFF" -ge 600 ] && CAN_HEAL=1
          if [ "$V4_STUCK_CNT" -ge 3 ] && [ "$CLAT_HEAL_TRIES" -lt 3 ] && [ "$CAN_HEAL" -eq 1 ]; then
            echo "$(date) [up=${{NOW_UP}}s try=$((CLAT_HEAL_TRIES + 1))] Stuck IPv6-only/no-CLAT detected; cycling airplane_mode" >> /tmp/clat_heal.log
            uci_restful -r /restful/lte/airplane_mode PUT '{{"enable":"1"}}' >/dev/null 2>&1
            sleep 4
            uci_restful -r /restful/lte/airplane_mode PUT '{{"enable":"0"}}' >/dev/null 2>&1
            LAST_CLAT_HEAL_UP="$NOW_UP"
            CLAT_HEAL_TRIES=$((CLAT_HEAL_TRIES + 1))
            V4_STUCK_CNT=0
          fi
        else
          V4_STUCK_CNT=0
        fi
      fi
EOFCLAT
      $txt =~ s/(^\s*uci_restful -r \/restful\/engtool\/ssh_enb PUT '\{{"enable":"1"\}}' >\/dev\/null 2>&1\n\s*fi\n)/$1$clat/m;
    }}

    if ($txt ne $orig) {{
      open my $out, ">", "$f.tmp" or exit 1;
      print $out $txt; close $out;
      chmod 0755, "$f.tmp";
      rename "$f.tmp", $f;
      print "BOOT_GUARD_UPDATED\n";
    }} else {{
      print "BOOT_GUARD_OK\n";
    }}
EOFBG
)
  printf '%s\n' "$BG_OUT"
  if printf '%s\n' "$BG_OUT" | grep -q "BOOT_GUARD_UPDATED"; then
    if [ -n "$SYSRUN" ] && systemctl is-active jodu-boot-guard >/dev/null 2>&1; then
      systemctl restart jodu-boot-guard 2>/dev/null || true
    else
      SETSID=$(command -v setsid 2>/dev/null || true)
      if [ -n "$SETSID" ] && [ -f /tmp/boot_guard.pid ]; then
        OLDPID=$(cat /tmp/boot_guard.pid 2>/dev/null || true)
        [ -n "$OLDPID" ] && kill "$OLDPID" 2>/dev/null || true
        "$SETSID" /bin/sh "$BG" </dev/null >/dev/null 2>&1 &
      fi
    fi
  fi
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
