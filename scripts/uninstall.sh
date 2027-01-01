#!/bin/sh
# Cleanly removes JManager CGI and restores any .bak backup if present.
# Usage: sh uninstall.sh [target_cgi_path]

set -eu
TARGET="${1:-/data/lighttpd/cgi-bin/status.sh}"
PERSIST="/data/data_persist/jmanager.sh"

if [ -f "${TARGET}.bak" ]; then
  mv -f "${TARGET}.bak" "$TARGET"
  chmod 0755 "$TARGET"
  echo "[+] Restored previous CGI from ${TARGET}.bak"
elif [ -f "$TARGET" ]; then
  rm -f "$TARGET"
  echo "[+] Removed $TARGET"
else
  echo "[!] Nothing installed at $TARGET"
fi

if [ -f "$PERSIST" ]; then
  rm -f "$PERSIST"
  echo "[+] Removed $PERSIST"
fi

rm -f /tmp/jm_* 2>/dev/null || true
echo "[+] Uninstall complete. Stock OEM WebUI (/) remains intact."
