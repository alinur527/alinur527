"""Original pixel pictograms. No downloaded logos or icon fonts."""

from drawing import Canvas, group, rect, stamp, text

# Each symbol fits a 16 × 16 pixel tile.
TILES = {
    "React": (
        "59d6fd",
        "007b9e",
        """
.....xx..xx.....
....x..xx..x....
....x..xx..x....
....x.x..x.x....
..xxxx....xxxx..
.x..x......x..x.
x..x...xx...x..x
x..x..xxxx..x..x
.x..x..xx..x..x.
..xxxx....xxxx..
....x.x..x.x....
....x..xx..x....
....x..xx..x....
.....xx..xx.....
""",
    ),
    "Next.js": (
        "f7f6f6",
        "21181b",
        """
.....xxxxxx.....
...xxxxxxxxxx...
..xxxxxxxxxxxx..
.xxxxxxxxxxxxxx.
.xxx..xxxxx.xxx.
xxxx...xxxx.xxxx
xxxx....xxx.xxxx
xxxx.x...xx.xxxx
xxxx.xx...x.xxxx
xxxx.xxx....xxxx
xxxx.xxxx...xxxx
.xxx.xxxxx..xxx.
.xxxxxxxxxx..xx.
..xxxxxxxxxx..x.
...xxxxxxxxxx...
.....xxxxxx.....
""",
    ),
    "Node.js": (
        "76cb69",
        "297a35",
        """
.......xx.......
.....xxxxxx.....
...xxx....xxx...
.xxx........xxx.
.xx..........xx.
.xx...xxxx...xx.
.xx..xx..xx..xx.
.xx..xx..xx..xx.
.xx..xx..xx..xx.
.xx..xx..xx..xx.
.xx..xx..xx..xx.
.xx..........xx.
.xxx........xxx.
...xxx....xxx...
.....xxxxxx.....
.......xx.......
""",
    ),
    "Vite": (
        "a878ff",
        "7742cb",
        """
.........yyyyy..
x......yyyyyy..x
xxx..yyyyyyy.xxx
.xxxxxyyyyyxxxx.
.xxxxxyyyyxxxxx.
..xxxxyyyyyyyx..
..xxxyyyyyyyxx..
...xxyyyyyyxx...
...xxxxxyyxxx...
....xxxyyxxx....
....xxxyxxxx....
.....xyyxxx.....
.....xyxxx......
......xxxx......
.......xx.......
""",
    ),
    "Java": (
        "fd8546",
        "a33815",
        """
........x.......
.......x........
......x...x.....
.....x...x......
......x.x.......
.......x.x......
......x.........
..yyyyyyyyyy....
..y........yyyy.
..y........y..y.
...y......y..y..
...yyyyyyyyyy...
................
.yyyyyyyyyyyyyy.
...yyyyyyyyyy...
""",
    ),
    "Spring Boot": (
        "82cc52",
        "408126",
        """
.............x..
...........xxx..
......xxxxxxxx..
....xxxxxxxxxxx.
...xxxxxxxxxxxx.
..xxxxxxxxxxxxx.
.xxxxxxxxxx.xxx.
.xxxxxxxxx.xxxx.
.xxxxxxxx.xxxx..
.xxxxxx..xxxxx..
.xxxx..xxxxxx...
..x..xxxxxxx....
...xxxxxxx......
..x.............
.x..............
""",
    ),
    "Python": (
        "5da6e6",
        "286ba6",
        """
.....xxxxx......
....xxxxxxx.....
....x.xxxxx.....
....xxxxxxx.....
......xxxxx.....
.xxxxxxxxxx.yyy.
xxxxxxxxxxx.yyyy
xxxx.......yyyyy
xxxx.yyyyyyyyyyy
.xxx.yyyyyyyyyyy
.....yyyyyy.yyy.
.....yyyyy......
.....yyyyyyy....
.....yyyyy.y....
.....yyyyyyy....
......yyyyy.....
""",
    ),
    "FastAPI": (
        "28d7b2",
        "007662",
        """
.....xxxxxx.....
...xxxxxxx.xx...
..xxxxxxx..xxx..
.xxxxxxx..xxxxx.
.xxxxxx..xxxxxx.
xxxxxx...xxxxxxx
xxxxx....xxxxxxx
xxxx........xxxx
xxxxxxx....xxxxx
xxxxxxx...xxxxxx
xxxxxx...xxxxxxx
.xxxxx..xxxxxxx.
.xxxx..xxxxxxxx.
..xx..xxxxxxxx..
...x.xxxxxxxx...
.....xxxxxx.....
""",
    ),
    "PostgreSQL": (
        "75afeb",
        "2b619d",
        """
...xxxx..xxxx...
.xx...xxxx...xx.
x...xx....xx...x
x..x........x..x
x..x.y....y.x..x
x..x........x..x
x..x...xx...x..x
.x.xx..xx..xx.x.
.x..x..xx..x..x.
..xx..xxxx..xx..
.....x..xx....xx
....x...xx..xxx.
...x....xxxxxx..
........xxxx....
""",
    ),
    "Docker": (
        "3faaff",
        "046db6",
        """
......xx........
......xx........
...xx.xx.....x..
...xx.xx.....xx.
xx.xx.xx.xx..xx.
xx.xx.xx.xx.xx..
............xxxx
xxxxxxxxxxxxxx..
xx.yxxxxxxxxx...
.xxxxxxxxxxx....
.xxxxxxxxxx.....
..xxxxxxxx......
....xxxx........
""",
    ),
    "Git": (
        "ff6545",
        "d23418",
        """
.......xx.......
......xxxx......
.....xxxxxx.....
....x.xxxxxx....
...xxx..xxxxx...
..xxxx..xxxxxx..
.xxxxxx..xxxxxx.
xxxxxxx.x..xxxxx
xxxxxxx.xx..xxxx
.xxxxxx.x..xxxx.
..xxxx..xxxxxx..
...xxx..xxxxx...
....xxxxxxxx....
.....xxxxxx.....
......xxxx......
.......xx.......
""",
    ),
    "OpenCV": (
        "ff4e45",
        "ce2117",
        """
......xxxx......
.....xxxxxx.....
....xx....xx....
....xx....xx....
....xx....xx....
.....xx..xx.....
................
..yyyy.....zzzz.
.yyyy.....zzzzzz
yy.......zz...zz
yy....yy.zz...zz
.yy..yy...zz.zz.
..yyyy.....zzz..
""",
    ),
    "Whisper": (
        "60d8c5",
        "077e76",
        """
......x.........
......x.........
......x....x....
...x..x....x....
...x..x..x.x..x.
.x.x..x..x.x..x.
.x.x..x..x.x..x.
.x.x..x..x.x..x.
...x..x..x.x..x.
...x..x..x.x....
......x....x....
......x.........
......x.........
""",
    ),
    "Ollama": (
        "eee8e6",
        "302028",
        """
....xx....xx....
...x..x..x..x...
...x..x..x..x...
...x..xxxx..x...
....xx....xx....
...x........x...
...x..x..x..x...
...x........x...
...x...xx...x...
...x..x..x..x...
..x..........x..
..x..........x..
.x...xxxxxx...x.
.x..x......x..x.
""",
    ),
    "C++": (
        "65a9f1",
        "3379bc",
        """
.......xx.......
.....xxxxxx.....
...xxxxxxxxxx...
.xxxyyyyyxxxxx..
xxxyyyyyyyxxxxx.
xxyyyxxxyyxxxxxx
xxyyxxxxxzzzzzzz
xxyyxxxxxzyzzzyz
xxyyxxxxxyyyzyyy
xxyyxxxxxzyzzzyz
xxyyyzzzyyzzzzzz
.zzyyyyyyyzzzzz.
..zzyyyyyzzzzz..
....zzzzzzzz....
......zzzz......
.......zz.......
""",
    ),
    "REST API": (
        "b694ff",
        "7743c2",
        """
..xxx......xxx..
.xx..........xx.
.x.......y....x.
.x........y...x.
.x..yyyyyyyy..x.
xx........y...xx
x........y.....x
x.....y........x
xx...y........xx
.x..yyyyyyyy..x.
.x...y........x.
.x....y.......x.
.xx..........xx.
..xxx......xxx..
""",
    ),
    "Supabase": (
        "40da98",
        "008759",
        """
........x.......
.......xx.......
......xxx.......
.....xxxx.......
....xxxxx.......
....xxxxx.......
...xxxxxxyyyyyy.
..xxxxxxxyyyyyy.
.xxxxxxxyyyyyy..
.xxxxxxxyyyyy...
.......yyyyy....
.......yyyyy....
.......yyyy.....
.......yyy......
.......yy.......
.......y........
""",
    ),
    "Playwright": (
        "61d35e",
        "309936",
        """
y........y......
yyyyyyyyyy......
yyyyyyyyyy.....x
yy..yy..yy...xxx
yyyyyyyxxxxxxxxx
yyyyy..xxxxxxxxx
.yy..yyxx..xx..x
.yyyyyyxxxxxxxxx
..yyyyyxxxxxxxxx
...yyyyxx.xxxx.x
....yy..xx....xx
........xxxxxxx.
.........xxxxx..
..........xxx...
""",
    ),
    "Vercel": (
        "f7f6f6",
        "21181b",
        """
.......xx.......
.......xx.......
......xxxx......
.....xxxxxx.....
.....xxxxxx.....
....xxxxxxxx....
....xxxxxxxx....
...xxxxxxxxxx...
..xxxxxxxxxxxx..
..xxxxxxxxxxxx..
.xxxxxxxxxxxxxx.
.xxxxxxxxxxxxxx.
xxxxxxxxxxxxxxxx
""",
    ),
    "Cloudflare": (
        "ff802e",
        "d4530b",
        """
.....xxxx.......
....xxxxxx......
...xxxxxxxx.....
...xxxxxxxx..yy.
.xxxxxxxxxxyyyyy
xxxxxxxxxx.yyyyy
xxxxxxxxx.yyyyyy
....xxxx..yyyyyy
..xxxxxx.yyyyyy.
""",
    ),
    "OpenAI": (
        "f1ece9",
        "241b1d",
        """
......xxxx......
.....x....x.....
..xxx...xx.xxx..
.x..x.xx..x...x.
.x..xx.....xx.x.
.x..x..xx....xx.
.x..x.x..xx..x.x
x.x.xx....x..x.x
x.x..x....xx.x.x
x.x..xx..x.x..x.
.xx....xx..x..x.
.x.xx.....xx..x.
.x...x..xx.x..x.
..xxx.xx...xxx..
.....x....x.....
......xxxx......
""",
    ),
    "Tailwind CSS": (
        "35c9ee",
        "0081a5",
        """
......xxxx......
.....xxxxxx....x
....xx..xxxx..xx
....x....xxxxxx.
..........xxxx..
..xxxx..........
.xxxxxx....x....
xx..xxxx..xx....
x....xxxxxx.....
......xxxx......
""",
    ),
}
HIGHLIGHTS = {
    "Java": ("69b3ef", "166aa5"),
    "Python": ("ffda54", "d99700"),
    "Vite": ("ffe255", "f49810"),
    "OpenCV": ("75d860", "2a9138"),
    "C++": ("ffffff", "ffffff"),
    "REST API": ("5bdac9", "007c73"),
    "Supabase": ("21a46f", "0b6349"),
    "Playwright": ("ff514b", "d62e27"),
    "Cloudflare": ("ffbb43", "ed8a12"),
}
STACK = [
    "TypeScript",
    "JavaScript",
    "React",
    "Next.js",
    "Node.js",
    "Vite",
    "Java",
    "Spring Boot",
    "Python",
    "FastAPI",
    "PostgreSQL",
    "Docker",
    "Git",
    "OpenCV",
    "Whisper",
    "Ollama",
    "C++",
    "REST API",
    "Supabase",
    "Playwright",
    "Vercel",
    "Cloudflare",
    "OpenAI",
    "Tailwind CSS",
]
INITIALS = {
    "T": ["xxxxx", "..x..", "..x..", "..x..", "..x..", "..x..", "..x.."],
    "J": ["...xx", "....x", "....x", "....x", "....x", "x...x", ".xxx."],
    "S": [".xxx.", "x...x", "x....", ".xxx.", "....x", "x...x", ".xxx."],
}


