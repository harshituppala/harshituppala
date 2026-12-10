"""Generate the SVG artwork for this profile README.

Everything is drawn from code so the colours stay in step with the
portfolio site. Run `python3 scripts/build_assets.py` from the repo root.
"""

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "light": {
        "bg": "#e4eaeb",
        "ink": "#15222d",
        "sub": "#4b5b66",
        "card": "#f3f6f6",
        "glass": "#15222d",
        "glass_op": "0.28",
        "lit": "#fff1b8",
        "water": "#c3ced1",
    },
    "dark": {
        "bg": "#0f1a23",
        "ink": "#e4eaeb",
        "sub": "#a9b7bd",
        "card": "#172631",
        "glass": "#0f1a23",
        "glass_op": "0.55",
        "lit": "#ffd76b",
        "water": "#22343f",
    },
}

HOUSES = {
    "red": "#b3312a",
    "ochre": "#e2ac1a",
    "blue": "#2b5c8c",
    "moss": "#4a7649",
    "teal": "#2f7d7a",
    "plum": "#6e3f63",
}

DISPLAY = "'Big Shoulders Display','Arial Narrow','Helvetica Neue',Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


def street(x0, base, specs, t, animate=True):
    """A row of houses. specs: (colour, width, height, roof) per house."""
    parts, delay, x = [], 0.4, x0
    for colour, w, h, roof in specs:
        top = base - h
        parts.append(
            f'<path d="M{x} {top + roof} L{x + w / 2} {top} L{x + w} {top + roof} '
            f'V{base} H{x} Z" fill="{HOUSES[colour]}"/>'
        )
        # two columns of windows, two rows, under the roof line
        win_w, win_h = w * 0.16, h * 0.13
        cols = [x + w * 0.27 - win_w / 2, x + w * 0.73 - win_w / 2]
        rows = [top + roof + h * 0.1, top + roof + h * 0.1 + win_h * 1.6]
        for ry in rows:
            for cx in cols:
                cls = ' class="w"' if animate else ""
                style = f' style="animation-delay:{delay:.2f}s"' if animate else ""
                parts.append(
                    f'<rect{cls}{style} x="{cx:.1f}" y="{ry:.1f}" width="{win_w:.1f}" '
                    f'height="{win_h:.1f}" fill="{t["glass"]}" fill-opacity="{t["glass_op"]}"/>'
                )
                delay += 0.22
        x += w + 8
    return "\n  ".join(parts), x - 8


def window_css(t):
    return f"""<style>
    .w {{ animation: light 0.6s ease-out forwards; }}
    @keyframes light {{ to {{ fill: {t["lit"]}; fill-opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .w {{ animation: none; fill: {t["lit"]}; fill-opacity: 1; }}
    }}
  </style>"""


