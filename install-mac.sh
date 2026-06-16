#!/usr/bin/env bash
#
# install-mac.sh — set up Markdown Viewer on macOS.
#
# Does everything the Windows .bat files do, the Mac way:
#   1. Create a Python venv and install dependencies
#   2. Generate the app icon (.icns)
#   3. Build a "Markdown Viewer.app" that opens .md files (AppleScript launcher)
#   4. Install it to ~/Applications and register it with LaunchServices
#   5. Make it the default handler for .md / .markdown / .mdown / .mkd (via duti)
#
# Re-runnable. Uninstall with ./uninstall-mac.sh.
#
set -euo pipefail

PROJ="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$PROJ/.venv"
PYBIN="$VENV/bin/python"
APP_NAME="Markdown Viewer"
APP_DIR="$HOME/Applications/$APP_NAME.app"
BUNDLE_ID="com.roscodetech.markdownviewer"
PB="/usr/libexec/PlistBuddy"
LSREGISTER="/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister"

echo "▸ Project: $PROJ"

# 1) venv + deps ------------------------------------------------------------
if [ ! -x "$PYBIN" ]; then
  echo "▸ Creating venv…"
  python3 -m venv "$VENV"
fi
"$PYBIN" -m pip install --upgrade pip --quiet
"$PYBIN" -m pip install -r "$PROJ/requirements.txt" --quiet
echo "  ✓ dependencies installed"

# 2) icon -------------------------------------------------------------------
echo "▸ Generating icon…"
"$PYBIN" "$PROJ/make_icon.py"

# 3) build the .app ---------------------------------------------------------
echo "▸ Building $APP_NAME.app…"
TMP_SCPT="$(mktemp -t mdviewer)".applescript
cat > "$TMP_SCPT" <<APPLESCRIPT
property pyBin : "$PYBIN"
property viewer : "$PROJ/viewer.py"

on run
	try
		set f to choose file with prompt "Open a Markdown file:"
		launchViewer(POSIX path of f)
	end try
end run

on open theFiles
	repeat with f in theFiles
		launchViewer(POSIX path of f)
	end repeat
end open

on launchViewer(p)
	do shell script quoted form of pyBin & " " & quoted form of viewer & " " & quoted form of p & " > /dev/null 2>&1 &"
end launchViewer
APPLESCRIPT

mkdir -p "$HOME/Applications"
rm -rf "$APP_DIR"
osacompile -o "$APP_DIR" "$TMP_SCPT"
rm -f "$TMP_SCPT"

# 4) icon into the bundle ---------------------------------------------------
# osacompile names the icon "applet" or "droplet" depending on handlers — match it.
if [ -f "$PROJ/assets/icon.icns" ]; then
  ICON_NAME="$("$PB" -c "Print :CFBundleIconFile" "$APP_DIR/Contents/Info.plist" 2>/dev/null || echo applet)"
  cp "$PROJ/assets/icon.icns" "$APP_DIR/Contents/Resources/${ICON_NAME}.icns"
fi

# 5) Info.plist: identity + document types ---------------------------------
PLIST="$APP_DIR/Contents/Info.plist"
"$PB" -c "Set :CFBundleIdentifier $BUNDLE_ID" "$PLIST" 2>/dev/null || "$PB" -c "Add :CFBundleIdentifier string $BUNDLE_ID" "$PLIST"
"$PB" -c "Set :CFBundleName $APP_NAME" "$PLIST" 2>/dev/null || true
"$PB" -c "Delete :CFBundleDocumentTypes" "$PLIST" 2>/dev/null || true
"$PB" -c "Add :CFBundleDocumentTypes array" "$PLIST"
"$PB" -c "Add :CFBundleDocumentTypes:0 dict" "$PLIST"
"$PB" -c "Add :CFBundleDocumentTypes:0:CFBundleTypeName string Markdown" "$PLIST"
"$PB" -c "Add :CFBundleDocumentTypes:0:CFBundleTypeRole string Editor" "$PLIST"
"$PB" -c "Add :CFBundleDocumentTypes:0:LSItemContentTypes array" "$PLIST"
"$PB" -c "Add :CFBundleDocumentTypes:0:LSItemContentTypes:0 string net.daringfireball.markdown" "$PLIST"
"$PB" -c "Add :CFBundleDocumentTypes:0:CFBundleTypeExtensions array" "$PLIST"
i=0; for ext in md markdown mdown mkd; do
  "$PB" -c "Add :CFBundleDocumentTypes:0:CFBundleTypeExtensions:$i string $ext" "$PLIST"; i=$((i+1))
done

# 6) register with LaunchServices ------------------------------------------
touch "$APP_DIR"
"$LSREGISTER" -f "$APP_DIR"
sleep 2   # let LaunchServices index the freshly-built bundle before duti

# 7) default handler via duti ----------------------------------------------
if ! command -v duti >/dev/null 2>&1; then
  echo "▸ Installing duti (no sudo needed)…"
  brew install duti
fi
# Two passes — the first can land before indexing settles.
for pass in 1 2; do
  for ext in md markdown mdown mkd; do duti -s "$BUNDLE_ID" ".$ext" all 2>/dev/null || true; done
  duti -s "$BUNDLE_ID" net.daringfireball.markdown all 2>/dev/null || true
done

echo ""
echo "✅ Installed: $APP_DIR"
echo "   Default handler for: .md .markdown .mdown .mkd"
echo "   Try it:  open \"$PROJ/sample.md\""
