#!/bin/sh
# On-device POSIX installer for JManager (copy dist/jmanager.cgi + this script via scp)
# Usage: sh install_local.sh [target_cgi_path] [src_cgi]

set -eu
TARGET="${1:-/data/lighttpd/cgi-bin/status.sh}"
SRC="${2:-./jmanager.cgi}"

if [ ! -f "$SRC" ]; then
  echo "Error: Source CGI not found at $SRC"
  exit 1
fi

if command -v perl >/dev/null 2>&1; then
  perl -c "$SRC"
else
  echo "Error: Perl 5 is required on the device."
  exit 1
fi

mkdir -p "$(dirname "$TARGET")"
if [ -f "$TARGET" ] && ! grep -q "JManager Core CGI Engine" "$TARGET" 2>/dev/null; then
  cp -f "$TARGET" "${TARGET}.bak"
  echo "[+] Backed up existing CGI to ${TARGET}.bak"
fi

cp -f "$SRC" "${TARGET}.tmp"
chmod 0755 "${TARGET}.tmp"
mv -f "${TARGET}.tmp" "$TARGET"
echo "[+] Installed JManager cleanly to $TARGET"