def hero(theme, mobile=False):
    t = THEMES[theme]
    specs = [
        ("red", 86, 150, 30),
        ("ochre", 78, 186, 28),
        ("teal", 70, 132, 24),
        ("blue", 84, 168, 30),
        ("plum", 72, 144, 26),
        ("moss", 86, 176, 30),
    ]
    if mobile:
        w, h = 400, 330
        houses, end = street(24, 296, [(c, ww * 0.62, hh * 0.62, r * 0.7) for c, ww, hh, r in specs], t)
        text = f"""<text x="24" y="70" font-family="{DISPLAY}" font-weight="800" font-size="50" textLength="300" lengthAdjust="spacingAndGlyphs" fill="{t["ink"]}">HARSHIT UPPALA</text>
  <text x="25" y="104" font-family="{SERIF}" font-size="17" fill="{t["sub"]}">Software developer in St. John's, Newfoundland</text>"""
        ground = f'<rect x="24" y="296" width="{end - 24:.0f}" height="5" fill="{t["ink"]}"/>'
        water = "".join(
            f'<rect x="{24 + i * 46}" y="{312 + (i % 2) * 6}" width="{22 + (i % 3) * 8}" height="2" fill="{t["water"]}"/>'
            for i in range(7)
        )
    else:
        w, h = 1200, 300
        houses, end = street(640, 236, specs, t)
        text = f"""<text x="48" y="128" font-family="{DISPLAY}" font-weight="800" font-size="88" textLength="520" lengthAdjust="spacingAndGlyphs" fill="{t["ink"]}">HARSHIT UPPALA</text>
  <text x="50" y="176" font-family="{SERIF}" font-size="24" fill="{t["sub"]}">Software developer in St. John's, Newfoundland</text>"""
        ground = f'<rect x="640" y="236" width="{end - 640:.0f}" height="6" fill="{t["ink"]}"/>'
        water = "".join(
            f'<rect x="{648 + i * 64}" y="{256 + (i % 2) * 9}" width="{28 + (i % 3) * 12}" height="2" fill="{t["water"]}"/>'
            for i in range(8)
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">
  <title id="t">Harshit Uppala, software developer in St. John's, Newfoundland</title>
  {window_css(t)}
  <rect width="{w}" height="{h}" fill="{t["bg"]}"/>
  {text}
  {houses}
  {ground}
  {water}
</svg>
"""


def wrap(text, width):
    lines, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    lines.append(line)
    return lines


def card(theme, colour, title, kind, summary, stack, mobile=False):
    t = THEMES[theme]
    if mobile:
        # Portrait version: GitHub still shows two cards per row on phones,
        # so everything is drawn larger to survive being scaled down.
        w, h, pad = 420, 520, 34
        sizes = {"kind": 30, "title": 58, "body": 33, "stack": 26, "wrap": 22, "lead": 44}
        title_lines = wrap(title, 12)
    else:
        w, h, pad = 420, 196, 24
        sizes = {"kind": 13, "title": 30, "body": 15, "stack": 12, "wrap": 60, "lead": 21}
        title_lines = [title]
    s = sizes
    y = pad + s["kind"] + 14
    head = (
        f'<path d="M{pad} {y - s["kind"] * 0.85:.0f} l{s["kind"] * 0.5:.0f} {-s["kind"] * 0.35:.0f} '
        f'l{s["kind"] * 0.5:.0f} {s["kind"] * 0.35:.0f} v{s["kind"] * 0.8:.0f} h{-s["kind"]} z" fill="{HOUSES[colour]}"/>'
        f'<text x="{pad + s["kind"] * 1.5:.0f}" y="{y}" font-family="{SANS}" font-size="{s["kind"]}" '
        f'font-weight="600" fill="{t["sub"]}">{kind}</text>'
    )
    y += s["title"] + 8
    titles = ""
    for line in title_lines:
        titles += (f'<text x="{pad}" y="{y}" font-family="{DISPLAY}" font-size="{s["title"]}" '
                   f'font-weight="800" fill="{t["ink"]}">{line}</text>')
        y += s["title"]
    y += s["body"] * 0.6 - s["title"] + s["lead"]
    body = ""
    for line in wrap(summary, s["wrap"]):
        body += (f'<text x="{pad}" y="{y:.0f}" font-family="{SERIF}" font-size="{s["body"]}" '
                 f'fill="{t["sub"]}">{line}</text>')
        y += s["lead"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">
  <title id="t">{title}: {kind}</title>
  <rect width="{w}" height="{h}" fill="{t["card"]}"/>
  <rect width="{w}" height="{8 if mobile else 6}" fill="{HOUSES[colour]}"/>
  {head}
  {titles}
  {body}
  <text x="{pad}" y="{h - pad + 6}" font-family="{SANS}" font-size="{s["stack"]}" fill="{t["sub"]}">{stack if not mobile else stack.split(", ")[0] + ", " + stack.split(", ")[1]}</text>
</svg>
"""


def footer(theme, mobile=False):
    t = THEMES[theme]
    if mobile:
        w, h, size, tx = 400, 130, 20, 24
        shift, scale = 150, 0.62
    else:
        w, h, size, tx = 1200, 120, 22, 48
        shift, scale = 0, 1
    g = f'<g transform="translate({-780 * scale + (w - 400 * scale) - 20 if mobile else 0} {h - 120 * scale if mobile else 0}) scale({scale})">'
    hill = f'<path d="M780 104 C 860 70, 930 52, 1000 50 C 1060 50, 1110 72, 1152 104 Z" fill="{t["water"]}"/>'
    tower = (
        f'<rect x="960" y="22" width="34" height="30" fill="{t["sub"]}"/>'
        f'<rect x="994" y="30" width="22" height="22" fill="{t["sub"]}"/>'
        + "".join(f'<rect x="{960 + i * 8}" y="17" width="5" height="6" fill="{t["sub"]}"/>' for i in range(5))
        + f'<rect x="976" y="4" width="2" height="14" fill="{t["sub"]}"/>'
        + f'<path d="M978 5 l10 3 l-10 3 z" fill="{HOUSES["red"]}"/>'
    )
    caption_y = 40 if mobile else 58
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">
  <title id="t">Signal Hill and Cabot Tower, St. John's</title>
  <rect width="{w}" height="{h}" fill="{t["bg"]}"/>
  {g}{hill}{tower}</g>
  <rect x="{tx}" y="{h - 16 if mobile else 104}" width="{w - 2 * tx}" height="2" fill="{t["water"]}"/>
  <text x="{tx}" y="{caption_y}" font-family="{SERIF}" font-size="{size}" fill="{t["sub"]}">From St. John's</text>
  <text x="{tx}" y="{caption_y + size * 1.3:.0f}" font-family="{SERIF}" font-size="{size * 0.8:.0f}" fill="{t["sub"]}">47.56° N, 52.71° W</text>
</svg>
"""


PROJECTS = [
    ("chaoslab", "red", "ATLAS and CHAOSLAB", "AI evaluation",
     "Scores a model's answer and its cited evidence separately, plus the review app it was built to test.",
     "Python, FastAPI, PostgreSQL, React"),
    ("zerosheet", "ochre", "ZeroSheet", "Payments ledger",
     "A double-entry ledger with fraud rules and chargebacks that has to balance to $0.00 under load.",
     "Python, PostgreSQL, Redis Streams, Terraform"),
    ("mcp-proxy", "blue", "mcp-proxy", "AI agent security",
     "A gateway that decides what an AI agent's tool call is allowed to do before it reaches real systems.",
     "Python, FastAPI, PostgreSQL, React"),
    ("aperture", "moss", "Tailscale Aperture", "Open source",
     "A guide for routing LangGraph agents through Aperture so agent machines don't need API keys.",
     "Python, LangGraph, Tailscale"),
]


def main():
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        (OUT / f"hero-{theme}.svg").write_text(hero(theme))
        (OUT / f"hero-{theme}-mobile.svg").write_text(hero(theme, mobile=True))
        (OUT / f"footer-{theme}.svg").write_text(footer(theme))
        (OUT / f"footer-{theme}-mobile.svg").write_text(footer(theme, mobile=True))
        for slug, colour, title, kind, summary, stack in PROJECTS:
            (OUT / f"card-{slug}-{theme}.svg").write_text(card(theme, colour, title, kind, summary, stack))
            (OUT / f"card-{slug}-{theme}-mobile.svg").write_text(
                card(theme, colour, title, kind, summary, stack, mobile=True)
            )


if __name__ == "__main__":
    main()
