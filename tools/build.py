"""Build all the public assets deterministically. Run from any working directory."""

import argparse
import json
import re
import sys
from datetime import date, timedelta
from html import escape
from pathlib import Path
from xml.etree import ElementTree

import charts
import github_stats as github
import identity
import projects
import stack
from content import BIO, HISTORY, LOCATION, PROFILE, PROJECTS, QUIZ, ROLE, TELEGRAM

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = Path("art/activity.json")
# GitHub moves the account sidebar above the README below 768 CSS pixels.
NARROW = "(max-width: 669px), (min-width: 768px) and (max-width: 1049px)"
REDUCE = "(prefers-reduced-motion: reduce)"


def adaptive(dark, light):
    """Let a compact or static image follow its embedding page's colour scheme.

    GitHub's theme switcher replaces the *entire* media condition on a themed
    source. Keep width and motion selectors separate from theme selectors.
    """
    color = re.compile(r'(fill|stroke|stop-color)="(#[a-fA-F0-9]{6})"')
    if color.sub("", dark) != color.sub("", light):
        raise ValueError("Theme variants must have identical geometry")
    rules = {}
    for (key, source), (_, target) in zip(color.findall(dark), color.findall(light), strict=True):
        if rules.setdefault((key, source), target) != target:
            raise ValueError(f"Conflicting colour map for {key} {source}")
    css = "".join(
        f'[{key}="{source}"]{{{key}:{target}}}'
        for (key, source), target in rules.items()
        if source != target
    )
    style = f"<style>@media (prefers-color-scheme:light){{{css}}}</style>"
    return dark.replace("</svg>", style + "\n</svg>")


def picture(files, name, draw, alt, *, link=None, pair=False, card=False, animated=True):
    """Keep art local. Explicit still sources work even in SVG-isolated browsers."""
    tags = ["<picture>"]
    normal = "49%" if pair or card else "100%"

    def add(folder, query, small, motion, theme=None):
        uri = f"assets/{folder}/{name}.svg"
        files[Path(uri)] = (
            draw(theme, small, motion)
            if theme
            else adaptive(draw("dark", small, motion), draw("light", small, motion))
        )
        width = "100%" if card and small else normal
        tags.append(f'  <source media="{query}" srcset="./{uri}" width="{width}">')

    if animated:
        quiet = ", ".join(f"{width} and {REDUCE}" for width in NARROW.split(", "))
        add("still/mobile", quiet, True, False)
        add("still", REDUCE, False, False)
    add("mobile", NARROW, True, animated)
    for theme in ("dark", "light"):
        add(theme, f"(prefers-color-scheme: {theme})", False, animated, theme)
    fallback = "still" if animated else "dark"
    tags.append(
        f'  <img src="./assets/{fallback}/{name}.svg" width="{normal}" alt="{escape(alt)}"></picture>'
    )
    tag = "\n".join(tags)
    return f'<a href="{escape(link)}">{tag}</a>' if link else tag


def plain_text(data):
    """All factual content is readable and searchable with image loading disabled."""
    start = date.fromisoformat(data["as_of"]) - timedelta(days=github.DAYS - 1)
    current, longest = github.streaks(data["calendar"])
    lines = [
        "<details>",
        "<summary><samp>Text profile &amp; commit sources</samp></summary>",
        "",
        f"### ALINUR · {ROLE}",
        "",
        f"{LOCATION} · [GitHub]({PROFILE}) · [Telegram]({TELEGRAM})",
        "",
        BIO,
        "",
        "#### Selected commits",
        "",
    ]
    for item in HISTORY:
        lines.append(f"- {item['day']} [`{item['sha'][:7]}`]({item['url']}) {item['subject']}.")
    lines.extend(["", "#### Stack", "", " · ".join(stack.STACK), "", "#### Projects", ""])
    for item in PROJECTS.values():
        name = f"[{item['title']}]({item['url']})" if "url" in item else f"{item['title']} (Private)"
        lines.append(f"- **{name}** {' '.join(item['lines'])} {' · '.join(item['stack'])}")
    lines.extend(
        [
            "",
            f"[Open CodeQuiz in your browser]({QUIZ})",
            "",
            "#### GitHub activity",
            "",
            (
                f"From {start} through {data['as_of']}, GitHub recorded **{data['contributions']:,} contributions**, "
                f"including {data['commits']:,} commits, {data['prs']:,} pull requests and {data['issues']:,} issues. "
                f"The current streak is {github.duration(current)}. "
                f"The longest streak in that period is {github.duration(longest)}."
            ),
            "",
            f"**{data['repos']:,} public repositories** · **{data['stars']:,} stars received**",
            "",
            "Language share by bytes across public, non-fork repositories",
            "",
            " · ".join(
                f"{lang} {value:.1f}%" for lang, value, _ in github.language_mix(data["languages"])
            ),
            "",
            "[Daily counts](./art/activity.json) · [Method and artwork credits](./docs/NOTES.md)",
            "",
            "</details>",
        ]
    )
    return "\n".join(lines)


