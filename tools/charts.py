"""GitHub activity charts. Bar heights are linear and dates are never filled in."""

from calendar import month_abbr
from datetime import date, timedelta

from drawing import Canvas, group, rect
from github_stats import duration, language_mix, streaks

BARS = (
    ("commits", "commits"),
    ("prs", "PRs"),
    ("issues", "issues"),
    ("stars", "stars"),
    ("repos", "repos"),
)


def histogram(s, data, small):
    c = s.c
    x, w, step = (16, 304, 7) if small else (22, 384, 8)
    base = 187 if small else 211
    h = step * 14
    peak = max(1, *(data[k] for k, _ in BARS))
    s.heading("stats", "GitHub", x, 34 if small else 38, small)
    s.label(x + w - 1, 34 if small else 38, data["as_of"], 12.8 if small else 14, "mute", 400, "end")
    s.defs.append(
        f'<linearGradient id="bars" x2="0" y2="1">'
        f'<stop stop-color="{"#fa433d" if s.light else "#ff6856"}"/>'
        f'<stop offset=".43" stop-color="{c["lamp"]}"/>'
        f'<stop offset="1" stop-color="{"#961226" if s.light else "#b01220"}"/>'
        "</linearGradient>"
    )
    for i, (key, label) in enumerate(BARS):
        center = x + (i + 0.5) * w / 5
        value, width = data[key], (37 if small else 48)
        bar = h * value / peak
        left = center - width / 2
        s.add(rect(left, base - h, width, h, c["panel"], 3))
        if value:
            s.add(group(rect(left, base - bar, width, bar, "url(#bars)", min(2, bar / 3)), cls=f"b{i}"))
        for j in range(1, 14):
            s.add(rect(left, base - j * step, width, 1.3, c["bg"]))
        content = f"{value:,}"
        size = min(19 if small else 22, (w / 5 - 3) / (0.62 * len(content)))
        s.label(center, base - bar - 10, content, size, "text", 700, "middle")
        s.label(center, base + 22, label, 13 if small else 15, "copy", 500, "middle")
        s.css.append(
            f".b{i}{{transform-origin:0 {base}px;animation:rise .72s ease-out {i * 80}ms backwards}}"
        )
    s.css.append("@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}")
    if small:
        s.label(x, base + 49, "Commits, PRs, issues · last 365 days", 12.7, "mute")
        s.label(x, base + 68, "Stars, repos · current totals", 12.7, "mute")
    else:
        s.label(x + 2, base + 54, "Commits, PRs, issues · 365d", 13, "mute")
        s.label(x + w, base + 54, "Stars, repos · now", 13, "mute", 400, "end")


def waffle(s, data, small):
    c = s.c
    x, y, gap, cell = (16, 307, 13, 11.5) if small else (448, 38, 17, 15.4)
    s.heading("languages", "by bytes", x, y, small)
    groups = language_mix(data["languages"])
    squares = [i for i, (_, _, cells) in enumerate(groups) for _ in range(cells)]
    top = y + (27 if small else 32)
    for row in range(10):
        tiles = ""
        for col in range(10):
            fill = c["mix"][squares[row * 10 + col]]
            tiles += rect(x + col * gap, top + row * gap, cell, cell, fill, 1.7)
        s.add(group(tiles, cls=f"w{row}"))
        s.css.append(f".w{row}{{animation:light .45s ease-out {row * 55}ms backwards}}")
    s.css.append("@keyframes light{from{opacity:.05}to{opacity:1}}")
    legend_x = x + 10 * gap + (12 if small else 19)
    for i, (name, value, _) in enumerate(groups):
        y0 = top + (10 * gap) * (i + 0.5) / len(groups) + 4
        s.add(rect(legend_x, y0 - 9, 10, 10, c["mix"][i], 2))
        left, right = legend_x + 17, s.w - (15 if small else 22)
        size = 13.3 if small else 15
        name_size = min(size, (right - left - size * 3.55) / (0.61 * len(name)))
        s.label(left, y0, name, name_size, "copy", 500)
        s.label(right, y0, f"{value:.1f}%", size, "text", 600, "end")
    s.label(
        x,
        top + gap * 10 + (23 if small else 25),
        "Public repositories · forks excluded",
        12.7 if small else 13,
        "mute",
    )


