"""Generate the SVG artwork for this profile README.

Run `python3 scripts/build_assets.py` from anywhere. It needs fontTools.

All lettering is converted to outlines with fontTools, so the SVGs look the
same on every machine: GitHub serves README images through <img>, which
can't load web fonts. The fonts live in scripts/fonts under the SIL Open
Font License.

The banner shows Cape Spear, east of St. John's, with its 1836 and 1955
lighthouses. The beam flashes three times every 15 seconds, like the real
light (Fl(3) 15s on the chart). The drawing itself is in cape_spear.json.
"""

import json
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
FONTS = HERE / "fonts"
CAPE = json.loads((HERE / "cape_spear.json").read_text())
LAMP = (518, 49.6)

THEMES = {
    "light": {
        "sky_top": "#c9d3d8",
        "sky_low": "#e4eaeb",
        "sea": "#d3dcde",
        "fog": "#f3f6f6",
        "land": "#eef2f2",
        "card": "#f6f8f8",
        "ink": "#15222d",
        "slate": "#4b5b66",
        "rule": "#b9c5c9",
        "red": "#b3312a",
        "ochre": "#e2ac1a",
        "beam": "#fbe9a6",
        "glass": "#f7e3a3",
        "blue": "#2b5c8c",
        "moss": "#4a7649",
        "track": "#e1e7e8",
    },
    "dark": {
        "sky_top": "#0d1720",
        "sky_low": "#1a2833",
        "sea": "#111d26",
        "fog": "#2a3a46",
        "land": "#1d2b36",
        "card": "#111b24",
        "ink": "#e4eaeb",
        "slate": "#9aa9b2",
        "rule": "#33434f",
        "red": "#e0675d",
        "ochre": "#f0bd3a",
        "beam": "#f5d77a",
        "glass": "#f7e3a3",
        "blue": "#6c9bcb",
        "moss": "#7fae7b",
        "track": "#22313c",
    },
}


def num(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


# ---------------------------------------------------------------- lettering


class Face:
    """Lays out a line of text as an SVG path, with the font's own kerning."""

    def __init__(self, filename):
        self.font = TTFont(FONTS / filename)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.hmtx = self.font["hmtx"]
        self.upem = self.font["head"].unitsPerEm
        self.cap = self.font["OS/2"].sCapHeight
        self.pairs, self.class_pairs = {}, []
        self._read_kerning()

    def _read_kerning(self):
        if "GPOS" not in self.font:
            return
        gpos = self.font["GPOS"].table
        lookups = set()
        for rec in gpos.FeatureList.FeatureRecord:
            if rec.FeatureTag == "kern":
                lookups.update(rec.Feature.LookupListIndex)
        for i in sorted(lookups):
            lookup = gpos.LookupList.Lookup[i]
            if lookup.LookupType not in (2, 9):
                continue
            for sub in lookup.SubTable:
                if lookup.LookupType == 9:
                    if sub.ExtensionLookupType != 2:
                        continue
                    sub = sub.ExtSubTable
                if sub.Format == 1:
                    for first, pset in zip(sub.Coverage.glyphs, sub.PairSet):
                        for rec in pset.PairValueRecord:
                            v = getattr(rec.Value1, "XAdvance", 0) if rec.Value1 else 0
                            self.pairs.setdefault((first, rec.SecondGlyph), v)
                elif sub.Format == 2:
                    self.class_pairs.append(sub)

    def kern(self, a, b):
        if (a, b) in self.pairs:
            return self.pairs[(a, b)]
        for sub in self.class_pairs:
            if a not in sub.Coverage.glyphs:
                continue
            c1 = sub.ClassDef1.classDefs.get(a, 0)
            c2 = sub.ClassDef2.classDefs.get(b, 0)
            rec = sub.Class1Record[c1].Class2Record[c2]
            v = getattr(rec.Value1, "XAdvance", 0) if rec.Value1 else 0
            if v:
                return v
        return 0

    def width(self, text, size, tracking=0.0):
        return self._layout(text, size, tracking)[1]

    def _layout(self, text, size, tracking):
        s = size / self.upem
        names = [self.cmap[ord(c)] for c in text]
        xs, x = [], 0.0
        for i, g in enumerate(names):
            xs.append(x)
            x += self.hmtx[g][0] * s
            if i + 1 < len(names):
                x += self.kern(g, names[i + 1]) * s + tracking * size
        return list(zip(names, xs)), x

    def path(self, text, size, x, y, tracking=0.0, anchor="start"):
        """Return (d, width). y is the baseline."""
        placed, w = self._layout(text, size, tracking)
        if anchor == "end":
            x -= w
        elif anchor == "middle":
            x -= w / 2
        s = size / self.upem
        pen = SVGPathPen(self.glyphs, ntos=num)
        for g, gx in placed:
            self.glyphs[g].draw(TransformPen(pen, (s, 0, 0, -s, x + gx, y)))
        return pen.getCommands(), w
DISPLAY = Face("BigShoulders-Bold.ttf")
SANS = Face("SourceSans3-Regular.ttf")
SANS_SEMI = Face("SourceSans3-SemiBold.ttf")


def text(face, s, size, x, y, fill, tracking=0.0, anchor="start", cls=""):
    d, _ = face.path(s, size, x, y, tracking, anchor)
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} fill="{fill}" d="{d}"/>'


