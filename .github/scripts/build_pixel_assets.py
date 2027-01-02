"""Build every static pixel-art SVG used by README.md.

Run from the repository root:

    python .github/scripts/build_pixel_assets.py

pixel-stats.svg is not built here; update_pixel_stats.py regenerates it daily.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import pixel_art as art
from pixel_svg import (
    PALETTE,
    render_pixel_text,
    render_rpg_window,
    render_sprite,
    text_width,
    wrap_svg,
)

P = PALETTE
DARK = P["border_dark"]

def text(s: str, x: int, y: int, color: str, font: str = "5x7", scale: int = 1, shadow: bool = False) -> str:
    return render_pixel_text(
        s, x, y, color, scale=scale, spacing=1, font=font,
        shadow_color=DARK if shadow else None, shadow_dx=scale, shadow_dy=scale,
    )


def rect(x: int, y: int, w: int, h: int, fill: str, extra: str = "") -> str:
    extra = f" {extra}" if extra else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


# ---------------------------------------------------------------------------
# Hero banner
# ---------------------------------------------------------------------------

def build_hero() -> str:
    bright = {"hi": P["border_hi"], "mid": P["border_mid"], "corner": P["border_corner"]}
    handle = "@THEERAPHAT-S"
    parts = [
        render_rpg_window(2, 2, 102, 88, fill="#0c1222", **bright),
        render_rpg_window(108, 2, 170, 88, **bright),
        art.HERO_SCENE,
        text("OVEN", 115, 12, P["gold_hi"], font="4x6"),
        text(handle, 271 - text_width(handle, font="4x6"), 12, P["text_dim"], font="4x6"),
        # Name and role only: the facts below the banner are in the README text, and
        # small 4x6 rows here shrink to ~5px on phones.
        text("THEERAPHAT", 115, 25, P["text_hi"], scale=2, shadow=True),
        text("SRIMONTHA", 115, 43, P["text_hi"], scale=2, shadow=True),
        rect(115, 67, 156, 12, P["bg_slot"]),
        rect(115, 67, 2, 12, P["cyan"]),
        text("MOBILE & SUPER-APP ENGINEER", 121, 70, P["cyan"], font="4x6"),
    ]
    styles = """
    @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0.15; } }
    @keyframes twinkleA { 0%, 100% { opacity: 1; } 50% { opacity: 0.25; } }
    @keyframes twinkleB { 0%, 100% { opacity: 0.3; } 50% { opacity: 1; } }
    @keyframes steamRise {
      0%, 100% { transform: translateY(0px); opacity: 0.75; }
      50% { transform: translateY(-2px); opacity: 0.25; }
    }
    @keyframes devBob { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(1px); } }
    .cursor, .beacon { animation: blink 1.1s steps(1, end) infinite; }
    .twinkle-a, .pulse-cyan { animation: twinkleA 2.6s steps(2, end) infinite; }
    .twinkle-b, .pulse-green { animation: twinkleB 3.1s steps(2, end) infinite; }
    .steam-a { animation: steamRise 2.2s steps(2, end) infinite; }
    .steam-b { animation: steamRise 2.2s steps(2, end) infinite 1.1s; }
    .dev-bob { animation: devBob 1.8s steps(1, end) infinite; }
    @media (prefers-reduced-motion: reduce) {
      .cursor, .beacon, .twinkle-a, .twinkle-b, .pulse-cyan, .pulse-green,
      .steam-a, .steam-b, .dev-bob { animation: none; }
    }"""
    return wrap_svg(
        280, 92, 3,
        "Theeraphat Srimontha (Oven) — Mobile & Super-App Engineer",
        "Pixel hero banner: a developer coding at night beside a panel with "
        "the name Theeraphat Srimontha and the role Mobile & Super-App Engineer.",
        "\n  ".join(parts), styles,
    )


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

def build_footer() -> str:
    parts = [
        render_rpg_window(2, 2, 276, 46, fill="#0b1121"),
        art.FOOTER_SCENE,
        render_sprite(art.FOOTER_CAT, art.FOOTER_CAT_PALETTE, 26, 30),
        text("THANKS FOR VISITING", 92, 16, P["text_hi"], shadow=True),
        text("SAY HELLO BY EMAIL", 92, 28, P["text_mid"], font="4x6"),
    ]
    styles = """
    @keyframes fireGlow { 0%, 100% { opacity: 1; } 50% { opacity: 0.78; } }
    .fire { animation: fireGlow 1.6s steps(2, end) infinite; }
    @media (prefers-reduced-motion: reduce) { .fire { animation: none; } }"""
    return wrap_svg(
        280, 50, 3, "Thanks for visiting",
        "Pixel night scene: a black cat asleep beside a campfire. Thanks for visiting, say hello by email.",
        "\n  ".join(parts), styles,
    )


# ---------------------------------------------------------------------------
# Heading icons
# ---------------------------------------------------------------------------

def build_icon(title: str, grid: list[str], palette: dict[str, str]) -> str:
    return wrap_svg(16, 16, 2, title, f"16x16 pixel icon: {title}", render_sprite(grid, palette))


# ---------------------------------------------------------------------------
# Buttons
# ---------------------------------------------------------------------------

def build_button(
    label: str, title: str, glyph: list[str], glyph_pal: dict[str, str],
    mid: str, hi: str, fill: str, width: int | None = None, top: int = 0,
) -> str:
    """15px-tall pixel button; text is 4x6 with a 1px drop shadow and 6px side padding.

    top adds transparent rows above the frame: GitHub strips margin attributes from README images.
    """
    gw = len(glyph[0])
    tw = text_width(label, font="4x6")
    content = gw + 4 + tw
    pad = 7
    w = width or content + 2 * pad
    if content + 2 * pad > w:
        raise ValueError(f"button label {label!r} needs {content + 2 * pad}px, has {w}px")
    gx = (w - content) // 2
    tx = gx + gw + 4
    parts = [
        render_rpg_window(0, top, w, 15, fill=fill, outer=DARK, hi=hi, mid=mid, with_rivets=False),
        render_sprite(glyph, glyph_pal, gx, top + 4),
        text(label, tx, top + 5, P["text_hi"], font="4x6", shadow=True),
    ]
    return wrap_svg(w, 15 + top, 2, title, f"Pixel button: {label}", "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Project scenes: no lettering, so they read the same on a phone
# ---------------------------------------------------------------------------

def shop_front(x: int, w: int, stripe: str) -> str:
    """Lit shop with a striped awning, standing on the pavement at y=66. w is a multiple of 8."""
    parts = [
        rect(x + 2, 34, w - 4, 32, DARK),
        rect(x + 3, 34, w - 6, 32, P["bg_inner"]),
        rect(x + 6, 40, w - 12, 18, P["gold_dark"]),
        rect(x + 6, 40, w - 12, 3, P["gold"]),
        rect(x + 4, 57, w - 8, 3, P["text_dim"]),
        rect(x, 24, w, 2, DARK),
    ]
    for i in range(w // 8):
        color = P["text_hi"] if i % 2 else stripe
        parts += [rect(x + i * 8, 26, 8, 10, color), rect(x + i * 8 + 1, 36, 6, 2, color)]
    return "\n  ".join(parts)


def build_pinto_scene() -> str:
    """Night street: the Pinto sign beside a food stall and a merchant's shop."""
    city = [(5, 30, 14), (70, 20, 16), (86, 32, 10), (168, 14, 18), (186, 28, 8), (262, 22, 13)]
    stars = [(12, 12), (74, 10), (98, 15), (120, 9), (146, 14), (196, 11), (224, 16), (250, 10)]
    parts = [render_rpg_window(2, 2, 276, 76, fill="#0b1121")]
    parts += [rect(x, y, w, 66 - y, "#152142") for x, y, w in city]
    parts += [rect(x + 3, y + 5, 1, 1, P["gold_hi"]) for x, y, _ in city]
    parts += [rect(x, y, 1, 1, P["border_corner"]) for x, y in stars]
    parts += [
        rect(5, 66, 270, 9, P["bg_panel"]),
        rect(5, 66, 270, 1, P["border_mid"]),
        rect(28, 55, 3, 11, P["frame_corner"]),
        rect(53, 55, 3, 11, P["frame_corner"]),
        render_rpg_window(19, 9, 46, 46, fill=art.PINTO_LOGO_PALETTE["D"], mid=P["emerald_dark"],
                          hi=P["emerald_hi"], with_rivets=False),
        render_sprite(art.PINTO_LOGO, art.PINTO_LOGO_PALETTE, 22, 12),
        shop_front(92, 72, P["rose"]),
        shop_front(184, 72, P["emerald"]),
    ]
    parts += [render_sprite(art.BOWL, art.BOWL_PALETTE, x, 47) for x in (106, 135)]
    parts += [render_sprite(art.BAG, art.BAG_PALETTE, x, 48) for x in (197, 215, 233)]
    parts.append(render_sprite(art.FOOTER_CAT, art.FOOTER_CAT_PALETTE, 68, 58))
    return wrap_svg(280, 80, 3, "Pinto App",
                    "Pixel night street: the Pinto sign, a noodle stall, a shop and a sleeping cat.",
                    "\n  ".join(parts))