def stats(theme, data, small=False, motion=True):
    w, h = (336, 506) if small else (846, 288)
    values = ", ".join(f"{data[k]} {label}" for k, label in BARS)
    s = Canvas(w, h, "GitHub stats and languages", theme, motion, description=values)
    if small:
        s.add(rect(16, 275, w - 32, 1, s.c["border"]))
    else:
        s.add(rect(425, 22, 1, h - 44, s.c["border"]))
    histogram(s, data, small)
    waffle(s, data, small)
    return s.render()


def shade(count):
    # GitHub-style bins with stable thresholds across snapshots.
    return (count > 0) + (count >= 3) + (count >= 5) + (count >= 8)


def grid(s, data, small):
    c = s.c
    end = date.fromisoformat(data["as_of"])
    start = end - timedelta(days=len(data["calendar"]) - 1)
    sunday = start - timedelta(days=(start.weekday() + 1) % 7)
    ncols = (end - sunday).days // 7 + 1
    left, right = (39, 15) if small else (59, 23)
    step = (s.w - left - right) / ncols
    cell = step - (1.1 if small else 2.3)
    y0 = 82 if small else 91
    line = 7.8 if small else step
    for weekday, day in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        s.label(
            left - 6,
            y0 + weekday * line + (6 if small else 10),
            day,
            10.5 if small else 13,
            "mute",
            400,
            "end",
        )
    rows = [[] for _ in range(5)]
    last_label = -100
    for index, value in enumerate(data["calendar"]):
        day = start + timedelta(days=index)
        col, weekday = divmod((day - sunday).days, 7)
        x, y = left + col * step, y0 + weekday * line
        if day.day == 1 and x - last_label >= (33 if small else 36) and x <= s.w - (30 if small else 42):
            s.label(x, y0 - 10, month_abbr[day.month], 11 if small else 13.5, "mute")
            last_label = x
        rows[shade(value)].append(
            rect(
                x, y, cell, line - (1.45 if small else 2.3), c["heat"][shade(value)], 1.1 if small else 2
            )
        )
    for level, tiles in enumerate(rows):
        if level:
            s.css.append(f".a{level}{{animation:ignite .65s ease-out {level * 95}ms backwards}}")
        s.add(group("".join(tiles), cls=f"a{level}"))
    s.css.append("@keyframes ignite{from{opacity:.14}to{opacity:1}}")
    return y0 + 7 * line


def heatmap(theme, data, small=False, motion=True):
    current, longest = streaks(data["calendar"])
    total = data["contributions"]
    w, h = (336, 232) if small else (846, 287)
    s = Canvas(
        w,
        h,
        f"{total:,} contributions · {duration(current)} current · {duration(longest)} longest",
        theme,
        motion,
    )
    x = 16 if small else 24
    s.heading("streak", "last 365 days", x, 34 if small else 38, small)
    c = s.c
    y = 49 if small else 40
    if not small:
        s.label(w - 174, y - 2, "less", 13, "mute", 400, "end")
        for i, color in enumerate(c["heat"]):
            s.add(rect(w - 162 + 18 * i, y - 14, 14, 14, color, 2))
        s.label(w - 67, y - 2, "more", 13, "mute")
    else:
        for i, color in enumerate(c["heat"]):
            s.add(rect(w - 79 + 13 * i, 24, 11, 11, color, 2))
    bottom = grid(s, data, small)
    s.add(rect(x, bottom + 15, w - x * 2, 1, c["border"]))
    y = bottom + (49 if small else 53)
    for i, (label, number) in enumerate(
        (("contributions", total), ("current", current), ("longest", longest))
    ):
        center = w * ((0.212, 0.53, 0.815)[i] if small else (i + 0.5) / 3)
        value = f"{number:,}" if i == 0 else duration(number)
        s.label(center, y, value, 20 if small else 24, "red" if not i else "text", 700, "middle")
        s.label(
            center,
            y + 22,
            label if not i or small else label + " streak",
            12.5 if small else 14.5,
            "mute",
            500,
            "middle",
        )
    return s.render()
