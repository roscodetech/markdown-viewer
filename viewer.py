"""GitHub-style Markdown viewer with rendered / raw / edit modes.

Usage:
    python viewer.py <path-to-file.md>
"""

from __future__ import annotations

import argparse
import html
import os
import sys
import tempfile
import traceback
from pathlib import Path

LOG_PATH = Path(tempfile.gettempdir()) / "markdown-viewer.log"


def _write_log(msg: str) -> None:
    try:
        with LOG_PATH.open("a", encoding="utf-8") as fh:
            fh.write(msg.rstrip() + "\n")
    except OSError:
        pass


def _fatal(exc: BaseException) -> None:
    """Log a traceback and pop a message box (works under pythonw.exe)."""
    tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
    _write_log("=" * 60)
    _write_log(f"argv: {sys.argv!r}")
    _write_log(f"executable: {sys.executable}")
    _write_log(tb)
    head = f"{type(exc).__name__}: {exc}"
    body = f"{head}\n\nFull log:\n{LOG_PATH}"
    try:
        if sys.platform == "darwin":
            import subprocess

            msg = body.replace("\\", "\\\\").replace('"', "'").replace("\n", "\r")
            subprocess.run(
                [
                    "osascript",
                    "-e",
                    f'display dialog "{msg}" with title "Markdown Viewer — error" '
                    'buttons {"OK"} default button "OK" with icon stop',
                ],
                check=False,
            )
        elif os.name == "nt":
            import ctypes  # type: ignore[import-not-found]

            ctypes.windll.user32.MessageBoxW(
                0, body, "Markdown Viewer — error", 0x10  # MB_ICONERROR
            )
        else:
            sys.stderr.write(tb)
    except Exception:  # noqa: BLE001
        sys.stderr.write(tb)


try:
    import webview
except ImportError as _exc:  # pragma: no cover - surfaced to user
    _fatal(_exc)
    raise
from markdown_it import MarkdownIt
from pygments import highlight as pyg_highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

# Optional plugins — render still works without them.
try:
    from mdit_py_plugins.anchors import anchors_plugin
except ImportError:  # pragma: no cover
    anchors_plugin = None
try:
    from mdit_py_plugins.footnote import footnote_plugin
except ImportError:  # pragma: no cover
    footnote_plugin = None
try:
    from mdit_py_plugins.tasklists import tasklists_plugin
except ImportError:  # pragma: no cover
    tasklists_plugin = None

try:
    import linkify_it  # noqa: F401  - probe only

    _HAS_LINKIFY = True
except ImportError:
    _HAS_LINKIFY = False

ASSETS_DIR = Path(__file__).resolve().parent / "assets"


def _highlight(code: str, lang: str, _attrs) -> str:
    """Pygments callback for markdown-it fenced code blocks.

    Must return HTML starting with ``<pre`` — when it does, markdown-it skips
    its default ``<pre><code>`` wrapping and uses our output verbatim.
    """
    try:
        lexer = get_lexer_by_name(lang, stripall=False) if lang else None
    except ClassNotFound:
        lexer = None
    if lexer is None:
        return f'<pre class="highlight"><code>{html.escape(code)}</code></pre>\n'
    inner = pyg_highlight(code, lexer, HtmlFormatter(nowrap=True))
    cls = f' class="language-{html.escape(lang)}"' if lang else ""
    return f'<pre class="highlight"><code{cls}>{inner}</code></pre>\n'


def make_renderer() -> MarkdownIt:
    """GitHub-flavored markdown-it instance.

    `gfm-like` preset enables linkify; we only turn it on when the
    `linkify-it-py` package is installed, otherwise the parser raises.
    """
    options = {
        "html": False,
        "linkify": _HAS_LINKIFY,
        "typographer": False,
        "highlight": _highlight,
    }
    md = MarkdownIt("gfm-like", options).enable("table").enable("strikethrough")
    if tasklists_plugin is not None:
        md = md.use(tasklists_plugin, enabled=True)
    if footnote_plugin is not None:
        md = md.use(footnote_plugin)
    if anchors_plugin is not None:
        md = md.use(anchors_plugin, max_level=4, permalink=False, slug_func=_slugify)
    return md


def _slugify(text: str) -> str:
    import re

    s = text.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    s = re.sub(r"[\s_-]+", "-", s, flags=re.UNICODE)
    return s.strip("-") or "section"


