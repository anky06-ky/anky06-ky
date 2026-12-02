"""Generate self-hosted animated GitHub Analytics SVGs (Stats, Streak, Top Languages).

Runs inside GitHub Actions (using GITHUB_TOKEN) or locally (using GITHUB_TOKEN env
or git credential manager), writing:
    <out_dir>/stats-card.svg
    <out_dir>/streak-card.svg
    <out_dir>/langs-card.svg

Zero external third-party API dependency (never breaks with Vercel 503 errors).
"""
from datetime import datetime, timezone, timedelta
import json
import math
import os
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

USERNAME = os.environ.get("GITHUB_USERNAME", "anky06-ky")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist")
os.makedirs(OUT, exist_ok=True)

P1, P2, P3, P4 = "#6a4fc7", "#8e6fd1", "#b39ddb", "#d1c4e9"
CYAN, PINK, MINT = "#67e8f9", "#f472b6", "#50fa7b"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
VN_TZ = timezone(timedelta(hours=7))

BORDER_DEF = f"""<linearGradient id="border" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{P1}"/><stop offset=".35" stop-color="{P4}"/>
    <stop offset=".55" stop-color="{CYAN}" stop-opacity=".75"/><stop offset=".75" stop-color="{P2}"/><stop offset="1" stop-color="{P1}"/>
    <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="7s" repeatCount="indefinite"/>
  </linearGradient>"""

SHINE_DEF = """<linearGradient id="shine" x1="0" x2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".07"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>"""


def get_token():
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok.strip()
    env = {**os.environ, "GCM_INTERACTIVE": "never", "GIT_TERMINAL_PROMPT": "0"}
    p = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True, text=True, env=env, timeout=15
    )
    for line in p.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("No GITHUB_TOKEN available")


TOKEN = get_token()


def graphql(query, variables=None):
    payload = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "anky06-ky-profile-stats",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]


