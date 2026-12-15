"""Generate data-driven profile assets from the GitHub GraphQL API.

Outputs (written to --out, default dist/):
    analytics-light.svg / analytics-dark.svg   overview, streak, and language mix
    garden-light.svg / garden-dark.svg         "Contribution Garden": one plant per week
    contribution-snake.svg                     snake through the last three calendar years

Usage in GitHub Actions:
    GITHUB_TOKEN=... python scripts/generate_profile_assets.py --user descellia --out dist

Local preview with synthetic data (never commit these files):
    python scripts/generate_profile_assets.py --demo --out /tmp/preview

If the API call fails, the script prints a warning and exits 0 without writing
anything, so the previously published assets stay in place.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import random
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand import (  # noqa: E402
    BLUSH, CHAMPAGNE, CHARCOAL, DUSTY_ROSE, ESPRESSO, IVORY, MUTED_ROSE, PEARL, ROSE_BROWN,
    SANS_STACK, SERIF_STACK, flower, fonts_css, sparkle, svg_doc,
)

API = "https://api.github.com/graphql"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""

YEARS_QUERY = """
query($login: String!, $f0: DateTime!, $t0: DateTime!, $f1: DateTime!, $t1: DateTime!, $f2: DateTime!, $t2: DateTime!) {
  user(login: $login) {
    y0: contributionsCollection(from: $f0, to: $t0) { ...cal }
    y1: contributionsCollection(from: $f1, to: $t1) { ...cal }
    y2: contributionsCollection(from: $f2, to: $t2) { ...cal }
  }
}
fragment cal on ContributionsCollection {
  contributionCalendar { totalContributions weeks { contributionDays { date contributionCount contributionLevel } } }
}
"""

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

STYLE = {
    "light": {"bg": PEARL, "surface": "#FFFFFF", "title": ROSE_BROWN, "text": CHARCOAL, "muted": ESPRESSO,
              "icon": ROSE_BROWN, "border": "#F0DEDA", "ring": DUSTY_ROSE, "ring_bg": "#F8ECE8",
              "bars": [ROSE_BROWN, DUSTY_ROSE, MUTED_ROSE, "#F2CFCF", "#F8E3D4", IVORY],
              "ground": MUTED_ROSE, "stem": "#C9A99F", "leaf": "#EED9CF"},
    "dark": {"bg": "#0D1117", "surface": "#161B22", "title": BLUSH, "text": "#FFF8F5", "muted": "#D8CACA",
             "icon": IVORY, "border": "#403638", "ring": MUTED_ROSE, "ring_bg": "#2A2225",
             "bars": [BLUSH, MUTED_ROSE, DUSTY_ROSE, IVORY, "#856565", "#5E4A4C"],
             "ground": "#5E4A4C", "stem": "#856565", "leaf": "#403638"},
}


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def fetch(login: str, token: str, attempts: int = 3, query: str = QUERY, variables: dict | None = None) -> dict:
    body = json.dumps({"query": query, "variables": {"login": login, **(variables or {})}}).encode()
    last = None
    for i in range(attempts):
        req = urllib.request.Request(API, data=body, headers={
            "Authorization": f"bearer {token}", "Content-Type": "application/json",
            "User-Agent": f"{login}-profile-assets"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                payload = json.loads(resp.read())
            if payload.get("errors"):
                raise RuntimeError(payload["errors"])
            return payload["data"]["user"]
        except (urllib.error.URLError, RuntimeError, TimeoutError, KeyError) as exc:
            last = exc
            time.sleep(2 ** (i + 1))
    raise RuntimeError(f"GitHub API request failed after {attempts} attempts: {last}")


def demo_data() -> dict:
    """Synthetic data for local previews only."""
    rnd = random.Random(42)
    start = dt.date.today() - dt.timedelta(days=dt.date.today().weekday() + 1 + 52 * 7)
    weeks = []
    for w in range(53):
        days = []
        for d in range(7):
            date = start + dt.timedelta(days=w * 7 + d)
            if date > dt.date.today():
                break
            active = rnd.random() < (0.25 + 0.45 * math.sin(w / 8) ** 2)
            n = rnd.choice([1, 1, 2, 3, 5, 8]) if active else 0
            lvl = "NONE" if n == 0 else ["FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"][min(3, n // 2)]
            days.append({"date": date.isoformat(), "contributionCount": n, "contributionLevel": lvl})
        weeks.append({"contributionDays": days})
    total = sum(d["contributionCount"] for w in weeks for d in w["contributionDays"])
    langs = [("Python", 520000), ("PHP", 210000), ("Jupyter Notebook", 180000), ("Blade", 90000), ("JavaScript", 60000), ("CSS", 30000), ("HTML", 25000)]
    return {
        "repositories": {"totalCount": 9, "nodes": [{"stargazerCount": 1, "languages": {"edges": [{"size": s, "node": {"name": n}} for n, s in langs]}}]},
        "contributionsCollection": {"totalCommitContributions": int(total * .8), "totalPullRequestContributions": 4,
                                    "totalIssueContributions": 2,
                                    "contributionCalendar": {"totalContributions": total, "weeks": weeks}},
    }


def summarize(user: dict) -> dict:
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    today = dt.date.today().isoformat()
    days = [d for d in days if d["date"] <= today]
    # streaks within the calendar window (last ~12 months)
    longest = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, cur)
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0:
            current += 1
        elif i == 0:
            continue  # today without contributions yet does not break the streak
        else:
            break
    langs: dict[str, int] = {}
    stars = 0
    for repo in user["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total_bytes = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)
    top6 = top[:5]
    rest = sum(v for _, v in top[5:])
    if rest:
        top6.append(("Other", rest))
    return {
        "total": cal["totalContributions"], "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"], "issues": cc["totalIssueContributions"],
        "repos": user["repositories"]["totalCount"], "stars": stars,
        "current": current, "longest": longest,
        "active_days": sum(1 for d in days if d["contributionCount"] > 0),
        "langs": [(n, v / total_bytes * 100) for n, v in top6],
        "weeks": [[(d["date"], d["contributionCount"], LEVELS.get(d["contributionLevel"], 0)) for d in w["contributionDays"]]
                  for w in cal["weeks"]],
        "first_day": days[0]["date"] if days else "", "last_day": days[-1]["date"] if days else "",
    }


# ---------------------------------------------------------------------------
# Analytics card
# ---------------------------------------------------------------------------
ICONS = {
    "spark": "M12,2 Q13.6,10.4 22,12 Q13.6,13.6 12,22 Q10.4,13.6 2,12 Q10.4,10.4 12,2 Z",
    "commit": "M12,8 a4,4 0 1 0 0.01,0 Z M2,12 h6 M16,12 h6",
    "pr": "M6,4 v16 M18,10 v10 M18,10 c0,-4 -2,-6 -6,-6 h-2 M12,2 l-2,2 2,2",
    "repo": "M5,3 h12 a2,2 0 0 1 2,2 v15 h-13 a2,2 0 0 1 -2,-2 v-13 a2,2 0 0 1 1,-2 Z M5,17 h14",
    "star": "M12,3 l2.7,5.6 6.1,.9 -4.4,4.3 1,6.1 -5.4,-2.9 -5.4,2.9 1,-6.1 -4.4,-4.3 6.1,-.9 Z",
}


def analytics(s: dict, theme: str) -> str:
    st = STYLE[theme]
    W, H = 1000, 300
    rows = [
        ("spark", "Contributions (last year)", s["total"]),
        ("commit", "Commits (last year)", s["commits"]),
        ("pr", "Pull requests & issues", s["prs"] + s["issues"]),
        ("repo", "Public repositories", s["repos"]),
        ("star", "Stars earned", s["stars"]),
    ]
    p1 = []
    for i, (ic, label, val) in enumerate(rows):
        y = 92 + i * 38
        fill = 'fill="none"' if ic in ("commit", "pr", "repo") else f'fill="{st["icon"]}"'
        p1.append(
            f'<g class="row r{i}"><g transform="translate(36 {y - 15}) scale(.8)"><path d="{ICONS[ic]}" {fill} stroke="{st["icon"]}" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>'
            f'<text x="66" y="{y}" font-family="{SANS_STACK}" font-weight="500" font-size="15" fill="{st["muted"]}">{label.replace("&", "&amp;")}</text>'
            f'<text x="306" y="{y}" text-anchor="end" font-family="{SANS_STACK}" font-weight="700" font-size="16" fill="{st["text"]}">{val:,}</text></g>')
    # streak ring
    cx, cy, r = 500, 152, 62
    circ = 2 * math.pi * r
    frac = min(1.0, s["current"] / max(s["longest"], 1)) if s["longest"] else 0
    p2 = f"""
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{st['ring_bg']}" stroke-width="8"/>
<circle class="ring" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{st['ring']}" stroke-width="8" stroke-linecap="round"
  stroke-dasharray="{circ * frac:.1f} {circ:.1f}" transform="rotate(-90 {cx} {cy})"/>
