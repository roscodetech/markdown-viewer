"""Generate assets/icon.ico — a clean Markdown badge.

Run once after install. Idempotent: overwrites the existing icon.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "assets" / "icon.ico"

# Colors approximate GitHub's dark badge.
BG = (36, 41, 47, 255)        # #24292f
FG = (255, 255, 255, 255)


def _find_bold_font(size: int) -> ImageFont.FreeTypeFont:
    """Pick a bold sans-serif font available on Windows; fall back to default."""
    for name in (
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


if __name__ == "__main__":
    main()