def build_ncd_scene() -> str:
    """Heart monitor: everything is drawn in 3px blocks, with the beat repeated across the screen."""
    px, ox, oy = 3, 29, -2  # block size and where the 32x32 emblem grid starts, in blocks
    heart = {(7 + ox + c, 7 + oy + r) for r, row in enumerate(art.HEART) for c, ch in enumerate(row) if ch != "."}
    trace = {(x + ox + beat * 24, y + oy) for beat in (-1, 0, 1) for x, y in art.EKG_TRACE}
    trace |= {(x, 12 + oy) for x in (*range(9), *range(81, 90))}  # flat line out to both edges

    def blocks(points: set[tuple[int, int]], color: str) -> str:
        d = "".join(f"M{5 + x * px} {5 + y * px}h{px}v{px}h-{px}z" for x, y in sorted(points))
        return f'<path d="{d}" fill="{color}"/>'

    parts = [render_rpg_window(2, 2, 276, 76)]
    parts += [rect(x, 5, 1, 70, P["bg_inner"]) for x in range(19, 275, 15)]
    parts += [rect(5, y, 270, 1, P["bg_inner"]) for y in range(19, 75, 15)]
    parts += [
        render_sprite(art.HEART, art.HEART_PALETTE, 5 + (7 + ox) * px, 5 + (7 + oy) * px, scale=px),
        blocks(trace - heart, P["cyan"]),
        blocks(trace & heart, P["text_hi"]),
    ]
    return wrap_svg(280, 80, 3, "NCD Screening", "Pixel heart on a monitor with an EKG trace running through it.",
                    "\n  ".join(parts))