<text x="{cx}" y="{cy + 12}" text-anchor="middle" font-family="{SANS_STACK}" font-weight="700" font-size="40" fill="{st['text']}">{s['current']}</text>
<text x="{cx}" y="{cy + 36}" text-anchor="middle" font-family="{SANS_STACK}" font-weight="500" font-size="12" fill="{st['muted']}">day streak</text>
<text x="{cx}" y="250" text-anchor="middle" font-family="{SANS_STACK}" font-weight="500" font-size="14" fill="{st['muted']}">Longest streak <tspan font-weight="700" fill="{st['text']}">{s['longest']}</tspan> · Active days <tspan font-weight="700" fill="{st['text']}">{s['active_days']}</tspan></text>
{sparkle(cx + 50, cy - 50, 6, st['ring'], 'tw')}
"""
    # language mix
    x0, bw = 686, 278
    p3 = [f'<clipPath id="barclip"><rect x="{x0}" y="84" width="{bw}" height="12" rx="6"/></clipPath><g clip-path="url(#barclip)">']
    x = x0
    for i, (name, pct) in enumerate(s["langs"]):
        w = bw * pct / 100
        p3.append(f'<rect x="{x:.1f}" y="84" width="{w + .6:.1f}" height="12" fill="{st["bars"][i % 6]}"/>')
        x += w
    p3.append("</g>")
    for i, (name, pct) in enumerate(s["langs"]):
        col, rown = i % 2, i // 2
        lx, ly = x0 + col * 142, 132 + rown * 34
        p3.append(f'<circle cx="{lx + 6}" cy="{ly - 5}" r="5.5" fill="{st["bars"][i % 6]}" stroke="{st["border"]}"/>'
                  f'<text x="{lx + 18}" y="{ly}" font-family="{SANS_STACK}" font-weight="500" font-size="14" fill="{st["text"]}">{name}</text>'
                  f'<text x="{lx + 18}" y="{ly + 15}" font-family="{SANS_STACK}" font-weight="500" font-size="11.5" fill="{st["muted"]}">{pct:.1f}%</text>')
    p3.append(f'<text x="{x0}" y="262" font-family="{SANS_STACK}" font-weight="500" font-size="11.5" fill="{st["muted"]}">'
              f'Share of code bytes in public repositories</text>')

    def panel(x, w, title):
        return (f'<rect x="{x}" y="16" width="{w}" height="{H - 32}" rx="20" fill="{st["surface"]}" stroke="{st["border"]}"/>'
                f'<text x="{x + 20}" y="54" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="22" fill="{st["title"]}">{title}</text>')

    body = (f'<rect width="{W}" height="{H}" rx="24" fill="{st["bg"]}"/>'
            + panel(16, 312, "Overview") + panel(344, 312, "Streak") + panel(672, 312, "Language mix")
            + "".join(p1) + p2 + "".join(p3))
    texts = "".join(r[1] for r in rows) + "0123456789,.% ·" + "day streakLongest streak Active days" + \
        "".join(n for n, _ in s["langs"]) + "Share of code bytes in public repositories"
    css = fonts_css({"sans": texts, "sans-bold": "0123456789,", "serif-italic": "OverviewStreakLanguage mix"}) + f"""