def render(data):
    github.verify(data)
    files = {SNAPSHOT: json.dumps(data, ensure_ascii=False, indent=2) + "\n"}
    cur, longest = github.streaks(data["calendar"])
    blocks = [
        picture(files, "alinur", identity.hero, f"ALINUR · {ROLE} · {LOCATION}"),
        picture(
            files,
            "about",
            lambda t, m, a: identity.timeline(t, HISTORY, m, a),
            "Selected commits, from a Python workout bot to CodeQuiz. Full history links below.",
        ),
        picture(files, "stack", stack.stack, "Tech stack · " + ", ".join(stack.STACK)),
        picture(
            files,
            "stats",
            lambda t, m, a: charts.stats(t, data, m, a),
            f"GitHub, last 365 days through {data['as_of']} · {data['commits']} commits, "
            f"{data['prs']} PRs, {data['issues']} issues. {data['stars']} stars on "
            f"{data['repos']} public repositories. Languages by bytes.",
        ),
        picture(
            files,
            "streak",
            lambda t, m, a: charts.heatmap(t, data, m, a),
            f"Contribution calendar · {data['contributions']} contributions over 365 days. "
            f"Current streak {github.duration(cur)}. Longest streak {github.duration(longest)}.",
        ),
        picture(files, "projects", projects.projects_heading, "Selected projects", animated=False),
    ]
    cards = []
    for key, item in PROJECTS.items():
        status = "Public" if "url" in item else "Private"
        alt = f"{item['title']} · {status}. {' '.join(item['lines'])} " + " · ".join(item["stack"])
        cards.append(
            picture(
                files,
                key,
                lambda t, m, a, key=key: projects.project(key, t),
                alt,
                link=item.get("url"),
                card=True,
                animated=False,
            )
        )
    for i in (0, 2):
        blocks.append('<p align="center">\n' + "\n".join(cards[i : i + 2]) + "\n</p>")
    contacts = []
    for name, link, label in (
        ("github", PROFILE, "GitHub @alinur527"),
        ("telegram", TELEGRAM, "Telegram @Flanate1"),
    ):
        contacts.append(
            picture(
                files,
                name,
                lambda t, m, a, name=name: projects.contact(name, t, m),
                label,
                link=link,
                pair=True,
                animated=False,
            )
        )
    blocks.append('<p align="center">\n' + "\n".join(contacts) + "\n</p>")
    blocks.append(plain_text(data))
    blocks.append(
        picture(files, "push", identity.push, "$ git push origin main · Everything up-to-date")
    )
    files[Path("README.md")] = "\n\n".join(blocks) + "\n"
    return files


def validate(files):
    readme = files[Path("README.md")]
    images = {Path(uri) for uri in re.findall(r' (?:src|srcset)="\./([^"]+)"', readme)}
    if images != {f for f in files if f.suffix == ".svg"}:
        raise ValueError("Broken or unreferenced image")
    for target, content in files.items():
        if re.search(r"(?i)<(?:script|foreignObject|iframe)\b|javascript:|data:|on\w+=", content):
            raise ValueError(f"Unexpected active content in {target}")
        if target.suffix == ".svg":
            root = ElementTree.fromstring(content)
            if root.tag != "{http://www.w3.org/2000/svg}svg" or "viewBox" not in root.attrib:
                raise ValueError(f"Invalid image at {target}")
            if "still" in target.parts and ("animation:" in content or "<animate" in content):
                raise ValueError(f"Unexpected motion in {target}")
            if "href=" in content or "url(http" in content:
                raise ValueError(f"External SVG resource in {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--refresh", action="store_true", help="Fetch live data before building")
    mode.add_argument("--check", action="store_true", help="Fail if committed output is stale")
    args = parser.parse_args()
    data = (
        github.collect() if args.refresh else json.loads((ROOT / SNAPSHOT).read_text(encoding="utf-8"))
    )
    files = render(data)
    validate(files)
    changed = []
    for path, value in files.items():
        full = ROOT / path
        if full.is_file() and full.read_bytes() == value.encode():
            continue
        changed.append(path.as_posix())
        if not args.check:
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_bytes(value.encode())
    if args.check and changed:
        sys.exit("Regenerate files with tools/build.py: " + ", ".join(changed))
    print(f"Checked {len(files)} outputs for {data['as_of']}. Changed {len(changed)}.")


if __name__ == "__main__":
    main()