def wrap(face, s, size, max_w):
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and face.width(trial, size) > max_w:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return lines


def paragraph(face, s, size, x, y, fill, max_w, leading):
    lines = wrap(face, s, size, max_w)
    parts = [text(face, ln, size, x, y + i * leading, fill) for i, ln in enumerate(lines)]
    return "\n  ".join(parts), y + (len(lines) - 1) * leading


def svg(w, h, body, label, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}">\n'
        f"  {style}\n  {body}\n</svg>\n"
    )


# ---------------------------------------------------------------- banner

NAME = "Harshit Uppala"
ROLE = "Cloud AI systems and agents"
PLACE = "St. John’s, Newfoundland"


def beam_style(lx, ly):
    # Fl(3) 15s: three short flashes, then dark until the cycle repeats.
    return f"""<style>
    .beam {{ transform-box: view-box; transform-origin: {num(lx)}px {num(ly)}px;
             animation: sweep 15s ease-in-out infinite, flash 15s linear infinite; opacity: 0.35; }}
    .glow {{ animation: flash 15s linear infinite; opacity: 0.35; }}
    .drift {{ animation: drift 40s ease-in-out infinite alternate; }}
    @keyframes flash {{
      0%, 6%, 20%, 26%, 40%, 46%, 100% {{ opacity: 0.35; }}
      2%, 22%, 42% {{ opacity: 1; }}
    }}
    @keyframes sweep {{ 0%, 100% {{ transform: rotate(-4deg); }} 50% {{ transform: rotate(3deg); }} }}
    @keyframes drift {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-60px); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .beam, .glow, .drift {{ animation: none; }}
      .beam, .glow {{ opacity: 0.8; }}
    }}
  </style>"""


def headland(t, x, y, scale, uid):
    """The Cape Spear drawing placed with its bottom-left at (x, y + 214*scale)."""
    old = CAPE["old_lighthouse"].replace('class="lighthouse-old" ', "")
    new = CAPE["new_lighthouse"].replace('class="lighthouse-new"', "")
    old = old.replace('class="window"', f'fill="{t["slate"]}" stroke="none"')
    old = old.replace('class="glass"', f'fill="{t["glass"]}"')
    old = old.replace('class="dome-stripe"', f'stroke="{t["red"]}" stroke-width="1.1"')
    old = old.replace('class="dome"', "")
    new = new.replace('class="glass"', f'fill="{t["glass"]}"').replace('class="mullion"', "")
    new = new.replace('class="lamp"', f'class="glow" fill="{t["ochre"]}" stroke="none"')
    houses = f'<g fill="{t["land"]}" stroke="{t["ink"]}" stroke-width="0.7" stroke-linejoin="round">{old}{new}</g>'
    return (
        f'<g transform="translate({num(x)} {num(y)}) scale({scale})">'
        f'<path fill="{t["land"]}" d="{CAPE["land"]}"/>'
        f'<path fill="none" stroke="{t["slate"]}" stroke-width="0.6" d="{CAPE["hachure"]}"/>'
        f'<path fill="none" stroke="{t["ink"]}" stroke-width="1.1" d="{CAPE["skyline"]}"/>'
        f'<path fill="none" stroke="{t["ink"]}" stroke-width="1.1" d="{CAPE["rocks"]}"/>'
        f"{houses}</g>"
    )


def fog_bank(t, cx, cy, rx, ry, uid, opacity):
    return (
        f'<ellipse cx="{num(cx)}" cy="{num(cy)}" rx="{rx}" ry="{ry}" fill="{t["fog"]}" '
        f'opacity="{opacity}" filter="url(#blur{uid})"/>'
    )


