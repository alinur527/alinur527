"""Small SVG primitives. All content has a visible, motion-free base state."""

from html import escape

DARK = {
    "bg": "#080809",
    "edge": "#281a1e",
    "panel": "#100d0f",
    "border": "#2c2023",
    "text": "#fff9f7",
    "copy": "#e1dadd",
    "mute": "#aaa2a7",
    "red": "#ff4d4e",
    "lamp": "#ff302f",
    "off": "#260f13",
    "grid": "#44191c",
    "dim": "#35191d",
    "heat": ("#24191c", "#8e242d", "#c0282a", "#f63930", "#ff8a73"),
    "mix": ("#ef302e", "#ffd2c2", "#ff8b7c", "#b91421", "#e55853", "#823548"),
}
LIGHT = {
    "bg": "#fffcfb",
    "edge": "#e6d8d9",
    "panel": "#fff5f3",
    "border": "#eedee0",
    "text": "#211216",
    "copy": "#36262a",
    "mute": "#68565d",
    "red": "#bc1222",
    "lamp": "#d01720",
    "off": "#f7e5e4",
    "grid": "#f1cac7",
    "dim": "#ecd0d1",
    "heat": ("#f0e7e7", "#ff9d94", "#fc5c54", "#d5232c", "#88071c"),
    "mix": ("#d71d2b", "#5c1422", "#fe9186", "#921738", "#ec5347", "#c16c7e"),
}
FONT = "ui-monospace,SFMono-Regular,Consolas,Liberation Mono,DejaVu Sans Mono,monospace"


def n(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def rect(x, y, w, h, fill, r=0, stroke=None, extra=""):
    corner = f' rx="{n(r)}"' if r else ""
    line = f' stroke="{stroke}"' if stroke else ""
    return (
        f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"'
        f'{corner}{line} fill="{fill}"{extra}/>'
    )


def path(d, fill, extra=""):
    return f'<path fill="{fill}" d="{d}"{extra}/>'


def text(x, y, words, size, fill, weight=400, anchor="start", extra=""):
    return (
        f'<text x="{n(x)}" y="{n(y)}" fill="{fill}" font-size="{n(size)}"'
        f' font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(words)}</text>'
    )


def group(body, x=0, y=0, scale=1, cls=""):
    transform = ""
    if x or y or scale != 1:
        transform = f' transform="translate({n(x)} {n(y)}) scale({n(scale)})"'
    attr = f' class="{cls}"' if cls else ""
    return f"<g{transform}{attr}>{body}</g>"


def stamp(pattern, colors, cell):
    """Group a small pixel-art tile by colour into local paths."""
    shapes = {mark: [] for mark in colors}
    for y, row in enumerate(pattern):
        for x, mark in enumerate(row):
            if mark in colors:
                shapes[mark].append(f"M{x} {y}h1v1h-1z")
    return group(
        "".join(path("".join(items), colors[k]) for k, items in shapes.items() if items), scale=cell
    )


class Canvas:
    def __init__(self, w, h, title, theme, animated=True, frame=True, description=""):
        self.w, self.h = w, h
        self.title, self.description = title, description
        self.light = theme == "light"
        self.c = LIGHT if self.light else DARK
        self.motion, self.css, self.defs, self.items = animated, [], [], []
        if frame:
            self.add(rect(0.5, 0.5, w - 1, h - 1, self.c["bg"], 12, self.c["edge"]))

    def add(self, *elements):
        self.items.extend(elements)

    def label(self, x, y, words, size=16, color="copy", weight=400, anchor="start"):
        self.add(text(x, y, words, size, self.c[color], weight, anchor))

    def heading(self, title, command="", x=24, y=38, compact=False):
        size = 18 if compact else 20
        self.add(rect(x, y - 12, 11, 11, self.c["lamp"], 2))
        self.label(x + 21, y, title, size, "text", 700)
        if command:
            self.label(x + 36 + len(title) * size * 0.61, y - 1, command, 13 if compact else 14, "mute")

    def render(self):
        style = ""
        if self.motion and self.css:
            rules = "\n".join(self.css)
            style = f"<style>@media (prefers-reduced-motion:no-preference){{{rules}}}</style>\n"
        desc = f"<desc>{escape(self.description)}</desc>" if self.description else ""
        defs = "<defs>" + "".join(self.defs) + "</defs>\n" if self.defs else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" font-family="{FONT}">\n'
            f"<title>{escape(self.title)}</title>{desc}\n{style}{defs}"
            + "\n".join(self.items)
            + "\n</svg>\n"
        )
