"""Project and contact cards with hand-drawn status, waveform and navigation glyphs."""

from content import PROJECTS
from drawing import Canvas, group, rect, stamp

LOCK = ["..###..", ".#...#.", ".#...#.", "#######", "###.###", "###.###", "#######"]
GO = [".######", ".....##", "....#.#", "...#..#", "..#...#", ".#....#", "#......"]
PLANE = [
    "..............##",
    "............####",
    ".........#######",
    ".......######.##",
    "....#######..##.",
    "..#######...###.",
    "#######....####.",
    "..####...######.",
    ".....#..######..",
    ".....#.#######..",
    ".....#########..",
    ".....###.####...",
    ".....##...###...",
    ".....#......#...",
]
BRANCH = [
    "..###....###..",
    ".#...#..#...#.",
    ".#...#..#...#.",
    ".#...#..#...#.",
    "..###....###..",
    "...#......#...",
    "...#......#...",
    "...#.....##...",
    "...#######....",
    "...#..........",
    "..###.........",
    ".#...#........",
    ".#...#........",
    ".#...#........",
    "..###.........",
]
EMBLEMS = {
    "lifeos": [
        "......#..............",
        "......#..............",
        ".....#.#.............",
        ".....#.#.....#.......",
        ".....#.#....#.#......",
        "#####..#...#...######",
        "........#..#.........",
        "........#.#..........",
        "........#.#..........",
        ".........#...........",
        ".........#...........",
    ],
    "scout": [
        "#####...........#####",
        "#...................#",
        "#..............##...#",
        ".............#.##....",
        "...........#.........",
        "........##...........",
        "......#.##...........",
        "....#................",
        "#.##................#",
        "#.##................#",
        "#####...........#####",
    ],
    "qazan": [
        ".......#...#...#.....",
        "......#...#...#......",
        ".......#...#...#.....",
        "......#...#...#......",
        ".....................",
        "#####################",
        "..##.............##..",
        "...##...........##...",
        "....##.........##....",
        "......#########......",
        ".....##.......##.....",
    ],
}


def projects_heading(theme, small=False, motion=False):
    w, h = (336, 52) if small else (846, 58)
    s = Canvas(w, h, "Selected projects", theme, motion)
    s.heading("projects", "ls ~/projects", 16 if small else 24, 32 if small else 36, small)
    if not small:
        public = sum("url" in item for item in PROJECTS.values())
        counts = f"{public} public · {len(PROJECTS) - public} private"
        s.label(w - 24, 35, counts, 14, "mute", 400, "end")
    return s.render()


def emblem(name, c):
    if name == "vionel":
        heights = [1, 3, 5, 3, 9, 13, 5, 7, 3, 9, 5, 3, 1]
        return "".join(
            rect(i * 4, 14 - h * 1.15, 2.65, h * 2.3, c["lamp"], 1) for i, h in enumerate(heights)
        )
    return stamp(EMBLEMS[name], {"#": c["lamp"]}, 2.45)


def project(name, theme):
    data = PROJECTS[name]
    private = "url" not in data
    status = "Private" if private else "Public"
    s = Canvas(
        414, 172, data["title"] + " · " + status, theme, False, description=" ".join(data["lines"])
    )
    c = s.c
    s.label(20, 41, data["title"], 24, "red", 700)
    x = 20 + len(data["title"]) * 14.6 + 14
    s.add(rect(x, 19, 92 if private else 85, 27, c["panel"], 13, c["border"]))
    s.add(
        group(stamp(LOCK if private else GO, {"#": c["mute"] if private else c["red"]}, 1.5), x + 10, 27)
    )
    s.label(x + 27, 37, status, 13.5, "copy", 500)
    s.add(group(emblem(name, c), 340, 19))
    for i, line in enumerate(data["lines"]):
        s.label(20, 80 + i * 23, line, 17, "copy")
    s.add(rect(20, 124, 374, 1, c["border"]))
    for i in range(3):
        s.add(rect(20 + i * 6, 144, 4, 8, (c["lamp"], c["red"], c["grid"])[i], 1))
    s.label(47, 153, " · ".join(data["stack"]), 15.5, "mute", 500)
    return s.render()


def contact(name, theme, small=False, motion=False):
    github = name == "github"
    title, handle = ("GitHub", "@alinur527") if github else ("Telegram", "@Flanate1")
    w, h = (165, 69) if small else (414, 73)
    s = Canvas(w, h, f"{title} {handle}", theme, motion)
    c = s.c
    s.add(
        group(
            stamp(BRANCH if github else PLANE, {"#": c["lamp"]}, 1.5 if small else 2.1),
            12 if small else 22,
            23 if small else 21,
        )
    )
    s.label(44 if small else 72, 28 if small else 43, title, 15 if small else 20, "text", 700)
    s.label(44 if small else 205, 49 if small else 43, handle, 14 if small else 17, "copy", 500)
    s.add(
        group(
            stamp(GO, {"#": c["red"]}, 1.5 if small else 2),
            w - (23 if small else 38),
            17 if small else 29,
        )
    )
    return s.render()