def banner(t, mobile=False):
    uid = ("m" if mobile else "d") + t["ink"][1:]
    if not mobile:
        W, H, horizon = 830, 290, 252
        scale = 0.86
        cx = W - 600 * scale + 6
        name_size, name_y = 92, 118
        role_size, role_y = 22, 158
        place_y = 196
        x0 = 36
    else:
        W, H, horizon = 360, 330, 296
        scale = 0.56
        cx = W - 600 * scale + 4
        name_size, name_y = 58, 78
        role_size, role_y = 19, 112
        place_y = 142
        x0 = 22
    cy = horizon - 214 * scale
    lx, ly = cx + LAMP[0] * scale, cy + LAMP[1] * scale
    beam_len = W * 1.2
    spread = 0.09 if not mobile else 0.12
    beam = (
        f'<polygon class="beam" fill="url(#beam{uid})" points="{num(lx)},{num(ly)} '
        f'{num(lx - beam_len)},{num(ly - beam_len * spread)} {num(lx - beam_len)},{num(ly + beam_len * spread * 0.6)}"/>'
    )
    parts = [
        f"""<defs>
    <linearGradient id="sky{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{t['sky_top']}"/><stop offset="1" stop-color="{t['sky_low']}"/>
    </linearGradient>
    <linearGradient id="beam{uid}" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0" stop-color="{t['beam']}" stop-opacity="0.95"/>
      <stop offset="0.55" stop-color="{t['beam']}" stop-opacity="0.35"/>
      <stop offset="1" stop-color="{t['beam']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="halo{uid}"><stop offset="0" stop-color="{t['beam']}" stop-opacity="0.9"/><stop offset="1" stop-color="{t['beam']}" stop-opacity="0"/></radialGradient>
    <filter id="blur{uid}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
    <clipPath id="clip{uid}"><rect width="{W}" height="{H}" rx="10"/></clipPath>
  </defs>""",
        f'<g clip-path="url(#clip{uid})">',
        f'<rect width="{W}" height="{H}" fill="url(#sky{uid})"/>',
        '<g class="drift">',
        fog_bank(t, W * 0.25, horizon - 70, 180, 26, uid, 0.55),
        fog_bank(t, W * 0.7, horizon - 130, 220, 22, uid, 0.4),
        fog_bank(t, W * 1.05, horizon - 40, 200, 30, uid, 0.5),
        "</g>",
        beam,
        f'<circle class="glow" cx="{num(lx)}" cy="{num(ly)}" r="{16 if not mobile else 11}" fill="url(#halo{uid})"/>',
        f'<rect y="{horizon}" width="{W}" height="{H - horizon}" fill="{t["sea"]}"/>',
        headland(t, cx, cy, scale, uid),
        f'<path d="M0 {horizon}H{W}" stroke="{t["ink"]}" stroke-width="1"/>',
    ]
    # A few sea lines under the headland, like an engraved chart.
    for i, (a, b) in enumerate([(0.52, 0.98), (0.62, 0.9), (0.45, 0.7), (0.78, 1.0)]):
        y = horizon + 9 + i * 7
        if y < H - 3:
            parts.append(f'<path d="M{num(W * a)} {y}H{num(W * b)}" stroke="{t["slate"]}" stroke-width="0.7" opacity="0.6"/>')
    parts.append(text(DISPLAY, NAME, name_size, x0, name_y, t["ink"]))
    parts.append(text(SANS_SEMI, ROLE, role_size, x0 + 2, role_y, t["ink"]))
    parts.append(f'<rect x="{x0 + 2}" y="{place_y - 6}" width="22" height="2.5" fill="{t["red"]}"/>')
    parts.append(text(SANS, PLACE, 15 if not mobile else 14, x0 + 32, place_y, t["slate"]))
    note_size = 11 if not mobile else 9.5
    parts.append(text(SANS, "Fl(3) 15s 71m", note_size, lx - 12, ly - 14, t["slate"], anchor="end"))
    cap = "Cape Spear, the most easterly point in Canada"
    if mobile:
        cap = "Cape Spear"
    parts.append(text(SANS, cap, 11 if not mobile else 10, W - 14, H - 10, t["slate"], anchor="end"))
    parts.append("</g>")
    label = (
        "Harshit Uppala, cloud AI systems and agents, St. John's, Newfoundland. "
        "A drawing of the Cape Spear headland and lighthouses, with the light's beam flashing across fog."
    )
    return svg(W, H, "\n  ".join(parts), label, beam_style(lx, ly))