def render_html(markdown_text: str) -> str:
    md = make_renderer()
    return md.render(markdown_text)


def load_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def save_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


# -------------------------- pywebview API bridge -------------------------- #


class Api:
    def __init__(self, file_path: Path):
        self.file_path = file_path

    def read(self) -> dict:
        try:
            raw = load_file(self.file_path)
            return {
                "ok": True,
                "raw": raw,
                "rendered": render_html(raw),
                "path": str(self.file_path),
                "name": self.file_path.name,
            }
        except Exception as exc:  # noqa: BLE001 - surface to UI
            return {"ok": False, "error": str(exc), "path": str(self.file_path)}

    def render(self, raw: str) -> dict:
        try:
            return {"ok": True, "rendered": render_html(raw or "")}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    def save(self, raw: str) -> dict:
        try:
            save_file(self.file_path, raw or "")
            return {"ok": True, "rendered": render_html(raw or "")}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    def reveal_in_explorer(self) -> dict:
        """Reveal the file in the OS file manager (Finder / Explorer / default)."""
        import subprocess

        path = str(self.file_path)
        try:
            if sys.platform == "darwin":
                subprocess.Popen(["open", "-R", path])  # reveal in Finder
            elif os.name == "nt":
                subprocess.Popen(["explorer", "/select,", path])
            else:
                subprocess.Popen(["xdg-open", str(self.file_path.parent)])
            return {"ok": True}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}


# ------------------------------- HTML shell ------------------------------- #


def build_index_html() -> str:
    github_css = (ASSETS_DIR / "github.css").read_text(encoding="utf-8")
    pygments_css = HtmlFormatter().get_style_defs(".highlight")
    app_css = (ASSETS_DIR / "app.css").read_text(encoding="utf-8")
    app_js = (ASSETS_DIR / "app.js").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Markdown Viewer</title>
  <style>{github_css}</style>
  <style>{pygments_css}</style>
  <style>{app_css}</style>
</head>
<body>
  <header class="toolbar">
    <div class="title" id="title">Loading…</div>
    <nav class="tabs" role="tablist">
      <button class="tab active" data-mode="rendered" role="tab">Rendered</button>
      <button class="tab" data-mode="raw" role="tab">Raw</button>
      <button class="tab" data-mode="edit" role="tab">Edit</button>
    </nav>
    <div class="actions">
      <button id="save" class="btn-primary" hidden>Save</button>
      <button id="reveal" class="btn" title="Reveal in file manager">📂</button>
      <button id="theme" class="btn" title="Toggle theme">🌓</button>
    </div>
  </header>
  <main>
    <article id="rendered" class="markdown-body view active"></article>
    <pre id="raw" class="view"><code></code></pre>
    <div id="edit" class="view edit-pane">
      <textarea id="editor" spellcheck="false"></textarea>
    </div>
  </main>
  <div id="status" class="status" role="status" aria-live="polite"></div>
  <script>{app_js}</script>
</body>
</html>"""


# --------------------------------- main ---------------------------------- #


def parse_args(argv: list[str]) -> Path:
    parser = argparse.ArgumentParser(description="GitHub-style Markdown viewer.")
    parser.add_argument("file", nargs="?", help="Path to a .md file")
    args = parser.parse_args(argv)

    if not args.file:
        # Allow opening with no arg: show a chooser placeholder
        return Path("")

    return Path(args.file).expanduser().resolve()


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    path = parse_args(argv)

    if str(path) and not path.exists():
        sys.stderr.write(f"File not found: {path}\n")
        return 2

    api = Api(path)
    title = f"{path.name} — Markdown Viewer" if str(path) else "Markdown Viewer"
    icon_path = ASSETS_DIR / "icon.ico"
    webview.create_window(
        title=title,
        html=build_index_html(),
        js_api=api,
        width=1100,
        height=820,
        resizable=True,
        text_select=True,
    )
    start_kwargs: dict[str, object] = {"debug": False}
    if icon_path.exists():
        start_kwargs["icon"] = str(icon_path)
    try:
        webview.start(**start_kwargs)
    except TypeError:
        # Older pywebview without `icon` kwarg — launch without it.
        start_kwargs.pop("icon", None)
        webview.start(**start_kwargs)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except BaseException as _exc:  # noqa: BLE001 - log everything
        _fatal(_exc)
        raise SystemExit(1)
