"""Refresh only the public activity block and its language chart."""

import json
import os
import re
from collections import Counter
from datetime import datetime
from html import escape
from itertools import count, groupby
from pathlib import Path
from textwrap import shorten
from urllib.error import HTTPError
from urllib.request import Request, urlopen

OWNER = "logeshkalimuthu"
HOME = f"https://github.com/{OWNER}"
ROOT = Path(__file__).resolve().parents[1]
START, END = "<!-- activity:start -->", "<!-- activity:end -->"
COLORS = ("#66f5cb", "#8cb8ff", "#b8a1ff", "#ffc58d", "#98a9c8")


def github(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-refresh"}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = Request(f"https://api.github.com/{path}", headers=headers)
    with urlopen(request, timeout=25) as response:
        return json.load(response)


def projects():
    for page in count(1):
        repos = github(f"users/{OWNER}/repos?type=owner&per_page=100&page={page}")
        for repo in repos:
            name = repo["name"]
            if (
                repo["owner"]["login"] == OWNER
                and repo["private"] is False
                and repo["visibility"] == "public"
                and not (repo["archived"] or repo["disabled"] or repo["fork"])
                and name.lower() != OWNER
                and repo["size"] > 0
                and re.fullmatch(r"[\w.-]+", name, re.ASCII)
            ):
                yield name
        if len(repos) < 100:
            return


def snapshot():
    languages = Counter()
    changes = []
    for name in projects():
        path = f"repos/{OWNER}/{name}"
        languages.update(github(f"{path}/languages"))
        try:
            commits = github(f"{path}/commits?author={OWNER}&per_page=2")
        except HTTPError as error:
            if error.code == 409:  # Empty Git history
                continue
            raise
        for entry in commits:
            if (entry.get("author") or {}).get("login") != OWNER:
                continue
            commit = entry["commit"]
            subject = commit["message"].partition("\n")[0].strip() or "View commit"
            date = commit["committer"]["date"]
            changes.append((date, name, entry["sha"], subject))
    return languages, distinct_updates(changes)


def distinct_updates(changes):
    """Show a shared fix only once, linking to its most recent commit."""
    selected = []
    seen = set()
    for change in sorted(changes, reverse=True):
        subject = " ".join(change[3].casefold().split())
        if subject not in seen:
            seen.add(subject)
            selected.append(change)
            if len(selected) == 2:
                break
    return selected


def chart(languages):
    total = sum(languages.values())
    if not total:
        raise ValueError("No public language data. Keeping the previous profile.")
    parts = sorted(languages.items(), key=lambda item: (-item[1], item[0]))
    if len(parts) > 5:
        parts = parts[:4] + [("Other", sum(n for _, n in parts[4:]))]
    labels = [f"{language} {amount / total:.1%}" for language, amount in parts]
    summary = "Public code by size in bytes · " + ", ".join(labels)
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="130" viewBox="0 0 900 130" role="img">',
        f"  <title>{escape(summary)}</title>",
        '  <rect width="900" height="130" rx="16" fill="#0c1a36"/>',
        '  <clipPath id="bar"><rect x="23" y="19" width="854" height="10" rx="5"/></clipPath>',
        '  <g font-family="Arial, Liberation Sans, sans-serif">',
    ]
    offset = 0
    for i, (language, amount) in enumerate(parts):
        x = 23 + 854 * offset / total
        width = 854 * amount / total
        column = 24 + i * 866 / len(parts)
        color = COLORS[i]
        size = min(21, 234 / max(len(language), 1))
        svg += [
            f'    <rect x="{x:.2f}" y="19" width="{width:.2f}" height="10" fill="{color}" clip-path="url(#bar)"/>',
            f'    <g transform="translate({column:.1f},0)">',
            f'      <circle cx="5" cy="58" r="5" fill="{color}"/>',
            f'      <text x="19" y="65" fill="#d4e3fc" font-size="{size:.1f}">{escape(language)}</text>',
            f'      <text y="106" fill="#f6f9ff" font-size="32" font-weight="bold">{amount / total:.1%}</text>',
            "    </g>",
        ]
        offset += amount
    svg += ["  </g>", "</svg>"]
    return summary, "\n".join(svg) + "\n"


def activity(changes, summary):
    # Treat commit subjects as plain text, including Markdown, mentions and HTML.
    lines = []
    for (day, name), group in groupby(changes, key=lambda c: (c[0][:10], c[1])):
        date = datetime.fromisoformat(day).strftime("%d %b %Y").lstrip("0")
        lines.append(f'**<a href="{HOME}/{name}">{name}</a>** · {date}\n')
        for _, _, sha, subject in group:
            title = escape(shorten(subject, width=100, placeholder="…"))
            title = re.sub(r"([\\_\[\]*~@#|!`])", lambda m: f"&#{ord(m[1])};", title)
            lines.append(f'- <a href="{HOME}/{name}/commit/{sha}">{title}</a>')
        lines.append("")
    lines += [
        "Languages by code size across my public projects",
        "",
        f'<img src="assets/languages.svg" alt="{escape(summary)}" width="100%">',
    ]
    return "\n".join(lines)


def update(readme, block):
    if (
        readme.count(START) != 1
        or readme.count(END) != 1
        or readme.index(START) > readme.index(END)
    ):
        raise ValueError("Expected one ordered pair of activity markers")
    return f"{readme.split(START)[0]}{START}\n{block}\n{END}{readme.split(END)[1]}"


if __name__ == "__main__":
    languages, changes = snapshot()
    summary, svg = chart(languages)
    path = ROOT / "README.md"
    content = update(path.read_text(encoding="utf-8"), activity(changes, summary))
    (ROOT / "assets/languages.svg").write_text(svg, encoding="utf-8", newline="\n")
    path.write_text(content, encoding="utf-8", newline="\n")