# ---------------------------------------------------------------- cards

CARDS = [
    {
        "slug": "chaoslab",
        "kind": "AI evaluation",
        "title": "ATLAS and CHAOSLAB",
        "text": "Checks whether an AI's answer is backed by the right evidence. On 2,091 ContractNLI claims, Claude Haiku 4.5 got 77.5% of labels right but only 49.4% with the exact evidence.",
        "stack": "Python, FastAPI, PostgreSQL, React, Amazon Bedrock",
        "label": "ATLAS and CHAOSLAB: AI evaluation. Bar chart: 77.5 percent correct labels, 49.4 percent with the exact evidence.",
    },
    {
        "slug": "mcp-proxy",
        "kind": "Agent security",
        "title": "mcp-proxy",
        "text": "A checkpoint between AI agents and company systems. Every call carries a signed single-use token and is checked against policy, personal data is redacted, and risky actions wait for a person to approve them.",
        "stack": "Python, FastAPI, PostgreSQL",
        "label": "mcp-proxy: agent security. Diagram: an agent's call passes through policy, redaction and approval before it reaches company tools, and every decision is logged.",
    },
    {
        "slug": "zerosheet",
        "kind": "Cloud payments",
        "title": "ZeroSheet",
        "text": "A payments ledger that never loses or double-counts a cent when requests retry at the same time. Row locks in a fixed order, idempotency keys and a transactional outbox, deployed to AWS with Terraform.",
        "stack": "Python, PostgreSQL, Redis Streams, Terraform, AWS",
        "label": "ZeroSheet: cloud payments ledger. Diagram: 50 retries of the same payment become exactly one charge.",
    },
    {
        "slug": "aperture",
        "kind": "Open source",
        "title": "Tailscale Aperture, pull request #15",
        "text": "A guide for routing LangGraph agents through Tailscale Aperture, so the machines running agents never hold provider API keys.",
        "stack": "Contribution to tailscale/aperture-recipes",
        "label": "Tailscale Aperture pull request 15. Diagram: an agent reaches the model through Aperture, which holds the API key.",
    },
]


def node(t, x, y, w, h, label, strong=False, size=13):
    fill = t["ink"] if strong else t["card"]
    stroke = t["ink"]
    color = t["card"] if strong else t["ink"]
    return (
        f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        + text(SANS_SEMI, label, size, x + w / 2, y + h / 2 + size * 0.36, color, anchor="middle")
    )


def arrow(t, x1, y, x2, color=None):
    c = color or t["slate"]
    return (
        f'<path d="M{num(x1)} {num(y)}H{num(x2 - 6)}" stroke="{c}" stroke-width="1.2"/>'
        f'<path d="M{num(x2 - 7)} {num(y - 4)}L{num(x2)} {num(y)}L{num(x2 - 7)} {num(y + 4)}" fill="none" stroke="{c}" stroke-width="1.2"/>'
    )