def fetch_all_data():
    q_profile = """
    query($login: String!) {
      user(login: $login) {
        name
        createdAt
        followers { totalCount }
        pullRequests(first: 1) { totalCount }
        issues(first: 1) { totalCount }
        repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) {
          totalCount
        }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: UPDATED_AT, direction: DESC}) {
          totalCount
          nodes {
            name
            isPrivate
            stargazerCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
      }
    }
    """
    user = graphql(q_profile, {"login": USERNAME})["user"]
    created_dt = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    now_vn = datetime.now(VN_TZ)
    start_year = created_dt.year
    end_year = now_vn.year

    # Fetch daily contribution calendar across all years since account creation
    day_counts = {}
    total_commits = 0
    for yr in range(start_year, end_year + 1):
        q_yr = """
        query($login: String!, $from: DateTime!, $to: DateTime!) {
          user(login: $login) {
            contributionsCollection(from: $from, to: $to) {
              totalCommitContributions
              restrictedContributionsCount
              contributionCalendar {
                weeks {
                  contributionDays {
                    date
                    contributionCount
                  }
                }
              }
            }
          }
        }
        """
        cc = graphql(
            q_yr,
            {"login": USERNAME, "from": f"{yr}-01-01T00:00:00Z", "to": f"{yr}-12-31T23:59:59Z"},
        )["user"]["contributionsCollection"]
        total_commits += cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
        for w in cc["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                dt_str = d["date"]
                day_counts[dt_str] = max(day_counts.get(dt_str, 0), d["contributionCount"])

    # Compute total contributions, longest streak, and current streak
    today_str = now_vn.strftime("%Y-%m-%d")
    yesterday_str = (now_vn - timedelta(days=1)).strftime("%Y-%m-%d")

    sorted_days = sorted(d for d in day_counts.keys() if d <= today_str)
    total_contribs = sum(day_counts[d] for d in sorted_days)

    longest_len, longest_start, longest_end = 0, None, None
    run_len, run_start = 0, None
    prev_date = None
    for d in sorted_days:
        cnt = day_counts[d]
        cur_date = datetime.strptime(d, "%Y-%m-%d").date()
        if cnt > 0:
            if prev_date and (cur_date - prev_date).days == 1 and run_len > 0:
                run_len += 1
            else:
                run_len = 1
                run_start = d
            if run_len >= longest_len:
                longest_len, longest_start, longest_end = run_len, run_start, d
        else:
            run_len = 0
            run_start = None
        prev_date = cur_date

    # Current streak: walk backwards from today (or yesterday if today is 0 so far)
    anchor = today_str if day_counts.get(today_str, 0) > 0 else yesterday_str
    cur_len, cur_start, cur_end = 0, None, None
    if day_counts.get(anchor, 0) > 0:
        cur_end = anchor
        d_iter = datetime.strptime(anchor, "%Y-%m-%d").date()
        while day_counts.get(d_iter.strftime("%Y-%m-%d"), 0) > 0:
            cur_len += 1
            cur_start = d_iter.strftime("%Y-%m-%d")
            d_iter -= timedelta(days=1)

    # Stars and languages across public owned repos (excluding *-old-backup private backups)
    total_stars = 0
    lang_sizes = {}
    lang_colors = {}
    for repo in user["repositories"]["nodes"]:
        if repo["name"].endswith("-old-backup"):
            continue
        total_stars += repo["stargazerCount"]
        for edge in repo["languages"]["edges"]:
            lname = edge["node"]["name"]
            lcol = edge["node"]["color"] or P3
            lang_sizes[lname] = lang_sizes.get(lname, 0) + edge["size"]
            lang_colors[lname] = lcol

    top_langs = sorted(lang_sizes.items(), key=lambda kv: kv[1], reverse=True)[:8]
    total_lang_bytes = sum(v for _, v in top_langs) or 1
    top_langs_pct = [
        (name, (size / total_lang_bytes) * 100.0, lang_colors[name])
        for name, size in top_langs
    ]

    # Simple rank score based on commits, stars, PRs, issues, followers
    score = (
        min(total_commits / 500.0, 1.5) * 40
        + min(total_stars / 25.0, 1.2) * 20
        + min(user["pullRequests"]["totalCount"] / 20.0, 1.0) * 15
        + min(user["issues"]["totalCount"] / 20.0, 1.0) * 10
        + min(user["repositories"]["totalCount"] / 20.0, 1.0) * 15
    )
    pct = max(25.0, min(96.0, score))
    if pct >= 85:
        grade = "A+"
    elif pct >= 72:
        grade = "A"
    elif pct >= 58:
        grade = "B+"
    elif pct >= 44:
        grade = "B"
    else:
        grade = "C+"

    return {
        "name": user["name"] or USERNAME,
        "created_label": created_dt.strftime("%b %d, %Y").replace(" 0", " "),
        "stars": total_stars,
        "commits": total_commits,
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "contributed_to": user["repositoriesContributedTo"]["totalCount"],
        "grade": grade,
        "grade_pct": pct,
        "total_contribs": total_contribs,
        "cur_streak": cur_len,
        "cur_start": cur_start,
        "cur_end": cur_end,
        "longest_streak": longest_len,
        "longest_start": longest_start,
        "longest_end": longest_end,
        "top_langs": top_langs_pct,
        "updated_date": today_str,
    }


def fmt_range(a, b):
    if not a or not b:
        return "—"
    da = datetime.strptime(a, "%Y-%m-%d")
    db = datetime.strptime(b, "%Y-%m-%d")
    fa = da.strftime("%b %d").replace(" 0", " ")
    fb = db.strftime("%b %d").replace(" 0", " ")
    if da.year != db.year:
        return f"{fa}, {da.year} - {fb}, {db.year}"
    return f"{fa} - {fb}" if a != b else fa


def write_svg(filename, svg):
    ET.fromstring(svg.encode("utf-8"))
    with open(os.path.join(OUT, filename), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def render_stats_card(d):
    W, H = 400, 195
    rows = [
        ("★", "Total Stars Earned", str(d["stars"])),
        ("◷", "Total Commits", f"{d['commits']:,}"),
        ("⎇", "Total PRs", str(d["prs"])),
        ("◎", "Total Issues", str(d["issues"])),
        ("▤", "Contributed to", str(d["contributed_to"])),
    ]
    rows_svg = []
    for i, (ic, lbl, val) in enumerate(rows):
        y = 70 + i * 24
        rows_svg.append(
            f'<text x="24" y="{y}" class="ic">{ic}</text>'
            f'<text x="44" y="{y}" class="lbl">{escape(lbl)}:</text>'
            f'<text x="236" y="{y}" text-anchor="end" class="val">{escape(val)}</text>'
        )

    r = 38
    circ = 2 * math.pi * r
    dash = circ * (d["grade_pct"] / 100.0)
    offset = circ - dash

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#161030"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{P3}"/><stop offset="1" stop-color="{P1}"/>
  </linearGradient>
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14"/></clipPath>
</defs>
<style>
  .title {{ font:700 15.5px {FONT}; fill:{P3} }}
  .ic    {{ font:700 13px {FONT}; fill:{P3} }}
  .lbl   {{ font:600 12.5px {FONT}; fill:#c9d1d9 }}
  .val   {{ font:700 13px {MONO}; fill:#ffffff }}
  .grade {{ font:800 24px {FONT}; fill:#ffffff }}
  .sub   {{ font:600 9.5px {MONO}; fill:#8b949e; letter-spacing:1px }}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  <rect x="-200" y="0" width="140" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-200;620" dur="6s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="24" y="34" class="title">{escape(d["name"])}'s GitHub Stats</text>
<line x1="24" y1="46" x2="244" y2="46" stroke="{P2}" stroke-opacity=".24" stroke-width="1"/>
{''.join(rows_svg)}

<!-- Animated Rank Ring -->
<g transform="translate(322, 108)">
  <circle cx="0" cy="0" r="{r}" fill="none" stroke="{P1}" stroke-opacity=".24" stroke-width="7"/>
  <circle cx="0" cy="0" r="{r}" fill="none" stroke="url(#ring)" stroke-width="7" stroke-linecap="round"
          stroke-dasharray="{circ:.1f}" stroke-dashoffset="{offset:.1f}" transform="rotate(-90)">
    <animate attributeName="stroke-dashoffset" from="{circ:.1f}" to="{offset:.1f}" dur="0.8s" fill="freeze"/>
  </circle>
  <circle cx="0" cy="0" r="{r + 6}" fill="none" stroke="{P3}" stroke-opacity=".22" stroke-width="1" stroke-dasharray="4 5">
    <animateTransform attributeName="transform" type="rotate" values="0;360" dur="18s" repeatCount="indefinite"/>
  </circle>
  <text x="0" y="8" text-anchor="middle" class="grade">{escape(d["grade"])}</text>
  <text x="0" y="60" text-anchor="middle" class="sub">UPDATED {d["updated_date"]}</text>
</g>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="none" stroke="url(#border)" stroke-width="2"/>
</svg>
"""
    write_svg("stats-card.svg", svg)


def render_streak_card(d):
    W, H = 410, 195
    cur_rng = fmt_range(d["cur_start"], d["cur_end"])
    long_rng = fmt_range(d["longest_start"], d["longest_end"])
    total_rng = f"{d['created_label']} - Present"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#161030"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <linearGradient id="sring" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{P4}"/><stop offset=".5" stop-color="{P2}"/><stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14"/></clipPath>
</defs>
<style>
  .big   {{ font:800 28px {FONT}; fill:#ffffff }}
  .cur   {{ font:800 32px {FONT}; fill:#ffffff }}
  .lbl   {{ font:600 12px {FONT}; fill:#c9d1d9 }}
  .clbl  {{ font:700 12.5px {FONT}; fill:{P3} }}
  .date  {{ font:500 9.6px {MONO}; fill:#8b949e }}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  <rect x="-200" y="0" width="140" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-200;640" dur="6s" begin="1.4s" repeatCount="indefinite"/>
  </rect>
</g>

<!-- Dividers -->
<line x1="136" y1="28" x2="136" y2="167" stroke="{P2}" stroke-opacity=".28" stroke-width="1"/>
<line x1="274" y1="28" x2="274" y2="167" stroke="{P2}" stroke-opacity=".28" stroke-width="1"/>

<!-- Left: Total Contributions -->
<text x="68" y="84" text-anchor="middle" class="big">{d["total_contribs"]:,}</text>
<text x="68" y="114" text-anchor="middle" class="lbl">Total</text>
<text x="68" y="130" text-anchor="middle" class="lbl">Contributions</text>
<text x="68" y="156" text-anchor="middle" class="date">{escape(total_rng)}</text>

<!-- Center: Current Streak -->
<g transform="translate(205, 76)">
  <circle cx="0" cy="0" r="39" fill="none" stroke="url(#sring)" stroke-width="5"/>
  <circle cx="0" cy="0" r="44" fill="none" stroke="{P3}" stroke-width="1.2" opacity=".45">
    <animate attributeName="r" values="39;50" dur="2.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".65;0" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <!-- Flame badge on top of ring -->
  <circle cx="0" cy="-39" r="11" fill="#120d26"/>
  <path d="M0 -47 C4 -42 6 -38 3 -34 C2 -32.5 -2 -32.5 -3 -34 C-6 -38 -4 -42 0 -47 Z" fill="{P3}">
    <animateTransform attributeName="transform" type="scale" values="1;1.15;1" dur="1.6s" repeatCount="indefinite"/>
  </path>
  <text x="0" y="11" text-anchor="middle" class="cur">{d["cur_streak"]}</text>
</g>
<text x="205" y="142" text-anchor="middle" class="clbl">Current Streak</text>
<text x="205" y="162" text-anchor="middle" class="date">{escape(cur_rng)}</text>

<!-- Right: Longest Streak -->
<text x="342" y="84" text-anchor="middle" class="big">{d["longest_streak"]}</text>
<text x="342" y="114" text-anchor="middle" class="lbl">Longest</text>
<text x="342" y="130" text-anchor="middle" class="lbl">Streak</text>
<text x="342" y="156" text-anchor="middle" class="date">{escape(long_rng)}</text>

<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="none" stroke="url(#border)" stroke-width="2"/>
</svg>
"""
    write_svg("streak-card.svg", svg)


def render_langs_card(d):
    W, H = 360, 195
    bar_x, bar_y, bar_w, bar_h = 22, 50, W - 44, 10
    segs = []
    cx = float(bar_x)
    for name, pct, col in d["top_langs"]:
        sw = max(2.0, bar_w * (pct / 100.0))
        segs.append(f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{col}"/>')
        cx += sw

    legend = []
    for idx, (name, pct, col) in enumerate(d["top_langs"]):
        col_i = idx // 4
        row_i = idx % 4
        lx = 22 + col_i * 165
        ly = 84 + row_i * 25
        short_name = "Jupyter" if name == "Jupyter Notebook" else (name if len(name) <= 13 else name[:12] + "…")
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{col}"/>'
            f'<text x="{lx + 15}" y="{ly}" class="lbl">{escape(short_name)}</text>'
            f'<text x="{lx + 152}" y="{ly}" text-anchor="end" class="pct">{pct:.1f}%</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#161030"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14"/></clipPath>
  <clipPath id="barclip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5"/></clipPath>
</defs>
<style>
  .title {{ font:700 15.5px {FONT}; fill:{P3} }}
  .lbl   {{ font:500 11.5px {FONT}; fill:#c9d1d9 }}
  .pct   {{ font:600 11px {MONO}; fill:#8b949e }}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  <rect x="-200" y="0" width="140" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-200;580" dur="6s" begin="2.8s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="22" y="34" class="title">Most Used Languages</text>
<g clip-path="url(#barclip)">
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="#21262d"/>
  {''.join(segs)}
</g>
{''.join(legend)}
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="none" stroke="url(#border)" stroke-width="2"/>
</svg>
"""
    write_svg("langs-card.svg", svg)


def main():
    data = fetch_all_data()
    render_stats_card(data)
    render_streak_card(data)
    render_langs_card(data)
    print(
        f"Generated analytics SVGs in {OUT}: "
        f"stars={data['stars']} commits={data['commits']} total={data['total_contribs']} "
        f"streak={data['cur_streak']} ({data['cur_start']}..{data['cur_end']}) longest={data['longest_streak']}"
    )


if __name__ == "__main__":
    main()
