# Markdown Viewer — sample

If you can read this rendered, **everything is wired up correctly**.

## Headings, emphasis, links

Some *italic*, **bold**, ~~strike~~, `inline code`, and a [link](https://github.com).

> A blockquote with `code` and **bold**.

## Lists

- bullet one
- bullet two
  - nested
- [x] task done
- [ ] task pending

## Table

| Feature | Status |
| --- | --- |
| Rendered view | ✅ |
| Raw view | ✅ |
| Edit + Save | ✅ |

## Code block

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    x: float
    y: float

def midpoint(a: Point, b: Point) -> Point:
    return Point((a.x + b.x) / 2, (a.y + b.y) / 2)
```

## Footnote

A claim with a footnote.[^1]

[^1]: This is the footnote text.

---

Try clicking **Raw** and **Edit** in the toolbar.
