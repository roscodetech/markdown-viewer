"""Generate assets/icon.ico — a clean Markdown badge.

Run once after install. Idempotent: overwrites the existing icon.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "assets" / "icon.ico"

# Colors approximate GitHub's dark badge.
BG = (36, 41, 47, 255)        # #24292f
FG = (255, 255, 255, 255)


def _find_bold_font(size: int) -> ImageFont.FreeTypeFont:
    """Pick a bold sans-serif font available on Windows; fall back to default."""
    for name in (
        # macOS (full paths)
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Bold.ttf",
        # Windows (by name)
        "seguisb.ttf",      # Segoe UI Semibold
        "segoeuib.ttf",     # Segoe UI Bold
        "arialbd.ttf",      # Arial Bold
        "verdanab.ttf",     # Verdana Bold
        "calibrib.ttf",     # Calibri Bold
    ):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _draw_badge(size: int) -> Image.Image:
    """Render the icon at a given square size."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Rounded square background — leave a 1.5% margin so it's not flush to the edge.
    pad = max(1, size // 64)
    radius = max(2, size // 6)
    d.rounded_rectangle(
        (pad, pad, size - 1 - pad, size - 1 - pad),
        radius=radius,
        fill=BG,
    )

    # Letter M, sized to fill the upper ~55% of the badge.
    font = _find_bold_font(int(size * 0.62))
    text = "M"
    # Use anchor="mm" for centering on Pillow >= 8.
    cx = size / 2
    cy = size * 0.46
    d.text((cx, cy), text, anchor="mm", font=font, fill=FG)

    # Downward arrow under the M — chunky, GitHub-style.
    arrow_w = size * 0.42
    arrow_h = size * 0.20
    ax = cx
    ay = size * 0.78
    shaft_w = arrow_w * 0.32
    shaft_h = arrow_h * 0.55
    head_h = arrow_h * 0.55
    # Rectangle shaft (top half).
    d.rectangle(
        (ax - shaft_w / 2, ay - arrow_h / 2, ax + shaft_w / 2, ay - arrow_h / 2 + shaft_h),
        fill=FG,
    )
    # Triangle head (bottom half).
    head_top = ay - arrow_h / 2 + shaft_h
    d.polygon(
        [
            (ax - arrow_w / 2, head_top),
            (ax + arrow_w / 2, head_top),
            (ax, head_top + head_h),
        ],
        fill=FG,
    )
    return img


def _write_icns(out_icns: Path) -> None:
    """Build a macOS .icns from a high-res render using the system iconutil."""
    import shutil
    import subprocess
    import tempfile

    work = Path(tempfile.mkdtemp())
    iconset = work / "icon.iconset"
    iconset.mkdir(parents=True)
    base = _draw_badge(1024)
    # (pixel size, iconset filename) pairs Apple's iconutil expects.
    specs = [
        (16, "icon_16x16.png"), (32, "icon_16x16@2x.png"),
        (32, "icon_32x32.png"), (64, "icon_32x32@2x.png"),
        (128, "icon_128x128.png"), (256, "icon_128x128@2x.png"),
        (256, "icon_256x256.png"), (512, "icon_256x256@2x.png"),
        (512, "icon_512x512.png"), (1024, "icon_512x512@2x.png"),
    ]
    for px, fname in specs:
        base.resize((px, px), Image.LANCZOS).save(iconset / fname)
    subprocess.run(
        ["iconutil", "-c", "icns", str(iconset), "-o", str(out_icns)], check=True
    )
    shutil.rmtree(work, ignore_errors=True)
    print(f"Wrote {out_icns}")


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sizes = [16, 24, 32, 48, 64, 128, 256]
    # Render the largest cleanly and let Pillow downscale for the .ico container.
    base = _draw_badge(256)
    base.save(
        OUT,
        format="ICO",
        sizes=[(s, s) for s in sizes],
    )
    print(f"Wrote {OUT}")

    # On macOS also emit an .icns for the .app bundle.
    if sys.platform == "darwin":
        try:
            _write_icns(OUT.parent / "icon.icns")
        except Exception as exc:  # noqa: BLE001
            print(f"icns generation skipped: {exc}")


if __name__ == "__main__":
    main()