.ring {{ animation: ring 2.4s cubic-bezier(.65,0,.35,1) both; }}
@keyframes ring {{ from {{ stroke-dasharray: 0 {circ:.1f}; }} }}
.tw {{ transform-box: fill-box; transform-origin: center; animation: tw 5s ease-in-out infinite; }}
@keyframes tw {{ 50% {{ opacity: .35; transform: scale(.6); }} }}
"""
    langs_txt = ", ".join(f"{n} {p:.1f}%" for n, p in s["langs"])
    desc = (f"{s['total']} contributions and {s['commits']} commits in the last year, {s['prs'] + s['issues']} pull requests "
            f"and issues, {s['repos']} public repositories, {s['stars']} stars. Current streak {s['current']} days, "
            f"longest {s['longest']} days. Language mix by bytes: {langs_txt}.")
    return svg_doc(W, H, "GitHub analytics", desc, body, css)


# ---------------------------------------------------------------------------
# Contribution garden
# ---------------------------------------------------------------------------
def garden(s: dict, theme: str) -> str:
    st = STYLE[theme]
    W, H = 1000, 300
    weeks = s["weeks"]
    n = len(weeks)
    x0, x1 = 48, W - 48
    step = (x1 - x0) / max(n - 1, 1)
    ground = 238
    sums = [sum(c for _, c, _ in w) for w in weeks]
    peak = max(sums) or 1
    rnd = random.Random(7)
    plants, css = [], []
    for i, w in enumerate(weeks):
        total = sums[i]
        level = max((lv for _, _, lv in w), default=0)
        x = x0 + i * step
        if total == 0:
            plants.append(f'<ellipse cx="{x:.1f}" cy="{ground + 2}" rx="2.2" ry="1.4" fill="{st["stem"]}" opacity=".7"/>')
            continue
        h = 26 + 118 * math.sqrt(total / peak)
        bend = rnd.uniform(-6, 6)
        top = (x + bend, ground - h)
        d = f"M{x:.1f},{ground} C{x:.1f},{ground - h * .4:.1f} {x + bend:.1f},{ground - h * .6:.1f} {top[0]:.1f},{top[1]:.1f}"
        leaf_y = ground - h * rnd.uniform(.3, .5)
        side = rnd.choice([-1, 1])
        petal = [IVORY, BLUSH, BLUSH, MUTED_ROSE, DUSTY_ROSE][level] if theme == "light" else \
            ["#5E4A4C", "#856565", DUSTY_ROSE, MUTED_ROSE, BLUSH][level]
        center = ROSE_BROWN if theme == "light" else IVORY
        size = 3.5 + level * 1.6
        bloom = flower(round(top[0], 1), round(top[1], 1), size, petal, center, stroke=DUSTY_ROSE if theme == "light" else None)
        delay = i * 0.045
        plants.append(
            f'<g class="pl" style="animation-delay:{delay:.2f}s">'
            f'<path d="{d}" fill="none" stroke="{st["stem"]}" stroke-width="1.3" stroke-linecap="round"/>'
            f'<ellipse cx="{x + side * 5:.1f}" cy="{leaf_y:.1f}" rx="5.5" ry="2.3" fill="{st["leaf"]}" stroke="{st["stem"]}" stroke-width=".6" '
            f'transform="rotate({side * -30} {x + side * 5:.1f} {leaf_y:.1f})"/>'
            f'<g class="sw" style="animation-duration:{rnd.uniform(6, 10):.1f}s;animation-delay:{-rnd.uniform(0, 6):.1f}s">{bloom}</g></g>')
    # month labels at the first week that starts a new month
    labels, last_month = [], None
    for i, w in enumerate(weeks):
        if not w:
            continue
        m = w[0][0][5:7]
        if m != last_month:
            if last_month is not None or i < 2:
                name = dt.date.fromisoformat(w[0][0]).strftime("%b")
                labels.append(f'<text x="{x0 + i * step:.1f}" y="{ground + 26}" font-family="{SANS_STACK}" font-weight="500" font-size="11" fill="{st["muted"]}">{name}</text>')
            last_month = m
    petals = []
    for k in range(7):
        px, py = rnd.uniform(80, 920), rnd.uniform(40, 120)
        petals.append(f'<ellipse class="pt pt{k}" cx="{px:.0f}" cy="{py:.0f}" rx="3.2" ry="1.8" fill="{BLUSH if theme == "light" else MUTED_ROSE}" opacity=".7"/>')
        css.append(f".pt{k} {{ animation: drift {rnd.uniform(12, 18):.1f}s ease-in-out {-rnd.uniform(0, 12):.1f}s infinite; }}")
    title = "Contribution garden"
    caption = f"{s['total']:,} contributions in the last year · one plant per week, taller means more activity"
    body = f"""
