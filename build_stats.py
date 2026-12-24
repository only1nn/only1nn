"""Build the pixel-art save-data SVG cards (light + dark) for only1nn's GitHub profile.

Data source: GitHub GraphQL contributions (when GITHUB_TOKEN/GH_TOKEN is set, e.g. in
GitHub Actions) with a public REST + contribution-calendar HTML fallback for local runs.
On any fetch failure the existing SVG files are left untouched.
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
USER = "only1nn"
API = "https://api.github.com"

W, H = 1100, 340

CANDY = ["#FF7EB6", "#FFD166", "#5EEAD4", "#74C0FC", "#B197FC", "#FF9F7A"]
LANG_COLORS = ["#FF9F7A", "#74C0FC", "#FF7EB6", "#B197FC", "#FFD166", "#5EEAD4"]

PALETTES = {
    "light": {
        "panel": "#FFFDF8", "border": "#2B2340", "ink": "#2B2340", "muted": "#7A5B6E",
        "divider": "#DED1E8", "track": "#EFE7F2", "skill_label": "#2F7F73",
        "pink": "#FF7EB6", "mint": "#5EEAD4", "lemon": "#FFD166",
        "blue": "#74C0FC", "purple": "#B197FC", "coral": "#FF9F7A",
        "cell_pink_bg": "#FFF2F8", "cell_pink_line": "#FF7EB6", "cell_pink_label": "#7A5B6E", "cell_pink_icon": "#E9539A",
        "cell_mint_bg": "#E9FCF7", "cell_mint_line": "#5EEAD4", "cell_mint_label": "#4C7A72", "cell_mint_icon": "#2BB8A3",
        "cell_lemon_bg": "#FFF8E6", "cell_lemon_line": "#FFD166", "cell_lemon_label": "#8A7040", "cell_lemon_icon": "#E0A21F",
        "cell_blue_bg": "#EDF5FF", "cell_blue_line": "#74C0FC", "cell_blue_label": "#4F6D8C", "cell_blue_icon": "#4B9FE0",
        "badge_pink_bg": "#FFF2F8", "badge_pink_line": "#FF7EB6",
        "badge_blue_bg": "#EDF5FF", "badge_blue_line": "#74C0FC",
        "badge_coral_bg": "#FFF1E8", "badge_coral_line": "#FF9F7A",
        "badge_lemon_bg": "#FFF8E6", "badge_lemon_line": "#FFD166",
        "badge_mint_bg": "#E9FCF7", "badge_mint_line": "#5EEAD4",
    },
    "dark": {
        "panel": "#2A2245", "border": "#B197FC", "ink": "#F7F0FF", "muted": "#B9A9D4",
        "divider": "#4B3E6B", "track": "#1F1938", "skill_label": "#8DE8D8",
        "pink": "#FF7EB6", "mint": "#5EEAD4", "lemon": "#FFD166",
        "blue": "#74C0FC", "purple": "#B197FC", "coral": "#FF9F7A",
        "cell_pink_bg": "#38294D", "cell_pink_line": "#FF7EB6", "cell_pink_label": "#FFB3D1", "cell_pink_icon": "#FF7EB6",
        "cell_mint_bg": "#243F46", "cell_mint_line": "#5EEAD4", "cell_mint_label": "#8DE8D8", "cell_mint_icon": "#5EEAD4",
        "cell_lemon_bg": "#3D3450", "cell_lemon_line": "#FFD166", "cell_lemon_label": "#FFE29A", "cell_lemon_icon": "#FFD166",
        "cell_blue_bg": "#263A5C", "cell_blue_line": "#74C0FC", "cell_blue_label": "#A9D5FF", "cell_blue_icon": "#74C0FC",
        "badge_pink_bg": "#38294D", "badge_pink_line": "#FF7EB6",
        "badge_blue_bg": "#263A5C", "badge_blue_line": "#74C0FC",
        "badge_coral_bg": "#3E2C3A", "badge_coral_line": "#FF9F7A",
        "badge_lemon_bg": "#3D3450", "badge_lemon_line": "#FFD166",
        "badge_mint_bg": "#243F46", "badge_mint_line": "#5EEAD4",
    },
}

ICONS = {
    "star": ["00100", "01110", "11111", "01110", "01010"],
    "bolt": ["00110", "01100", "11111", "00110", "01100"],
    "sparkle": ["00100", "01110", "11111", "01110", "00100"],
    "folder": ["11100", "11111", "10001", "10001", "11111"],
}

FONT_STACK = "ui-monospace, SFMono-Regular, Consolas, 'Microsoft YaHei', 'PingFang SC', monospace"


# ---------------------------------------------------------------- data fetching

def http_get(url, token=None, accept="application/vnd.github+json"):
    headers = {"User-Agent": "only1nn-profile-stats"}
    if accept:
        headers["Accept"] = accept
    if token:
        headers["Authorization"] = "Bearer " + token
    last_exc = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8")
        except Exception as exc:  # transient network/SSL errors: retry briefly
            last_exc = exc
            time.sleep(1.5 * (attempt + 1))
    raise last_exc


def api_json(url, token=None):
    return json.loads(http_get(url, token=token))


def api_get(url, token, body=None):
    headers = {"User-Agent": "only1nn-profile-stats", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")
    else:
        data = None
    last_exc = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise RuntimeError("GitHub API %s returned HTTP %s: %s" % (url, exc.code, exc.read().decode("utf-8", "ignore")[:200]))
        except Exception as exc:
            last_exc = exc
            time.sleep(1.5 * (attempt + 1))
    raise last_exc


def search_count(query, token):
    url = API + "/search/issues?" + urllib.parse.urlencode({"q": query, "per_page": 1})
    return int(api_json(url, token).get("total_count", 0))


def list_owned_repos(token):
    repos = []
    page = 1
    while True:
        url = API + "/users/%s/repos?%s" % (USER, urllib.parse.urlencode({"per_page": 100, "type": "owner", "page": page}))
        chunk = api_json(url, token)
        repos.extend(chunk)
        if len(chunk) < 100:
            break
        page += 1
    return [r for r in repos if not r.get("fork")]


def top_languages(lang_bytes):
    """Return [(name, pct)] normalized to 100.0 across the six largest non-trivial languages."""
    total = sum(lang_bytes.values())
    if total <= 0:
        return []
    ranked = sorted(lang_bytes.items(), key=lambda kv: (-kv[1], kv[0]))
    ranked = [(name, value) for name, value in ranked if value / total >= 0.001][:6]
    if not ranked:
        ranked = sorted(lang_bytes.items(), key=lambda kv: (-kv[1], kv[0]))[:6]
    subtotal = sum(v for _, v in ranked)
    raw = [v / subtotal * 1000 for _, v in ranked]  # tenths of a percent
    tenths = [int(x) for x in raw]
    remaining = 1000 - sum(tenths)
    order = sorted(range(len(raw)), key=lambda i: raw[i] - tenths[i], reverse=True)
    for i in order[:max(0, remaining)]:
        tenths[i] += 1
    return [(ranked[i][0], tenths[i] / 10.0) for i in range(len(ranked))]


def calc_streaks(days, today):
    """days: {date: contribution count}; current streak may end today or yesterday."""
    def count(day):
        return days.get(day, 0)

    cur = 0
    cursor = today if count(today) > 0 else today - dt.timedelta(days=1)
    while count(cursor) > 0 and cur < 4000:
        cur += 1
        cursor -= dt.timedelta(days=1)

    best = 0
    run = 0
    prev = None
    for day in sorted(days):
        if day > today:
            continue
        if count(day) > 0:
            run = run + 1 if prev is not None and (day - prev).days == 1 else 1
            best = max(best, run)
            prev = day
        else:
            run = 0
            prev = None
    return cur, best


def graphql_contrib(token, join, today, since):
    """All-time contributions + streaks from GraphQL, plus last-year commit/repo counts."""
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalPullRequestReviewContributions
          commitContributionsByRepository(maxRepositories: 100) {
            repository { nameWithOwner }
            contributions { totalCount }
          }
          pullRequestContributionsByRepository(maxRepositories: 100) {
            repository { nameWithOwner }
            contributions { totalCount }
          }
          issueContributionsByRepository(maxRepositories: 100) {
            repository { nameWithOwner }
            contributions { totalCount }
          }
          pullRequestReviewContributionsByRepository(maxRepositories: 100) {
            repository { nameWithOwner }
            contributions { totalCount }
          }
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }
    """

    def fetch(start, end):
        body = {
            "query": query,
            "variables": {
                "login": USER,
                "from": dt.datetime.combine(start, dt.time.min, tzinfo=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "to": dt.datetime.combine(end, dt.time.max, tzinfo=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
        }
        payload = api_get(API + "/graphql", token, body=body)
        if payload.get("errors"):
            raise RuntimeError("GraphQL errors: %s" % payload["errors"])
        return payload["data"]["user"]["contributionsCollection"]

    days = {}
    total = 0
    cursor = join
    while cursor <= today:
        end = min(cursor + dt.timedelta(days=364), today)
        coll = fetch(cursor, end)
        total += int(coll["contributionCalendar"]["totalContributions"])
        for week in coll["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                d = dt.date.fromisoformat(day["date"])
                if cursor <= d <= end:
                    days[d] = int(day["contributionCount"])
        cursor = end + dt.timedelta(days=1)

    last_year = fetch(since, today)
    repos = set()
    for field in ("commitContributionsByRepository", "pullRequestContributionsByRepository",
                  "issueContributionsByRepository", "pullRequestReviewContributionsByRepository"):
        for item in last_year.get(field) or []:
            if int(item["contributions"]["totalCount"]) > 0:
                repos.add(item["repository"]["nameWithOwner"])

    cur, longest = calc_streaks(days, today)
    return {
        "commits_year": int(last_year["totalCommitContributions"]),
        "total_contrib": total,
        "contributed_repos": len(repos),
        "current_streak": cur,
        "longest_streak": longest,
    }


def calendar_days_html(start, end):
    url = "https://github.com/users/%s/contributions?%s" % (USER, urllib.parse.urlencode({"from": start.isoformat(), "to": end.isoformat()}))
    html = http_get(url, accept=None)
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)<', html))
    days = {}
    for td in re.findall(r"<td[^>]*>", html):
        m_date = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', td)
        m_id = re.search(r'id="([^"]+)"', td)
        if not (m_date and m_id):
            continue
        day = dt.date.fromisoformat(m_date.group(1))
        if day < start or day > end:
            continue
        m_count = re.match(r"(\d+) contributions?", tips.get(m_id.group(1), ""))
        days[day] = int(m_count.group(1)) if m_count else 0
    return days


def public_contrib(owned, join, today, since, token):
    """Fallback for local runs without a token: contribution calendar HTML + REST commits."""
    days = {}
    for year in range(join.year, today.year + 1):
        start = max(join, dt.date(year, 1, 1))
        end = min(today, dt.date(year, 12, 31))
        if start <= end:
            days.update(calendar_days_html(start, end))

    total = sum(v for d, v in days.items() if d <= today)
    cur, longest = calc_streaks(days, today)

    since_iso = since.isoformat() + "T00:00:00Z"
    commits = 0
    active_repos = 0
    for repo in owned:
        count = 0
        page = 1
        while True:
            url = API + "/repos/%s/%s/commits?%s" % (
                USER, repo["name"],
                urllib.parse.urlencode({"author": USER, "since": since_iso, "per_page": 100, "page": page}),
            )
            chunk = api_json(url, token)
            count += len(chunk)
            if len(chunk) < 100:
                break
            page += 1
        commits += count
        if count > 0:
            active_repos += 1

    return {
        "commits_year": commits,
        "total_contrib": total,
        "contributed_repos": active_repos,
        "current_streak": cur,
        "longest_streak": longest,
    }


def collect():
    today = dt.datetime.now(dt.timezone.utc).date()
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    profile = api_get(API + "/users/" + USER, token)
    join = dt.date.fromisoformat(profile["created_at"][:10])
    owned = list_owned_repos(token)

    stars = sum(int(r.get("stargazers_count", 0)) for r in owned)
    lang_bytes = {}
    for repo in owned:
        if not repo.get("size"):
            continue
        langs = api_get(API + "/repos/%s/%s/languages" % (USER, repo["name"]), token)
        for name, value in langs.items():
            lang_bytes[name] = lang_bytes.get(name, 0) + int(value)

    prs = search_count("author:%s type:pr" % USER, token)
    issues = search_count("author:%s type:issue" % USER, token)

    since = today - dt.timedelta(days=365)
    contrib = None
    if token:
        try:
            contrib = graphql_contrib(token, join, today, since)
        except Exception as exc:
            print("GraphQL stats unavailable, using public fallback: %s" % exc, file=sys.stderr)
    if contrib is None:
        contrib = public_contrib(owned, join, today, since, token)

    data = {
        "stars": stars,
        "commits_year": contrib["commits_year"],
        "total_contrib": contrib["total_contrib"],
        "contributed_repos": contrib["contributed_repos"],
        "prs": prs,
        "issues": issues,
        "current_streak": contrib["current_streak"],
        "longest_streak": contrib["longest_streak"],
        "adventure_days": (today - join).days,
        "languages": top_languages(lang_bytes),
        "updated": today.isoformat(),
    }
    return data


# ---------------------------------------------------------------- svg rendering

def esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, content, size, fill, weight=None, anchor=None, spacing=None):
    attrs = ['x="%s"' % x, 'y="%s"' % y, 'font-size="%s"' % size, 'fill="%s"' % fill]
    if weight:
        attrs.append('font-weight="%s"' % weight)
    if anchor:
        attrs.append('text-anchor="%s"' % anchor)
    if spacing:
        attrs.append('letter-spacing="%s"' % spacing)
    return "<text %s>%s</text>" % (" ".join(attrs), content)


def pixel_icon(x, y, rows, color, px=3):
    out = []
    for r, row in enumerate(rows):
        for col, bit in enumerate(row):
            if bit == "1":
                out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x + col * px, y + r * px, px, px, color))
    return out