def diagram(t, slug, x, y, w, h):
    p = []
    if slug == "chaoslab":
        rows = [("Correct label", 77.5, t["blue"]), ("With the exact evidence", 49.4, t["red"])]
        bw = w - 52
        for i, (lab, v, c) in enumerate(rows):
            yy = y + 18 + i * 52
            p.append(text(SANS, lab, 13, x, yy, t["slate"]))
            p.append(f'<rect x="{num(x)}" y="{num(yy + 8)}" width="{num(bw)}" height="12" rx="3" fill="{t["track"]}"/>')
            p.append(f'<rect x="{num(x)}" y="{num(yy + 8)}" width="{num(bw * v / 100)}" height="12" rx="3" fill="{c}"/>')
            p.append(text(SANS_SEMI, f"{v}%", 14, x + bw * v / 100 + 6, yy + 19, t["ink"]))
    elif slug == "mcp-proxy":
        mid = y + h / 2 - 12
        p.append(node(t, x, mid - 16, 54, 32, "Agent", size=12))
        p.append(arrow(t, x + 54, mid, x + 78))
        gx, gw = x + 78, w - 78 - 80
        p.append(f'<rect x="{num(gx)}" y="{num(mid - 34)}" width="{num(gw)}" height="68" rx="6" fill="none" stroke="{t["ink"]}" stroke-width="1.2"/>')
        p.append(text(SANS_SEMI, "mcp-proxy", 12, gx + gw / 2, mid - 40, t["slate"], anchor="middle"))
        steps = ["Policy", "Redact", "Approve"]
        sw = (gw - 16 - 2 * 6) / 3
        for i, s_ in enumerate(steps):
            sx = gx + 8 + i * (sw + 6)
            p.append(node(t, sx, mid - 14, sw, 28, s_, size=11))
        p.append(arrow(t, gx + gw, mid, gx + gw + 24))
        p.append(node(t, gx + gw + 24, mid - 16, 56, 32, "Tools", size=12))
        ly = mid + 54
        p.append(f'<path d="M{num(gx + gw / 2)} {num(mid + 34)}V{num(ly - 12)}" stroke="{t["slate"]}" stroke-width="1" stroke-dasharray="3 3"/>')
        p.append(text(SANS, "Every decision goes into a hash-chained audit log", 12, gx + gw / 2, ly + 2, t["slate"], anchor="middle"))
    elif slug == "zerosheet":
        cols, size, gap = 10, 11, 4
        for i in range(50):
            r, c = divmod(i, cols)
            p.append(f'<rect x="{num(x + c * (size + gap))}" y="{num(y + 10 + r * (size + gap))}" width="{size}" height="{size}" rx="2" fill="none" stroke="{t["slate"]}" stroke-width="1"/>')
        gw = cols * (size + gap) - gap
        p.append(text(SANS, "50 retries of one payment", 12, x, y + 10 + 5 * (size + gap) + 14, t["slate"]))
        ax = x + gw + 16
        p.append(arrow(t, ax, y + 10 + 2.5 * (size + gap) - gap / 2, ax + 40))
        bx = ax + 52
        p.append(f'<rect x="{num(bx)}" y="{num(y + 10 + 2 * (size + gap) - 6)}" width="26" height="26" rx="4" fill="{t["moss"]}"/>')
        p.append(text(SANS_SEMI, "1 charge", 13, bx + 34, y + 10 + 2 * (size + gap) + 11, t["ink"]))
    elif slug == "aperture":
        mid = y + h / 2 - 14
        gap = 26
        nw = (w - 2 * gap) / 3
        labels = ["Agent", "Aperture", "Model provider"]
        notes = ["No API key here", "Holds the API key", ""]
        for i, lab in enumerate(labels):
            nx = x + i * (nw + gap)
            p.append(node(t, nx, mid - 18, nw, 36, lab, strong=(i == 1), size=12))
            if notes[i]:
                p.append(text(SANS, notes[i], 12, nx + nw / 2, mid + 36, t["slate"], anchor="middle"))
            if i < 2:
                p.append(arrow(t, nx + nw, mid, nx + nw + gap))
    return "\n  ".join(p)


def card(t, c, mobile=False):
    if not mobile:
        W = 830
        tx, tw = 28, 400
        dx, dw = 470, 330
    else:
        W = 360
        tx, tw = 20, 320
        dx, dw = 20, 320
    parts = []
    y = 34
    parts.append(text(SANS_SEMI, c["kind"], 13, tx, y, t["red"]))
    y += 34
    title_size = 30 if not mobile else 27
    while DISPLAY.width(c["title"], title_size) > tw:
        title_size -= 1
    parts.append(text(DISPLAY, c["title"], title_size, tx, y, t["ink"]))
    y += 28
    body, y = paragraph(SANS, c["text"], 15.5, tx, y, t["ink"], tw, 22)
    parts.append(body)
    y += 26
    stack, y = paragraph(SANS, c["stack"], 13, tx, y, t["slate"], tw, 18)
    parts.append(stack)
    text_bottom = y + 22
    if not mobile:
        H = max(int(text_bottom), 200)
        parts.append(diagram(t, c["slug"], dx, 40, dw, H - 60))
    else:
        dy = text_bottom + 6
        dh = 120
        parts.append(diagram(t, c["slug"], dx, dy, dw, dh))
        H = int(dy + dh + 10)
    frame = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="9" fill="{t["card"]}" stroke="{t["rule"]}"/>'
    return svg(W, H, frame + "\n  " + "\n  ".join(parts), c["label"])


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for theme, t in THEMES.items():
        for mobile in (False, True):
            suffix = f"{theme}{'-mobile' if mobile else ''}"
            (OUT / f"banner-{suffix}.svg").write_text(banner(t, mobile))
            for c in CARDS:
                (OUT / f"card-{c['slug']}-{suffix}.svg").write_text(card(t, c, mobile))
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:36} {f.stat().st_size / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
