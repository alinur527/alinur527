"""Portrait tiles, the custom 5x7 alphabet, milestone graph and push sequence."""

import re
from collections import defaultdict
from pathlib import Path

from drawing import Canvas, group, n, path, rect, stamp, text

ART = Path(__file__).resolve().parents[1] / "art"
LETTERS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
}
PIN = [".###.", "#####", "##.##", "#####", ".###.", "..#.."]
# The two ramps use the same grid. The light ramp keeps the silhouette in ink.
SHADE = (
    (
        "000000 21090e 3a0b12 560c15 720e16 901218 ad171c c41d22 "
        "da2326 eb2d2c f83b36 ff5144 ff695b ff8170 ff9c89 ffc1ac"
    ),
    (
        "ffffff 210c15 310e19 4c0b18 690b1a 800e19 a4111d b61922 "
        "c72026 dc292d e73835 f04a3e f65c50 fc7564 ff8975 ffaa93"
    ),
)


def draw_face(s, x, y, step):
    grid = (ART / "portrait.grid").read_text(encoding="ascii").splitlines()
    if len(grid) != 64 or any(len(row) != 64 for row in grid):
        raise ValueError("Expected a 64 x 64 portrait")
    palette = SHADE[s.light].split()
    partitions = defaultdict(lambda: defaultdict(list))
    backing = []
    for row, line in enumerate(grid):
        # Keep the LED gaps dark along the face even against a light page.
        for part in re.finditer("[1-9a-f]+", line):
            backing.append(
                f"M{part.start() * 10} {row * 10}h{len(part[0]) * 10}v10h-{len(part[0]) * 10}Z"
            )
        for col, char in enumerate(line):
            if char == "0":
                continue
            # An ordered dissolve, with a little spatial jitter at its leading edge.
            phase = min(11, (row * 2 + col + (col * 13 + row * 31 + row * col) % 66) // 22)
            partitions[phase][int(char, 16)].append(f"M{col * 10} {row * 10}h9v9h-9Z")
    layers = [path("".join(backing), "#210910" if s.light else "#10090c")]
    for phase, colors in sorted(partitions.items()):
        chips = "".join(path("".join(parts), "#" + palette[k]) for k, parts in colors.items())
        layers.append(group(chips, cls=f"face f{phase}"))
        s.css.append(f".f{phase}{{animation-delay:{phase * 55}ms,{phase * 100 + 2600}ms}}")
    s.add(f'<g transform="translate({n(x)} {n(y)}) scale({step / 10:g})">' + "".join(layers) + "</g>")


def draw_name(s, x, y, step):
    matrix = [".".join(LETTERS[c][row] for c in "ALINUR") for row in range(7)]
    layers = defaultdict(list)
    for row, line in enumerate(matrix):
        for col, char in enumerate(line):
            active = char == "#"
            if not active:
                layers[-1].append(rect(col * 16, row * 16, 14, 14, s.c["off"], 2))
            else:
                phase = min(14, (col * 2 + (row * 17 + col * 7) % 36) // 7)
                layers[phase].append(rect(col * 16, row * 16, 14, 14, "url(#led)", 2))
    pixels = ["".join(layers.pop(-1))]
    for phase, tiles in sorted(layers.items()):
        pixels.append(group("".join(tiles), cls=f"letter l{phase}"))
        s.css.append(f".l{phase}{{animation-delay:{180 + phase * 68}ms,{3600 + phase * 95}ms}}")
    s.add(f'<g transform="translate({n(x)} {n(y)}) scale({step / 16:g})">' + "".join(pixels) + "</g>")


def hero(theme, small=False, motion=True):
    w, h = (336, 320) if small else (846, 260)
    s = Canvas(
        w,
        h,
        "ALINUR · AI & Full-Stack Developer · Astana, Kazakhstan",
        theme,
        motion,
        description="A red pixel portrait, curly dark hair and a red scarf, beside an LED wordmark.",
    )
    c = s.c
    s.defs.append(
        '<linearGradient id="led" x2="0" y2="1">'
        f'<stop stop-color="{"#df1b25" if s.light else "#ff473b"}"/>'
        f'<stop offset="1" stop-color="{"#b9091d" if s.light else "#ed181e"}"/>'
        "</linearGradient>"
    )
    s.css.append("""
@keyframes boot{from{opacity:.03}to{opacity:1}}
@keyframes scan{0%,11%,100%{opacity:1}5%{opacity:.74}}
@keyframes cursor{0%,44%,100%{opacity:1}54%,88%{opacity:.14}}
.face,.letter{animation:boot .59s ease-out backwards,scan 9s ease-in-out infinite}
.cursor{animation:cursor 1.6s ease-in-out infinite}
""")
    if small:
        draw_face(s, 81.6, 10, 2.7)
        draw_name(s, 21.5, 192, 8.4)
        s.add(
            text(
                161,
                277,
                "AI & Full-Stack Developer",
                17.5,
                c["text"],
                700,
                "middle",
                ' textLength="262" lengthAdjust="spacingAndGlyphs"',
            )
        )
        s.add(group(stamp(PIN, {"#": c["lamp"]}, 2.1), 78, 288))
        s.label(96, 300, "Astana, Kazakhstan", 15, "mute")
        s.add(group(rect(298, 264, 7, 15, c["lamp"], 1), cls="cursor"))
    else:
        draw_face(s, 15, 15, 3.6)
        draw_name(s, 272, 36, 15.7)
        s.add(
            text(
                273,
                193,
                "AI & Full-Stack Developer",
                24,
                c["text"],
                700,
                "start",
                ' textLength="363" lengthAdjust="spacingAndGlyphs"',
            )
        )
        s.add(group(rect(648, 174, 12, 22, c["lamp"], 1), cls="cursor"))
        s.add(group(stamp(PIN, {"#": c["lamp"]}, 2.7), 274, 211))
        s.label(298, 226, "Astana, Kazakhstan", 18, "mute")
    return s.render()


def timeline(theme, milestones, small=False, motion=True):
    w, h = (336, 453) if small else (846, 300)
    s = Canvas(w, h, "About · selected public commits", theme, motion)
    c = s.c
    left = 16 if small else 24
    s.heading("about", "git log --graph", left, 34 if small else 38, small)
    s.label(w - left, 34 if small else 38, "2026", 13 if small else 15, "mute", 400, "end")
    step, top = (65, 61) if small else (38, 77)
    s.add(rect(left + 4.5, top, 2, step * (len(milestones) - 1), c["red"]))
    for i, item in enumerate(milestones):
        y = top + i * step
        node = rect(left - 1, y - 6, 13, 13, c["lamp"], 3)
        if i == 0:
            node += rect(left + 2, y - 3, 7, 7, c["bg"], 1)
        row = node + text(
            left + 27, y + 5, item["sha"][:7], 14 if small else 16, c["red"] if not i else c["mute"], 600
        )
        row += text(w - left, y + 5, item["display"], 13 if small else 15, c["mute"], 400, "end")
        if small:
            for j, line in enumerate(item["lines"]):
                row += text(left + 27, y + 25 + 17 * j, line, 14.5, c["copy"], 500)
        else:
            row += text(139, y + 5, item["subject"], 16.5, c["copy"], 500)
        s.css.append(f".m{i}{{animation:ink .52s ease {i * 110}ms backwards}}")
        s.add(group(row, cls=f"m{i}"))
    s.css.append(
        "@keyframes ink{from{opacity:.1;transform:translateX(-4px)}to{opacity:1;transform:translateX(0)}}"
    )
    return s.render()


def push(theme, small=False, motion=True):
    w, h = (336, 113) if small else (846, 112)
    s = Canvas(w, h, "git push origin main · Everything up-to-date", theme, motion)
    c = s.c
    x, size = (16, 15) if small else (24, 19)
    s.label(x, 36 if small else 42, "$", size, "red", 700)
    length = size * 12
    s.defs.append(
        f'<clipPath id="command"><rect class="typing" x="{x + 20}" width="{length + 1}" height="{h}"/></clipPath>'
    )
    s.add(
        text(
            x + 20,
            36 if small else 42,
            "git push origin main",
            size,
            c["text"],
            700,
            "start",
            f' textLength="{length}" lengthAdjust="spacingAndGlyphs" clip-path="url(#command)"',
        )
    )
    s.add(group(rect(x + 21 + size * 12.5, 24 if small else 27, 8, size, c["lamp"], 1), cls="cursor"))
    if small:
        s.add(text(x, 94, "Everything up-to-date", 13.5, c["red"], 600, extra=' class="result"'))
    else:
        s.add(text(w - x, 41, "Everything up-to-date", 16, c["red"], 600, "end", ' class="result"'))
    y, total = (51, 35) if small else (63, 80)
    step = (w - x * 2 + 2) / total
    on = ""
    for i in range(total):
        s.add(rect(x + step * i, y, step - 2, 17 if small else 20, c["dim"], 1.6))
        on += rect(
            x + step * i,
            y,
            step - 2,
            17 if small else 20,
            c["red"] if i >= total - 3 else c["lamp"],
            1.6,
        )
    s.defs.append(f'<clipPath id="load"><rect class="wipe" width="{w}" height="{h}"/></clipPath>')
    s.add(f'<g clip-path="url(#load)">{on}</g>')
    s.css.append("""
@keyframes push{0%,19%{transform:scaleX(.02)}53%,94%{transform:scaleX(1)}100%{transform:scaleX(.02)}}
@keyframes blink{50%{opacity:.18}}
@keyframes complete{0%,49%,100%{opacity:0}54%,93%{opacity:1}}
@keyframes enter{0%{transform:scaleX(0)}17%,100%{transform:scaleX(1)}}
.wipe{transform-origin:0 0;animation:push 8s cubic-bezier(.24,.54,.36,1) infinite}
.result{animation:complete 8s ease-in-out infinite}
""")
    s.css.append(f"""
@keyframes typeCursor{{0%{{transform:translateX(-{length}px)}}17%,100%{{transform:translateX(0)}}}}
.typing{{transform-origin:{x + 20}px 0;animation:enter 8s steps(20,end) infinite}}
.cursor{{animation:blink 1.6s ease infinite,typeCursor 8s steps(20,end) infinite}}
""")
    return s.render()