<rect width="{W}" height="{H}" rx="24" fill="{st['bg']}" stroke="{st['border']}"/>
<text x="40" y="48" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="24" fill="{st['title']}">{title}</text>
<text x="40" y="72" font-family="{SANS_STACK}" font-weight="500" font-size="13" fill="{st['muted']}">{caption}</text>
{''.join(petals)}
<path d="M24,{ground} C260,{ground - 5} 520,{ground + 5} 976,{ground}" fill="none" stroke="{st['ground']}" stroke-width="1.4"/>
{''.join(plants)}
{''.join(labels)}
"""
    css_txt = "\n".join(css) + """
.pl { transform-box: fill-box; transform-origin: bottom center; animation: grow 1.4s cubic-bezier(.2,.8,.2,1) both; }
@keyframes grow { from { transform: scaleY(.35); } to { transform: scaleY(1); } }
.sw { transform-box: fill-box; transform-origin: center; animation: sway 8s ease-in-out infinite alternate; }
@keyframes sway { from { transform: rotate(-8deg); } to { transform: rotate(8deg); } }
@keyframes drift { 0%, 100% { transform: translate(0, 0) rotate(0deg); } 50% { transform: translate(24px, 18px) rotate(40deg); } }
"""
    style = fonts_css({"serif-italic": title, "sans": caption + "JanFebMarAprMayJunJulAugSepOctNovDec"}) + css_txt
    desc = (f"Contribution garden for {s['first_day']} to {s['last_day']}: {s['total']} contributions. "
            "Each plant is one week; its height grows with that week's contributions and the flower color "
            "follows GitHub's contribution level. Small dots mark weeks without contributions.")
    return svg_doc(W, H, title, desc, body, style)


# ---------------------------------------------------------------------------
# Three-year contribution snake
# ---------------------------------------------------------------------------
SNAKE_YEARS = 3
SNAKE_LEVELS = ["#161B22", "#403638", "#856565", "#C99A9A", BLUSH]  # dark palette, level 0..4
SNAKE_COLOR = IVORY


def year_windows(today: dt.date | None = None) -> list[int]:
    today = today or dt.date.today()
    return [today.year - k for k in range(SNAKE_YEARS - 1, -1, -1)]


def fetch_years(login: str, token: str) -> dict[int, list]:
    years = year_windows()
    variables = {}
    for i, y in enumerate(years):
        variables[f"f{i}"] = f"{y}-01-01T00:00:00Z"
        variables[f"t{i}"] = f"{y}-12-31T23:59:59Z"
    user = fetch(login, token, query=YEARS_QUERY, variables=variables)
    return {y: user[f"y{i}"]["contributionCalendar"]["weeks"] for i, y in enumerate(years)}


def demo_years() -> dict[int, list]:
    rnd = random.Random(5)
    out = {}
    for y in year_windows():
        start = dt.date(y, 1, 1)
        start -= dt.timedelta(days=(start.weekday() + 1) % 7)  # weeks start on Sunday
        weeks = []
        d = start
        while d <= dt.date(y, 12, 31):
            days = []
            for _ in range(7):
                if dt.date(y, 1, 1) <= d <= min(dt.date(y, 12, 31), dt.date.today()):
                    n = rnd.choice([0] * 9 + [1, 2, 3, 6])
                    lvl = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"][min(4, (n + 1) // 2)]
                    days.append({"date": d.isoformat(), "contributionCount": n, "contributionLevel": lvl})
                d += dt.timedelta(days=1)
            weeks.append({"contributionDays": days})
        out[y] = weeks
    return out


def snake_svg(years: dict[int, list]) -> str:
    pitch, cell, left, top, block_gap = 15, 11, 156, 78, 34
    year_list = sorted(years)
    n_cols = max(len(w) for w in years.values())
    W = left + n_cols * pitch + 36
    block_h = 7 * pitch
    H = top + len(year_list) * block_h + (len(year_list) - 1) * block_gap + 40
    cells, order = [], []           # order: (cx, cy, cell_index or None) in snake path order
    totals = {}
    for bi, y in enumerate(year_list):
        weeks = years[y]
        y0 = top + bi * (block_h + block_gap)
        totals[y] = sum(d["contributionCount"] for w in weeks for d in w["contributionDays"])
        # map each day to its grid position (row = weekday with Sunday first)
        grid = {}
        for ci, w in enumerate(weeks):
            for d in w["contributionDays"]:
                date = dt.date.fromisoformat(d["date"])
                row = (date.weekday() + 1) % 7
                grid[(ci, row)] = (d["contributionCount"], LEVELS.get(d["contributionLevel"], 0), d["date"])
        cols = range(len(weeks)) if bi % 2 == 0 else range(len(weeks) - 1, -1, -1)
        for k, ci in enumerate(cols):
            rows = range(7) if k % 2 == 0 else range(6, -1, -1)
            for r in rows:
                x = left + ci * pitch
                yy = y0 + r * pitch
                info = grid.get((ci, r))
                idx = None
                if info is not None:
                    idx = len(cells)
                    cells.append((x, yy, *info))
                order.append((x + cell / 2, yy + cell / 2, idx))
    steps = len(order)
    step_t = 0.03
    D = steps * step_t + 2.0           # +2s pause before the grid refills and the loop restarts
    path = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y, _ in order)
    parts, css = [], []
    eaten = {idx: i for i, (_, _, idx) in enumerate(order) if idx is not None}
    for idx, (x, y, count, level, date) in enumerate(cells):
        fill = SNAKE_LEVELS[level]
        cls = ""
        if level > 0:
            cls = f' class="e{idx}"'
            p = eaten[idx] * step_t / D * 100
            css.append(f".e{idx}{{animation:e{idx} {D:.2f}s linear infinite}}"
                       f"@keyframes e{idx}{{0%,{p:.2f}%{{fill:{fill}}}{p + .05:.2f}%,99.5%{{fill:{SNAKE_LEVELS[0]}}}100%{{fill:{fill}}}}}")
        parts.append(f'<rect{cls} x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}"/>')
    labels = []
    for bi, y in enumerate(year_list):
        y0 = top + bi * (block_h + block_gap)
        labels.append(f'<text x="34" y="{y0 + 48}" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="24" fill="{BLUSH}">{y}</text>'
                      f'<text x="34" y="{y0 + 70}" font-family="{SANS_STACK}" font-weight="500" font-size="12" fill="#D8CACA">{totals[y]:,} contributions</text>')
    segs = []
    for k in range(5):
        size = 11 - k * 1.4
        op = 1 - k * 0.14
        segs.append(f'<rect class="seg s{k}" x="{-size / 2:.1f}" y="{-size / 2:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{size / 3:.1f}" fill="{SNAKE_COLOR}" opacity="{op:.2f}"/>')
        css.append(f".s{k}{{animation-delay:{-k * step_t * 1.2:.2f}s}}")
    total = sum(totals.values())
    title = "Contribution activity"
    span = f"{year_list[0]} to {year_list[-1]}"
    css_txt = (f".seg{{offset-path:path('{path}');offset-rotate:0deg;animation:move {D:.2f}s linear infinite}}"
               f"@keyframes move{{0%{{offset-distance:0%}}{(steps * step_t) / D * 100:.2f}%,100%{{offset-distance:100%}}}}"
               + "".join(css))
    body = f"""
