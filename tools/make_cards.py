"""Generates the README's card assets (light and dark): terminal line, project
cards, THE VILAGE signature card and footer.

All files are self-contained SVG with SMIL animation. Official THE VILAGE
artwork (key art, campfire sprite sheet) is embedded as data URIs, so nothing is
fetched from outside the repository.

Usage:  python3 tools/make_cards.py <the-vilage-assets-dir> assets/brand
"""

import base64
import io
import sys

from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from make_assets import THEMES, SANS, MONO, MONO_W, esc, defs, background  # noqa: E402

GOLD = {"dark": "#E8B04B", "light": "#B7791F"}


def data_uri(img, fmt="PNG", **kw):
    buf = io.BytesIO()
    img.save(buf, fmt, **kw)
    mime = "image/png" if fmt == "PNG" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


# ---------------------------------------------------------------------------
# Terminal line: four commands typed one after another, looping.
# ---------------------------------------------------------------------------
def terminal(name):
    t = THEMES[name]
    W, H = 1280, 96
    lines = [
        ("whoami", "backend developer · london, uk"),
        ("cat stack.txt", "node.js · typescript · python · postgresql · prisma"),
        ("ls ./focus", "apis/  data/  business-logic/  tests/  ci-cd/"),
        ("open ./signature-product", "THE VILAGE — habits become quests"),
    ]
    slot = 4.0
    total = slot * len(lines)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="tt">',
        '<title id="tt">Terminal: whoami → backend developer, London. Stack: Node.js, TypeScript, Python, PostgreSQL.</title>',
        defs(t, W, H),
        background(t, W, H),
    ]
    # window dots
    for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        out.append(f'<circle cx="{28 + i*18}" cy="{H/2}" r="5.5" fill="{c}" opacity="0.85"/>')
    x0 = 100
    for i, (cmd, res) in enumerate(lines):
        b = i * slot
        k0, k1 = b / total, (b + slot) / total
        # visibility window for this line
        vis = f'values="0;0;1;1;0;0" keyTimes="0;{max(k0-0.0001,0):.4f};{k0:.4f};{k1-0.003:.4f};{k1:.4f};1"'
        if i == 0:
            vis = f'values="1;1;0;0" keyTimes="0;{k1-0.003:.4f};{k1:.4f};1"'
        prompt = f'<tspan fill="{t["ok"]}">vitor@london</tspan><tspan fill="{t["faint"]}">:</tspan><tspan fill="{t["accent2"]}">~</tspan><tspan fill="{t["faint"]}">$ </tspan>'
        pw = len("vitor@london:~$ ") * 15 * MONO_W
        cw = len(cmd) * 15 * MONO_W
        type_end = (b + 1.2) / total
        res_at = (b + 1.5) / total
        cid = f"c{i}"
        out.append(f"""
<g opacity="0"><animate attributeName="opacity" {vis} dur="{total}s" repeatCount="indefinite"/>
  <clipPath id="{cid}"><rect x="{x0+pw:.0f}" y="20" height="40" width="0">
    <animate attributeName="width" values="0;0;{cw+4:.0f};{cw+4:.0f}" keyTimes="0;{k0:.4f};{type_end:.4f};1" dur="{total}s" repeatCount="indefinite"/>
  </rect></clipPath>
  <text x="{x0}" y="{H/2+5}" font-family="{MONO}" font-size="15">{prompt}</text>
  <text x="{x0+pw:.0f}" y="{H/2+5}" font-family="{MONO}" font-size="15" fill="{t['ink']}" clip-path="url(#{cid})">{esc(cmd)}</text>
  <text x="{x0+pw+cw+28:.0f}" y="{H/2+5}" font-family="{MONO}" font-size="15" fill="{t['accent']}" opacity="0">→  {esc(res)}
    <animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{res_at:.4f};{min(res_at+0.01,0.999):.4f};1" dur="{total}s" repeatCount="indefinite"/>
  </text>
</g>""")
    out.append(f'<rect x="{W-40}" y="{H/2-9}" width="9" height="18" fill="{t["accent"]}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Project cards
# ---------------------------------------------------------------------------
PROJECTS = [
    ("link-analytics", "API · ANALYTICS", "Link Analytics",
     ["URL shortener and click-analytics API with", "ownership-scoped queries and rate limiting."],
     ["TypeScript", "Express 5", "PostgreSQL", "Prisma"], "OpenAPI · Vitest + Supertest"),
    ("payment-wallet", "FINTECH · API", "Payment & Wallet API",
     ["Wallets, deposits and transfers, both sides", "written in one database transaction."],
     ["Node.js", "Express", "PostgreSQL", "Prisma"], "JWT · Zod · Swagger"),
    ("taskflow", "API · INTEGRATIONS", "TaskFlow API",
     ["Task API with email notifications that never", "roll back a saved task when mail fails."],
     ["TypeScript", "Express", "Prisma", "Mailgun"], "SQLite · OpenAPI · Vitest"),
    ("transaction-stats", "JAVA · REAL-TIME", "Transaction Statistics API",
     ["Live statistics over a sliding time window,", "with validation rules and controller tests."],
     ["Java 21", "Spring Boot 3", "JUnit"], "Gradle · Actuator · OpenAPI"),
    ("shiftmark", "PRODUCT · SHIPPED", "ShiftMark",
     ["Offline-first app for shift workers: clock-in,", "earnings, numbered PDF invoices, backups."],
     ["React", "TypeScript", "IndexedDB"], "Vitest · deployed by GitHub Actions"),
]


def card(name, slug, kicker, title, desc, chips, foot, idx):
    t = THEMES[name]
    W, H = 600, 230
    begin = f"{idx*0.9:.1f}s"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="ct">',
        f'<title id="ct">{esc(title)}: {esc(" ".join(desc))}</title>',
        defs(t, W, H),
        background(t, W, H),
        # travelling highlight along the border
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{t["accent"]}" stroke-width="1.5" '
        f'stroke-dasharray="120 {2*(W+H)}" opacity="0.9"><animate attributeName="stroke-dashoffset" values="0;-{2*(W+H)+120}" dur="7s" begin="{begin}" repeatCount="indefinite"/></rect>',
        f'<circle cx="34" cy="38" r="4" fill="{t["ok"]}"><animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/></circle>',
        f'<text x="46" y="42" font-family="{MONO}" font-size="11.5" letter-spacing="2.2" fill="{t["accent"]}">{esc(kicker)}</text>',
        f'<text x="{W-30}" y="44" text-anchor="end" font-family="{SANS}" font-size="22" fill="{t["faint"]}">↗</text>',
        f'<text x="28" y="84" font-family="{SANS}" font-size="27" font-weight="700" letter-spacing="-0.4" fill="{t["ink"]}">{esc(title)}</text>',
        f'<text x="28" y="116" font-family="{SANS}" font-size="15" fill="{t["muted"]}">{esc(desc[0])}</text>',
        f'<text x="28" y="137" font-family="{SANS}" font-size="15" fill="{t["muted"]}">{esc(desc[1])}</text>',
    ]
    x = 28
    for c in chips:
        w = len(c) * 12 * MONO_W + 20
        out.append(f'<rect x="{x:.0f}" y="160" width="{w:.0f}" height="24" rx="12" fill="{t["panel"]}" stroke="{t["line"]}"/>')
        out.append(f'<text x="{x+10:.0f}" y="176" font-family="{MONO}" font-size="12" fill="{t["ink"]}">{esc(c)}</text>')
        x += w + 8
    out.append(f'<text x="28" y="208" font-family="{MONO}" font-size="11.5" fill="{t["faint"]}">{esc(foot)}</text>')
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Animated official campfire (6-frame sprite sheet, 10 fps)
# ---------------------------------------------------------------------------
def campfire(x, y, scale, base_uri, flame_uri, cid):
    fw, fh, frames = 32, 44, 6
    bw, bh = 56, 32
    s = scale
    fx = x + (bw * s - fw * s) / 2
    fy = y - fh * s + 14 * s
    vals = ";".join(f"{-i*fw*s:.1f}" for i in range(frames))
    return f"""
<g>
  <clipPath id="{cid}"><rect x="{fx:.1f}" y="{fy:.1f}" width="{fw*s:.1f}" height="{fh*s:.1f}"/></clipPath>
  <image href="{base_uri}" x="{x}" y="{y}" width="{bw*s}" height="{bh*s}" style="image-rendering:pixelated"/>
  <g clip-path="url(#{cid})">
    <image href="{flame_uri}" x="{fx:.1f}" y="{fy:.1f}" width="{192*s}" height="{fh*s}" style="image-rendering:pixelated">
      <animate attributeName="x" values="{';'.join(f'{fx - i*fw*s:.1f}' for i in range(frames))}" dur="0.6s" calcMode="discrete" repeatCount="indefinite"/>
    </image>
  </g>
</g>"""


