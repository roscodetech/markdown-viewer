#!/usr/bin/env bash
#
# uninstall-mac.sh — remove the macOS app and reset the default Markdown handler.
# Leaves the .venv in place (delete it manually if you want a full clean).
#
set -uo pipefail

APP_NAME="Markdown Viewer"
APP_DIR="$HOME/Applications/$APP_NAME.app"
LSREGISTER="/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister"

# Reset .md-family handlers back to TextEdit (macOS's safe default).
if command -v duti >/dev/null 2>&1; then
  for ext in md markdown mdown mkd; do
    duti -s com.apple.TextEdit ".$ext" all 2>/dev/null || true
  done
  echo "▸ Reset .md/.markdown/.mdown/.mkd → TextEdit"
fi

if [ -d "$APP_DIR" ]; then
  "$LSREGISTER" -u "$APP_DIR" 2>/dev/null || true
  rm -rf "$APP_DIR"
  echo "▸ Removed $APP_DIR"
else
  echo "▸ App not found at $APP_DIR (already removed?)"
fi

echo "✅ Uninstalled. (The .venv is left in place — 'rm -rf .venv' for a full clean.)"