# ---------------------------------------------------------------------------

def build_all() -> dict[str, str]:
    return {
        "hero-pixel-banner.svg": build_hero(),
        "pixel-footer.svg": build_footer(),
        "pixel-icon-quests.svg": build_icon("Work", art.ICON_QUESTS, art.ICON_QUESTS_PALETTE),
        "pixel-icon-skills.svg": build_icon("Stack", art.ICON_SKILLS, art.ICON_SKILLS_PALETTE),
        "pixel-icon-stats.svg": build_icon("Activity", art.ICON_STATS, art.ICON_STATS_PALETTE),
        "btn-google-play.svg": build_button("GOOGLE PLAY", "Google Play", art.GLYPH_PLAY, art.GLYPH_PLAY_PALETTE,
                                           P["emerald_dark"], P["emerald_hi"], "#112822", width=94, top=3),
        "btn-app-store.svg": build_button("APP STORE", "App Store", art.GLYPH_APPLE, art.GLYPH_APPLE_PALETTE,
                                          P["blue_dark"], P["cyan"], "#111d36", width=94, top=3),
        "btn-srs-pdf.svg": build_button("SRS DOC (PDF)", "SRS document (PDF)", art.GLYPH_DOC, art.GLYPH_DOC_PALETTE,
                                        "#5e1b3c", P["rose_hi"], "#261325", width=94, top=3),
        "btn-email.svg": build_button("EMAIL: THEERAPHAT.SM@GMAIL.COM", "Email Theeraphat Srimontha",
                                      art.GLYPH_MAIL, art.GLYPH_MAIL_PALETTE, "#784f12", P["gold_hi"], P["bg_inner"]),
        "work-pinto.svg": build_pinto_scene(),
        "work-ncd.svg": build_ncd_scene(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build static pixel-art SVG assets.")
    parser.add_argument("--out-dir", default=str(SCRIPT_DIR.parent.parent / "assets"))
    args = parser.parse_args()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, svg in build_all().items():
        (out / name).write_text(svg, encoding="utf-8", newline="\n")
        print(f"wrote {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
