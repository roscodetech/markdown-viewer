# Markdown Viewer

A small **cross-platform** utility (Windows + macOS) that opens `.md` files in a
native window and renders them the way GitHub does. Switch between **Rendered**,
**Raw**, and **Edit** modes with one click. Edits save back to the original file.

- GitHub-flavored Markdown (tables, task lists, strikethrough, footnotes, fenced code)
- Pygments syntax highlighting
- Light + dark themes (auto-detects system, toggleable)
- Lives in a single Python file plus three asset files — no Electron, no bundle
- Uses the OS's built-in web view (Edge WebView2 on Windows, WKWebView on macOS), so the window is light

## Install — macOS

```bash
./install-mac.sh
```

One script does it all: creates a Python venv and installs dependencies, generates
the app icon (`.icns`), builds **Markdown Viewer.app** into `~/Applications`, and
registers it as the default handler for `.md`, `.markdown`, `.mdown`, and `.mkd`
(via [`duti`](https://github.com/moretension/duti), installed automatically with
Homebrew — no `sudo`).

Double-click any `.md` file in Finder and it opens in the viewer. To revert:

```bash
./uninstall-mac.sh
```

The `.app` is an AppleScript launcher that runs `viewer.py` from the project's
`.venv`, so **keep this folder in place** after installing.

## Install — Windows

```bat
install.bat
```

Installs `pywebview`, `markdown-it-py`, `mdit-py-plugins`, `linkify-it-py`, and `Pygments`.

### Make it the default `.md` handler (Windows)

```bat
register.bat
```

Registers the viewer for `.md`, `.markdown`, `.mdown`, and `.mkd` under
`HKCU\Software\Classes` (no admin required) and clears Windows' `UserChoice`
override so double-click opens this app. To revert: `unregister.bat`.

If Windows still opens `.md` with a different app: right-click a `.md` file →
**Open with → Choose another app** → pick **Markdown Viewer**, tick **Always**.

## Run manually

```bash
# macOS / Linux
.venv/bin/python viewer.py path/to/file.md
```
```bat
:: Windows
python viewer.py path\to\file.md
```

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl+1` | Rendered view |
| `Ctrl+2` | Raw view |
| `Ctrl+3` | Edit view |
| `Ctrl+S` | Save (in Edit mode) |

Toolbar buttons: **📂** reveals the file in the OS file manager (Finder / Explorer),
**🌓** toggles theme.

## Layout

```
markdown-viewer/
├── viewer.py            main app + pywebview bridge (cross-platform)
├── make_icon.py         generates assets/icon.ico (+ icon.icns on macOS)
├── requirements.txt
├── install-mac.sh       macOS: venv, build .app, register default handler
├── uninstall-mac.sh     macOS: remove app + reset handlers
├── install.bat          Windows: install deps
├── register.bat         Windows: binds .md → this viewer (HKCU)
├── unregister.bat
└── assets/
    ├── github.css       GitHub markdown styles (light + dark)
    ├── app.css          toolbar, tabs, panes
    └── app.js           tab switching, save, theme
```

## Notes

- **macOS:** registration is per-user (`~/Applications` + `duti`); no `sudo`. The app
  is an unsigned local AppleScript bundle that shells out to the project's `.venv`.
- **Windows:** registration is per-user (`HKCU`); no UAC prompt.
- The viewer trusts the file content (`html: false` in markdown-it) — raw HTML in `.md`
  files is escaped, matching GitHub's default behaviour.
- Edit mode preserves Unix line endings on save.
