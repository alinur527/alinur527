"""Collect the public profile snapshot with GitHub's repository-scoped Actions token."""

import json
import os
import time
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

USER = "alinur527"
DAYS = 365

QUERY = """
query Profile($login: String!, $from: DateTime!, $to: DateTime!, $after: String) {
  user(login: $login) {
    login
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 50, after: $after, privacy: PUBLIC, ownerAffiliations: [OWNER]) {
      totalCount
      pageInfo { endCursor hasNextPage }
      nodes {
        id
        isFork
        visibility
        stargazerCount
        languages(first: 100, orderBy: {field: SIZE, direction: DESC}) {
          totalSize
          edges { size node { name } }
          pageInfo { hasNextPage }
        }
      }
    }
  }
}
"""


def request_page(variables):
    token = os.environ.get("GH_TOKEN", "")
    if not token:
        raise RuntimeError("A repository-scoped GH_TOKEN is required for --refresh.")
    req = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{USER}-profile",
        },
    )
    for attempt in range(3):
        try:
            with urlopen(req, timeout=35) as response:
                result = json.load(response)
            break
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 ** (attempt + 1))
    if result.get("errors"):
        raise RuntimeError(
            "GitHub GraphQL error: " + "; ".join(e["message"][:240] for e in result["errors"])
        )
    user = result["data"]["user"]
    if user["login"] != USER:
        raise ValueError("Unexpected GitHub account")
    return user


def natural(number):
    if type(number) is not int or number < 0:
        raise ValueError("Expected a non-negative integer")
    return number


def verify(snapshot):
    end = date.fromisoformat(snapshot["as_of"])
    if set(snapshot) != {
        "as_of",
        "commits",
        "prs",
        "issues",
        "stars",
        "repos",
        "calendar",
        "contributions",
        "languages",
    }:
        raise ValueError("Unexpected snapshot fields")
    for key in ("commits", "prs", "issues", "stars", "repos", "contributions"):
        natural(snapshot[key])
    calendar = snapshot["calendar"]
    if len(calendar) != DAYS or sum(natural(v) for v in calendar) != snapshot["contributions"]:
        raise ValueError("Incomplete contribution calendar")
    if sum(snapshot[k] for k in ("commits", "prs", "issues")) > snapshot["contributions"]:
        raise ValueError("Inconsistent contribution counts")
    if not snapshot["repos"] or not snapshot["languages"]:
        raise ValueError("Missing repository or language data")
    for name, size in snapshot["languages"].items():
        if not isinstance(name, str) or not name.strip() or not natural(size):
            raise ValueError("Invalid language data")
    return end


def collect(today=None, fetch=request_page):
    today = today or datetime.now(UTC).date()
    start = today - timedelta(days=DAYS - 1)
    variables = {"login": USER, "from": f"{start}T00:00:00Z", "to": f"{today}T23:59:59Z", "after": None}
    ids, langs, stars = set(), Counter(), 0
    while True:
        page = fetch(variables.copy())
        repos = page["repositories"]
        if not ids:
            activity = page["contributionsCollection"]
            total = natural(repos["totalCount"])
        for repo in repos["nodes"]:
            if repo["visibility"] != "PUBLIC" or repo["id"] in ids:
                raise ValueError("Invalid public repository page")
            ids.add(repo["id"])
            stars += natural(repo["stargazerCount"])
            if repo["isFork"]:
                continue
            data = repo["languages"]
            if data["pageInfo"]["hasNextPage"]:
                raise ValueError("Language list truncated by GitHub")
            if sum(natural(e["size"]) for e in data["edges"]) != data["totalSize"]:
                raise ValueError("Incomplete language response")
            for edge in data["edges"]:
                if edge["size"]:
                    langs[edge["node"]["name"]] += edge["size"]
        info = repos["pageInfo"]
        if not info["hasNextPage"]:
            break
        if not info["endCursor"] or info["endCursor"] == variables["after"] or not repos["nodes"]:
            raise ValueError("Invalid GitHub page cursor")
        variables["after"] = info["endCursor"]
    if len(ids) != total:
        raise ValueError("Repository count changed during refresh")
    calendar = activity["contributionCalendar"]
    days = [d for w in calendar["weeks"] for d in w["contributionDays"]]
    expected = [str(start + timedelta(days=i)) for i in range(DAYS)]
    if [d["date"] for d in days] != expected:
        raise ValueError("Expected a complete ordered 365-day series")
    snapshot = {
        "as_of": str(today),
        "commits": activity["totalCommitContributions"],
        "prs": activity["totalPullRequestContributions"],
        "issues": activity["totalIssueContributions"],
        "stars": stars,
        "repos": len(ids),
        "languages": dict(sorted(langs.items(), key=lambda x: (-x[1], x[0]))),
        "contributions": calendar["totalContributions"],
        "calendar": [d["contributionCount"] for d in days],
    }
    verify(snapshot)
    return snapshot


def streaks(counts):
    """Count consecutive active dates. An empty snapshot day ends the current run."""
    current = longest = 0
    for value in counts:
        current = current + 1 if value else 0
        longest = max(longest, current)
    return current, longest


def duration(days):
    return f"{days:,} day{'s' if days != 1 else ''}"


def allocate(sizes, units):
    """Largest remainders, so all displayed units are accounted for."""
    total = sum(sizes)
    whole = [value * units // total for value in sizes]
    order = sorted(range(len(sizes)), key=lambda i: -(sizes[i] * units % total))
    for i in order[: units - sum(whole)]:
        whole[i] += 1
    return whole


def language_mix(languages):
    groups = sorted(languages.items(), key=lambda x: (-x[1], x[0]))
    if len(groups) > 6:
        groups = groups[:5] + [("Other", sum(size for _, size in groups[5:]))]
    sizes = [size for _, size in groups]
    return [
        (item[0], value / 10, cells)
        for item, value, cells in zip(groups, allocate(sizes, 1000), allocate(sizes, 100))
    ]