def pixel_corners(x, y, w, h, c, p=5):
    """Pixel-art corner brackets in the THE VILAGE frame style."""
    out = []
    for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        for i in range(4):
            out.append(f'<rect x="{cx + dx*i*p - (p if dx < 0 else 0)}" y="{cy - (p if dy < 0 else 0)}" width="{p}" height="{p}" fill="{c}"/>')
            if i:
                out.append(f'<rect x="{cx - (p if dx < 0 else 0)}" y="{cy + dy*i*p - (p if dy < 0 else 0)}" width="{p}" height="{p}" fill="{c}"/>')
    return "".join(out)


def vilage_card(name, art_uri, base_uri, flame_uri, icon_uri):
    t = THEMES[name]
    g = GOLD[name]
    W, H = 1280, 420
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="vt vd">',
        '<title id="vt">THE VILAGE — signature product by Vitor Dutra Melo</title>',
        '<desc id="vd">A cosy game where real-life habits become quests that grow a village. Built with TypeScript, React and Phaser as an offline-first PWA, with 1,815 passing tests and 74 architecture decision records.</desc>',
        defs(t, W, H),
        background(t, W, H),
        f'<clipPath id="art"><rect x="28" y="28" width="640" height="364" rx="10"/></clipPath>',
        f'<image href="{art_uri}" x="28" y="28" width="640" height="364" preserveAspectRatio="xMidYMid slice" clip-path="url(#art)"/>',
        f'<rect x="28" y="28" width="640" height="364" rx="10" fill="none" stroke="{g}" stroke-opacity="0.55"/>',
        pixel_corners(20, 20, 656, 380, g),
    ]
    X = 712
    out += [
        f'<text x="{X}" y="74" font-family="{MONO}" font-size="12.5" letter-spacing="3" fill="{g}">SIGNATURE PRODUCT · IN DEVELOPMENT</text>',
        f'<image href="{icon_uri}" x="{X}" y="96" width="56" height="56" style="image-rendering:pixelated"/>',
        f'<text x="{X+72}" y="136" font-family="Georgia, \'Times New Roman\', serif" font-size="40" font-weight="700" letter-spacing="1" fill="{t["ink"]}">THE VILAGE</text>',
        f'<text x="{X}" y="186" font-family="{SANS}" font-size="17" fill="{t["muted"]}">Real-life habits become quests that grow a village.</text>',
        f'<text x="{X}" y="210" font-family="{SANS}" font-size="17" fill="{t["muted"]}">Gamification and product thinking, on serious engineering.</text>',
    ]
    facts = [("1,815", "passing tests"), ("74", "ADRs"), ("PWA", "offline-first")]
    fx = X
    for big, small in facts:
        out.append(f'<rect x="{fx}" y="238" width="160" height="70" rx="10" fill="{t["panel"]}" stroke="{t["line"]}"/>')
        out.append(f'<text x="{fx+16}" y="272" font-family="{SANS}" font-size="24" font-weight="700" fill="{g}">{big}</text>')
        out.append(f'<text x="{fx+16}" y="294" font-family="{MONO}" font-size="11.5" fill="{t["muted"]}">{small}</text>')
        fx += 176
    out.append(f'<text x="{X}" y="346" font-family="{MONO}" font-size="12" fill="{t["faint"]}">TypeScript · React · Phaser · IndexedDB · Cloudflare Pages</text>')
    out.append(campfire(1168, 330, 1.6, base_uri, flame_uri, "cf"))
    # warm glow under the fire
    out.append(f'<ellipse cx="{1168+45}" cy="372" rx="70" ry="14" fill="{g}" opacity="0.18"><animate attributeName="opacity" values="0.12;0.24;0.12" dur="1.8s" repeatCount="indefinite"/></ellipse>')
    out.append("</svg>")
    return "\n".join(out)