def build_svg(data, theme):
    c = PALETTES[theme]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" shape-rendering="crispEdges" role="img" aria-label="only1nn 存档数据">' % (W, H, W, H),
        "<title>only1nn 存档数据 · SAVE FILE 01</title>",
        '<rect x="4" y="4" width="%d" height="%d" fill="%s" stroke="%s" stroke-width="4"/>' % (W - 8, H - 8, c["panel"], c["border"]),
    ]

    # candy top strip (same rhythm as hud-card)
    strip = [("pink", 180), ("mint", 180), ("lemon", 180), ("blue", 180), ("purple", 180), ("coral", 192)]
    x = 4
    for key, width in strip:
        out.append('<rect x="%d" y="4" width="%d" height="6" fill="%s"/>' % (x, width, c[key]))
        x += width

    # header
    for i, key in enumerate(("pink", "mint", "lemon", "blue")):
        out.append('<rect x="%d" y="30" width="10" height="10" fill="%s"/>' % (24 + i * 12, c[key]))
    out.append(text(72, 43, "SAVE FILE 01 · 存档数据", 20, c["ink"], weight=700))
    out.append(text(1076, 42, "PLAYER %s · 更新 %s" % (USER, data["updated"]), 14, c["muted"], anchor="end"))
    out.append('<line x1="24" y1="56" x2="1076" y2="56" stroke="%s" stroke-width="2" stroke-dasharray="6 6"/>' % c["divider"])

    out.append('<g font-family="%s">' % FONT_STACK)

    # 2x2 key stat tiles
    tiles = [
        (24, 68, "pink", "star", "STARS", data["stars"], "获得星标"),
        (322, 68, "mint", "bolt", "COMMITS", data["commits_year"], "近一年提交"),
        (24, 174, "lemon", "sparkle", "TOTAL", data["total_contrib"], "累计贡献"),
        (322, 174, "blue", "folder", "REPOS", data["contributed_repos"], "近一年参与仓库"),
    ]
    for tx, ty, key, icon, label, value, caption in tiles:
        out.append('<rect x="%d" y="%d" width="282" height="94" fill="%s" stroke="%s" stroke-width="3"/>' % (tx, ty, c["cell_%s_bg" % key], c["cell_%s_line" % key]))
        out.extend(pixel_icon(tx + 18, ty + 16, ICONS[icon], c["cell_%s_icon" % key]))
        out.append(text(tx + 42, ty + 30, label, 13, c["cell_%s_label" % key], weight=700, spacing="1.5"))
        out.append(text(tx + 18, ty + 80, str(value), 42, c["ink"], weight=700))
        out.append(text(tx + 264, ty + 77, caption, 16, c["muted"], anchor="end"))

    # language skill tree
    out.append('<rect x="628" y="72" width="8" height="8" fill="%s"/>' % c["mint"])
    out.append(
        text(644, 83,
             '<tspan fill="%s">SKILL TREE</tspan><tspan fill="%s" font-weight="400"> / 公开仓库语言</tspan>' % (c["skill_label"], c["muted"]),
             14, c["ink"], weight=700)
    )
    langs = data["languages"]
    if not langs:
        out.append(text(628, 118, "暂无公开仓库语言数据", 15, c["muted"]))
    for i, (name, pct) in enumerate(langs[:6]):
        top = 94 + i * 29
        color = LANG_COLORS[i % len(LANG_COLORS)]
        filled = max(1, min(20, int(round(pct / 5.0)))) if pct > 0 else 0
        out.append(text(628, top + 20, esc(name), 15, c["ink"], weight=700))
        for seg in range(20):
            sx = 736 + seg * 13
            out.append('<rect x="%d" y="%d" width="11" height="12" fill="%s"/>' % (
                sx, top + 9, color if seg < filled else c["track"]))
        out.append(text(1076, top + 20, "%.1f%%" % pct, 15, c["ink"], weight=700, anchor="end"))

    # adventure log strip
    out.append('<line x1="24" y1="281" x2="1076" y2="281" stroke="%s" stroke-width="2" stroke-dasharray="6 6"/>' % c["divider"])
    out.append('<rect x="24" y="299" width="8" height="8" fill="%s"/>' % c["coral"])
    out.append(text(38, 311, "冒险记录", 15, c["ink"], weight=700))

    badges = [
        ("pink", "PR %d" % data["prs"]),
        ("blue", "Issue %d" % data["issues"]),
        ("coral", "当前连击 %d 天" % data["current_streak"]),
        ("lemon", "最长连击 %d 天" % data["longest_streak"]),
        ("mint", "冒险天数 %d 天" % data["adventure_days"]),
    ]
    for i, (key, label) in enumerate(badges):
        bx = 132 + i * 191
        out.append('<rect x="%d" y="292" width="180" height="30" fill="%s" stroke="%s" stroke-width="2"/>' % (
            bx, c["badge_%s_bg" % key], c["badge_%s_line" % key]))
        out.append(text(bx + 90, 312, esc(label), 14, c["ink"], weight=700, anchor="middle"))

    out.append("</g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    try:
        data = collect()
        svgs = {theme: build_svg(data, theme) for theme in ("light", "dark")}
    except Exception as exc:
        print("ERROR: could not build save data stats: %s" % exc, file=sys.stderr)
        sys.exit(1)

    for theme, svg in svgs.items():
        path = os.path.join(ASSETS, "stats-%s.svg" % theme)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                if f.read() == svg:
                    print("assets/stats-%s.svg unchanged" % theme)
                    continue
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print("wrote assets/stats-%s.svg" % theme)
    print("stats:", json.dumps({k: v for k, v in data.items() if k != "languages"}, ensure_ascii=False))
    print("languages:", data["languages"])


if __name__ == "__main__":
    main()
