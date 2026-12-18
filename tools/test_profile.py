"""Offline checks. No API keys, network access or generated test data in the README."""

import json
import re
import unittest
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

import build
import github_stats as stats
from content import HISTORY, PROJECTS
from stack import STACK

END = date(2024, 3, 1)


def page(index=1):
    days = [
        {"date": str(END - timedelta(days=364 - i)), "contributionCount": int(i >= 363)}
        for i in range(365)
    ]
    return {
        "contributionsCollection": {
            "totalCommitContributions": 1,
            "totalPullRequestContributions": 1,
            "totalIssueContributions": 0,
            "contributionCalendar": {
                "totalContributions": 2,
                "weeks": [{"contributionDays": days[i : i + 7]} for i in range(0, len(days), 7)],
            },
        },
        "repositories": {
            "totalCount": 2,
            "nodes": [
                {
                    "visibility": "PUBLIC",
                    "id": str(index),
                    "isFork": index == 2,
                    "stargazerCount": index,
                    "languages": {
                        "totalSize": 12,
                        "pageInfo": {"hasNextPage": False},
                        "edges": [{"node": {"name": "Test"}, "size": 12}],
                    },
                }
            ],
            "pageInfo": {"endCursor": str(index), "hasNextPage": index == 1},
        },
    }


class SnapshotTests(unittest.TestCase):
    def test_pagination_forks_and_leap_day(self):
        calls = []

        def get(variables):
            calls.append(variables)
            return page(len(calls))

        result = stats.collect(END, get)
        self.assertEqual(calls[0]["from"], "2023-03-03T00:00:00Z")
        self.assertEqual(calls[1]["to"], "2024-03-01T23:59:59Z")
        self.assertEqual([c["after"] for c in calls], [None, "1"])
        self.assertEqual(result["languages"], {"Test": 12})
        self.assertEqual((result["repos"], result["stars"]), (2, 3))
        self.assertEqual(stats.streaks(result["calendar"]), (2, 2))

    def test_reject_non_public_repo(self):
        data = page()
        data["repositories"]["nodes"][0]["visibility"] = "PRIVATE"
        with self.assertRaisesRegex(ValueError, "public repository"):
            stats.collect(END, lambda _: data)

    def test_repeated_page(self):
        with self.assertRaisesRegex(ValueError, "repository page"):
            stats.collect(END, lambda _: page())

    def test_missing_day_and_mismatched_total(self):
        for kind in ("gap", "duplicate", "total", "type"):
            with self.subTest(kind=kind):
                first = page()
                cal = first["contributionsCollection"]["contributionCalendar"]
                days = cal["weeks"][0]["contributionDays"]
                if kind == "gap":
                    days.pop()
                elif kind == "duplicate":
                    days[1] = days[0]
                elif kind == "type":
                    days[0]["contributionCount"] = False
                else:
                    cal["totalContributions"] += 1
                with self.assertRaises(ValueError):
                    stats.collect(END, lambda v, first=first: first if not v["after"] else page(2))

    def test_partial_language_response(self):
        for kind in ("count", "limit"):
            with self.subTest(kind=kind):
                first = page()
                lang = first["repositories"]["nodes"][0]["languages"]
                if kind == "count":
                    lang["totalSize"] += 5
                else:
                    lang["pageInfo"]["hasNextPage"] = True
                with self.assertRaises(ValueError):
                    stats.collect(END, lambda _, first=first: first)

    def test_streak_definition(self):
        self.assertEqual(stats.streaks([0] * 365), (0, 0))
        self.assertEqual(stats.streaks([1] * 365), (365, 365))
        self.assertEqual(stats.streaks([4, 7, 88, 0, 1, 0]), (0, 3))
        self.assertEqual(stats.streaks([4, 0, 0, 1, 3]), (2, 2))

    def test_chart_preserves_totals(self):
        for values in ([1], [100, 100, 100], [1, 7, 23, 67, 85, 92, 105, 127], [999999, 1]):
            mix = stats.language_mix({f"lang-{i}": v for i, v in enumerate(values)})
            self.assertAlmostEqual(sum(p for _, p, _ in mix), 100)
            self.assertEqual(sum(n for _, _, n in mix), 100)
            self.assertLessEqual(len(mix), 6)
            if len(values) > 6:
                self.assertEqual(mix[-1][0], "Other")


class ProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((build.ROOT / build.SNAPSHOT).read_text(encoding="utf-8"))
        cls.files = build.render(cls.snapshot)
        cls.readme = cls.files[Path("README.md")]

    def test_source_links_and_copy(self):
        self.assertEqual(len(STACK), 24)
        self.assertEqual(len(set(STACK)), len(STACK))
        self.assertEqual(list(PROJECTS), ["vionel", "lifeos", "scout", "qazan"])
        for key in ("vionel", "lifeos", "qazan"):
            self.assertNotIn("url", PROJECTS[key])
            self.assertIn(PROJECTS[key]["title"] + " (Private)", self.readme)
        for example in HISTORY:
            self.assertRegex(example["sha"], r"^[0-9a-f]{40}$")
            self.assertIn(example["url"], self.readme)
            self.assertLessEqual(len(example["lines"]), 2)
        chronology = [item["day"] for item in HISTORY]
        self.assertEqual(chronology, sorted(chronology, reverse=True))
        self.assertEqual(len({item["sha"] for item in HISTORY}), 6)
        destinations = re.findall(r'href="(.*?)"|\]\(([^)]+)\)', self.readme)
        for a, b in destinations:
            url = a or b
            if url.startswith("./"):
                self.assertTrue((build.ROOT / url).is_file(), url)
            else:
                self.assertEqual(urlsplit(url).scheme, "https")
                self.assertIn(urlsplit(url).hostname, {"github.com", "t.me"})

    def test_project_and_stack_variants(self):
        for path, content in self.files.items():
            if path.name == "stack.svg":
                root = ElementTree.fromstring(content)
                tiles = [g for g in root if re.fullmatch(r"t\d+", g.get("class", ""))]
                self.assertEqual(["".join(g.itertext()) for g in tiles], STACK)
                self.assertIn("24 tools", content)
            elif path.name == "qazan.svg":
                self.assertIn("QAZAN-Business · Private", content)
            elif path.name == "projects.svg" and "mobile" not in path.parts:
                self.assertIn("1 public · 3 private", content)

    def test_valid_markup_and_files(self):
        build.validate(self.files)
        self.assertEqual(self.readme.count("<picture>"), 13)
        self.assertEqual(self.readme.count(' alt="'), 13)
        self.assertNotIn("<script", self.readme.lower())
        for path, svg in self.files.items():
            if path.suffix != ".svg":
                continue
            self.assertLess(len(svg.encode()), 100_000)
            self.assertNotIn("http:", svg.replace("http://www.w3.org/2000/svg", ""))
            self.assertNotIn("https:", svg)
            self.assertIn("<title>", svg)
            if "mobile" in path.parts or "still" in path.parts:
                self.assertIn("prefers-color-scheme:light", svg)
            if "still" in path.parts:
                self.assertNotIn("@keyframes", svg)
            if path.name in {"alinur.svg", "push.svg"} and "still" not in path.parts:
                self.assertIn("prefers-reduced-motion:no-preference", svg)
                self.assertIn("@keyframes", svg)

    def test_svg_internal_references(self):
        for name, svg in self.files.items():
            if name.suffix == ".svg":
                ids = re.findall(r' id="([^"]+)"', svg)
                self.assertEqual(len(ids), len(set(ids)))
                self.assertTrue(set(re.findall(r"url\(#([^)]+)\)", svg)).issubset(ids))

    def test_every_calendar_cell(self):
        for name, svg in self.files.items():
            if name.name != "streak.svg":
                continue
            tree = ElementTree.fromstring(svg)
            days = sum(len(el) for el in tree.iter() if re.fullmatch("a[0-4]", el.get("class", "")))
            self.assertEqual(days, 365)

    def test_standalone_fallback(self):
        sources = re.findall(r'<img src="\./(.*?)"', self.readme)
        for src in sources:
            self.assertNotIn("@keyframes", self.files[Path(src)])

    def test_no_mixed_theme_and_size_conditions(self):
        for m in re.findall('media="(.*?)"', self.readme):
            if "color-scheme" in m:
                self.assertNotIn("width", m)
                self.assertNotIn("motion", m)

    def test_regeneration_limits_the_daily_diff(self):
        data = deepcopy(self.snapshot)
        data["calendar"][-1] += 1
        data["contributions"] += 1
        data["commits"] += 1
        changed = {p.name for p, content in build.render(data).items() if content != self.files[p]}
        self.assertEqual(changed, {"activity.json", "README.md", "stats.svg", "streak.svg"})

    def test_no_activity(self):
        data = deepcopy(self.snapshot)
        data.update({"calendar": [0] * 365, "contributions": 0, "commits": 0, "issues": 0, "prs": 0})
        build.validate(build.render(data))

    def test_single_day_streak(self):
        data = deepcopy(self.snapshot)
        data.update(
            {"calendar": [0] * 364 + [1], "contributions": 1, "commits": 1, "prs": 0, "issues": 0}
        )
        items = build.render(data)
        self.assertIn("Current streak 1 day.", items[Path("README.md")])
        self.assertIn("The current streak is 1 day.", items[Path("README.md")])
        self.assertNotIn("1 days current", items[Path("assets/dark/streak.svg")])


if __name__ == "__main__":
    unittest.main()