<rect width="{W}" height="{H}" rx="24" fill="#0D1117" stroke="#403638"/>
<text x="34" y="44" font-family="{SERIF_STACK}" font-style="italic" font-weight="500" font-size="24" fill="{BLUSH}">{title}</text>
<text x="{W - 36}" y="44" text-anchor="end" font-family="{SANS_STACK}" font-weight="500" font-size="13" fill="#D8CACA">{total:,} contributions · {span}</text>
{''.join(labels)}
{''.join(parts)}
<g>{''.join(segs)}</g>
"""
    style = fonts_css({"serif-italic": title + "".join(str(y) for y in year_list),
                       "sans": "0123456789, contributions·to "}) + css_txt
    desc = (f"Animated snake travelling through the contribution calendars of {span}: "
            + ", ".join(f"{y}: {totals[y]} contributions" for y in year_list) + ".")
    return svg_doc(W, H, f"Contribution activity, {span}", desc, body, style)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", ""))
    ap.add_argument("--out", default="dist")
    ap.add_argument("--demo", action="store_true", help="use synthetic data for local previews")
    a = ap.parse_args()
    if a.demo:
        user = demo_data()
        years = demo_years()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token or not a.user:
            print("::warning::GITHUB_TOKEN or --user missing; skipping generation.")
            return 0
        try:
            user = fetch(a.user, token)
            years = fetch_years(a.user, token)
        except RuntimeError as exc:
            print(f"::warning::{exc}. Keeping previously published assets.")
            return 0
    s = summarize(user)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for th in ("light", "dark"):
        (out / f"analytics-{th}.svg").write_text(analytics(s, th), encoding="utf-8")
        (out / f"garden-{th}.svg").write_text(garden(s, th), encoding="utf-8")
    (out / "contribution-snake.svg").write_text(snake_svg(years), encoding="utf-8")
    print(f"Generated analytics and garden for {s['first_day']}..{s['last_day']} "
          f"({s['total']} contributions, {len(s['langs'])} languages).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
