"""Fetch GitHub profile statistics and generate assets/pixel-stats.svg and pixel-stats-phone.svg."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from pixel_svg import (
    PALETTE,
    render_pixel_bar,
    render_pixel_text,
    render_rpg_window,
    text_width,
    wrap_svg,
)

GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"

GRAPHQL_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(
      first: 100
      ownerAffiliations: OWNER
      isFork: false
      orderBy: { field: PUSHED_AT, direction: DESC }
    ) {
      nodes {
        languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
  }
}
"""

DEFAULT_SEED_DATA = {
    # Snapshot of real values from 2026-11-28, used only for offline previews (--seed).
    "commits": 426,
    "contributions": 488,
    "prs": 53,
    "active_days": 58,
    "languages": [
        {"name": "Dart", "pct": 39.42},
        {"name": "TypeScript", "pct": 22.51},
        {"name": "JavaScript", "pct": 17.13},
        {"name": "GDScript", "pct": 8.94},
        {"name": "Python", "pct": 7.56},
    ],
    "synced_at": "2026-11-28",
}


def count_active_days(days: list[dict]) -> int:
    """Return how many calendar days had at least one contribution."""
    return sum(1 for day in days if day["contributionCount"] > 0)


def fetch_github_stats(username: str, token: str) -> dict:
    """Query GitHub GraphQL API for user stats and language distribution."""
    now = dt.datetime.now(dt.timezone.utc)
    one_year_ago = now - dt.timedelta(days=365)
    payload = json.dumps(
        {
            "query": GRAPHQL_QUERY,
            "variables": {
                "login": username,
                "from": one_year_ago.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "to": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        GITHUB_GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Theeraphat-S-Pixel-Stats/1.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub GraphQL HTTP {exc.code}: {detail}") from exc

    if "errors" in body:
        raise RuntimeError(f"GitHub GraphQL errors: {body['errors']}")

    user = body["data"]["user"]
    if not user:
        raise RuntimeError(f"GitHub user '{username}' not found")

    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [day for week in cal["weeks"] for day in week["contributionDays"]]
    active_days = count_active_days(days)

    lang_totals: dict[str, int] = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_totals[name] = lang_totals.get(name, 0) + edge["size"]

    total_bytes = sum(lang_totals.values()) or 1
    sorted_langs = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)[:5]
    languages = [
        {"name": name, "pct": round(size * 100.0 / total_bytes, 2)}
        for name, size in sorted_langs
    ]

    commits = cc["totalCommitContributions"]
    prs = cc["totalPullRequestContributions"]
    contributions = cal["totalContributions"]

    return {
        "commits": commits,
        "contributions": contributions,
        "prs": prs,
        "active_days": active_days,
        "languages": languages,
        "synced_at": now.strftime("%Y-%m-%d"),
    }


def build_stats_svg(data: dict, phone: bool = False) -> str:
    """Render the past-year stats and repo languages in one panel.

    The phone version stacks the two halves in a panel half as wide, so its text is twice as big.
    """
    P = PALETTE

    def text(s: str, x: int, y: int, color: str, font: str = "4x6", scale: int = 1) -> str:
        shadow = P["border_dark"] if font == "5x7" else None
        return render_pixel_text(s, x, y, color, scale=scale, spacing=1, font=font, shadow_color=shadow)

    def text_right(s: str, right: int, y: int, color: str) -> str:
        return text(s, right - text_width(s, font="4x6"), y, color)

    def line(x: int, y: int, w: int) -> str:
        return f'<rect x="{x}" y="{y}" width="{w}" height="1" fill="{P["grid_line"]}"/>'

    # One accent: the total and the top language lead, the rest stay neutral.
    activity = [text("PAST YEAR", 9, 10, P["text_hi"], "5x7"), line(9, 20, 123)]
    for x, y, label, key in [
        (9, 26, "CONTRIBUTIONS", "contributions"),
        (78, 26, "COMMITS", "commits"),
        (9, 53, "PULL REQUESTS", "prs"),
        (78, 53, "ACTIVE DAYS", "active_days"),
    ]:
        color = P["cyan"] if key == "contributions" else P["text_hi"]
        activity += [text(str(data[key]), x, y, color, "5x7", 2), text(label, x, y + 16, P["text_mid"])]

    languages = [text("REPO LANGUAGES", 145, 10, P["text_hi"], "5x7"), line(145, 20, 126)]
    for idx, lang in enumerate(data.get("languages", [])[:5]):
        y = 26 + idx * 10
        pct = float(lang["pct"])
        languages += [
            text(str(lang["name"])[:10], 145, y, P["text_hi"]),
            # Bar length is the real share of all code, so 40% fills 40% of the track.
            render_pixel_bar(
                200, y, 45, 6, ratio=pct / 100,
                fill=P["cyan"] if idx == 0 else P["frame_corner"],
                hi=P["border_corner"] if idx == 0 else P["text_dim"],
                segmented=False,
            ),
            text_right(f"{pct:.1f}%", 271, y, P["text_mid"]),
        ]

    synced = f'LAST CHANGE {data["synced_at"]}'
    if phone:
        w, h = 140, 168
        body = [
            render_rpg_window(2, 2, w - 4, h - 4),
            f'<g transform="translate(-2 0)">{"".join(activity)}</g>',
            f'<g transform="translate(-138 72)">{"".join(languages)}</g>',
            line(7, 151, 126),
            text(synced, 7, 155, P["text_dim"]),
        ]
    else:
        w, h = 280, 96
        body = [
            render_rpg_window(2, 2, w - 4, h - 4),
            *activity,
            *languages,
            line(9, 79, 262),
            text("AUTO-SYNCED VIA GITHUB ACTIONS", 9, 83, P["text_dim"]),
            text_right(synced, 271, 83, P["text_dim"]),
        ]

    return wrap_svg(
        w,
        h,
        px_scale=3,
        title="Theeraphat-S GitHub activity",
        desc="Auto-updated GitHub commits, contributions, pull requests, active days, and top languages by code size across owned repositories.",
        body="\n  ".join(body),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Pixel RPG GitHub Stats SVG.")
    parser.add_argument("--user", default="Theeraphat-S", help="GitHub username")
    parser.add_argument(
        "--output",
        default=str(SCRIPT_DIR.parent.parent / "assets" / "pixel-stats.svg"),
        help="Output SVG file path; the phone version is written beside it as *-phone.svg",
    )
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Use seeded baseline stats if GITHUB_TOKEN is unavailable (local preview).",
    )
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("METRICS_TOKEN")
    if token:
        data = fetch_github_stats(args.user, token)
    elif args.seed:
        data = DEFAULT_SEED_DATA
    else:
        print(
            "Error: GITHUB_TOKEN or METRICS_TOKEN must be set (pass --seed for offline preview).",
            file=sys.stderr,
        )
        return 1

    # Fingerprint the numbers (not the sync date) so a day with no new activity
    # leaves the file untouched and the workflow makes no commit.
    stats_only = {k: v for k, v in data.items() if k != "synced_at"}
    fingerprint = f"<!-- stats:{json.dumps(stats_only, sort_keys=True)} -->"
    out_path = Path(args.output)
    phone_path = out_path.with_name(f"{out_path.stem}-phone{out_path.suffix}")
    if all(p.exists() and fingerprint in p.read_text(encoding="utf-8") for p in (out_path, phone_path)):
        print(f"Stats unchanged; kept {out_path}")
        return 0

    out_path.parent.mkdir(parents=True, exist_ok=True)
    for path, phone in ((out_path, False), (phone_path, True)):
        svg_content = build_stats_svg(data, phone).replace("</svg>\n", f"  {fingerprint}\n</svg>\n")
        path.write_text(svg_content, encoding="utf-8", newline="\n")
        print(f"Generated {path} ({len(svg_content)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