def icon(name, s):
    if name in ("JavaScript", "TypeScript"):
        js = name == "JavaScript"
        lines = [a + "." + b for a, b in zip(INITIALS["J" if js else "T"], INITIALS["S"])]
        return rect(0, 0, 16, 16, "#f7d946" if js else "#247ace", 1) + group(
            stamp(lines, {"x": "#15120a" if js else "#ffffff"}, 1), 3, 7
        )
    dark, light, art = TILES[name]
    colors = {
        "x": "#" + (light if s.light else dark),
        "y": "#" + HIGHLIGHTS.get(name, ("f5fcff", "193b70"))[s.light],
        "z": "#3480e4" if s.light else "#4896fc",
    }
    tile = art.strip().splitlines()
    return group(stamp(tile, colors, 1), 0, (16 - len(tile)) / 2)


def stack(theme, small=False, motion=True):
    w, cols = (336, 4) if small else (846, 8)
    margin, gap, height = (10, 5, 75) if small else (19, 8, 89)
    top, width = (51 if small else 59), (w - 2 * margin - gap * (cols - 1)) / cols
    h = top + (height + gap) * (len(STACK) // cols) - gap + margin
    s = Canvas(w, h, "Tech stack · " + ", ".join(STACK), theme, motion)
    s.heading("stack", "ls ~/stack", 16 if small else 24, 34 if small else 38, small)
    s.label(
        w - (16 if small else 24),
        34 if small else 38,
        f"{len(STACK)} tools",
        13 if small else 15,
        "mute",
        400,
        "end",
    )
    c = s.c
    for i, name in enumerate(STACK):
        x = margin + (i % cols) * (width + gap)
        y = top + (i // cols) * (height + gap)
        scale = 1.66 if small else 2.03
        size = min(13.4 if small else 14.6, (width - 5) / (0.61 * len(name)))
        s.add(
            group(
                rect(0, 0, width, height, c["panel"], 7, c["border"])
                + group(icon(name, s), width / 2 - 8 * scale, 12 if small else 15, scale)
                + text(
                    width / 2,
                    height - 14 if small else height - 16,
                    name,
                    size,
                    c["text"],
                    600,
                    "middle",
                ),
                x,
                y,
                cls=f"t{i}",
            )
        )
        s.css.append(f".t{i}{{animation:boot .38s ease-out {i * 46}ms backwards}}")
    s.css.append("@keyframes boot{from{opacity:.12}to{opacity:1}}")
    return s.render()