def footer(name, base_uri, flame_uri):
    t = THEMES[name]
    g = GOLD[name]
    W, H = 1280, 150
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="ft">',
        '<title id="ft">Thanks for stopping by. Backend by trade, builder by choice.</title>',
        defs(t, W, H),
        background(t, W, H),
        f'<line x1="40" y1="112" x2="{W-40}" y2="112" stroke="{t["line"]}"/>',
        f'<line x1="40" y1="112" x2="{W-40}" y2="112" stroke="{t["accent"]}" stroke-dasharray="2 16" opacity="0.6"><animate attributeName="stroke-dashoffset" values="36;0" dur="1.6s" repeatCount="indefinite"/></line>',
        f'<text x="{W/2}" y="64" text-anchor="middle" font-family="{SANS}" font-size="24" font-weight="700" fill="{t["ink"]}">Thanks for stopping by</text>',
        f'<text x="{W/2}" y="92" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{t["muted"]}">backend by trade <tspan fill="{g}">·</tspan> builder by choice</text>',
        campfire(80, 66, 1.2, base_uri, flame_uri, "ff"),
        f'<circle cx="{W-90}" cy="80" r="5" fill="{t["ok"]}"><animate attributeName="r" values="5;8;5" dur="2.4s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0.4;1" dur="2.4s" repeatCount="indefinite"/></circle>',
        f'<text x="{W-104}" y="85" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["muted"]}">open to opportunities</text>',
        "</svg>",
    ]
    return "\n".join(out)


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    art = Image.open(f"{src}/key-art.jpg").convert("RGB")
    art.thumbnail((1280, 720))
    art_uri = data_uri(art, "JPEG", quality=80, optimize=True, progressive=True)
    base_uri = data_uri(Image.open(f"{src}/campfire-base.png"))
    flame_uri = data_uri(Image.open(f"{src}/campfire-flame.png"))
    icon = Image.open(f"{src}/icon.png")
    icon.thumbnail((112, 112))
    icon_uri = data_uri(icon)
    for n in THEMES:
        files = {
            f"terminal-{n}.svg": terminal(n),
            f"vilage-{n}.svg": vilage_card(n, art_uri, base_uri, flame_uri, icon_uri),
            f"footer-{n}.svg": footer(n, base_uri, flame_uri),
        }
        for i, p in enumerate(PROJECTS):
            files[f"card-{p[0]}-{n}.svg"] = card(n, *p, i)
        for fn, body in files.items():
            with open(f"{out}/{fn}", "w") as f:
                f.write(body + "\n")
