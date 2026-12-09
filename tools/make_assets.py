"""Generates the animated profile assets (light and dark) as static SVG files.

Everything is self-contained: no external fonts, scripts or images, so GitHub
renders the files through its image proxy exactly as they are committed.
Animation uses SMIL (<animate>, <animateMotion>), which browsers run inside
SVGs shown with <img>. Durations are slow and loops are seamless, so the motion
reads as "alive" rather than busy.

Usage:  python3 tools/make_assets.py assets/brand
"""

import sys

THEMES = {
    "dark": dict(
        bg0="#070B11", bg1="#0D1520", grid="#1B2634", line="#24364A", panel="#0F1A27",
        ink="#E6EDF3", muted="#8796A8", faint="#4A5A6D",
        accent="#3DD6F5", accent2="#8B9CFF", ok="#34D399", warn="#FBBF24",
    ),
    "light": dict(
        bg0="#FBFBF8", bg1="#F1F4F7", grid="#E1E7EE", line="#C9D4DF", panel="#FFFFFF",
        ink="#0F172A", muted="#526070", faint="#9AA8B7",
        accent="#0891B2", accent2="#4F46E5", ok="#059669", warn="#B45309",
    ),
}

SANS = "-apple-system, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
MONO_W = 0.602  # average advance of common monospace faces, in em


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def defs(t, w, h):
    return f"""<defs>
  <radialGradient id="glowL" cx="18%" cy="20%" r="70%">
    <stop offset="0" stop-color="{t['accent2']}" stop-opacity="0.10"/>
    <stop offset="1" stop-color="{t['accent2']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowR" cx="78%" cy="55%" r="55%">
    <stop offset="0" stop-color="{t['accent']}" stop-opacity="0.12"/>
    <stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/>
  </radialGradient>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
    <circle cx="1" cy="1" r="1" fill="{t['grid']}"/>
  </pattern>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t['bg0']}"/><stop offset="1" stop-color="{t['bg1']}"/>
  </linearGradient>
  <filter id="soft" x="-200%" y="-200%" width="500%" height="500%">
    <feGaussianBlur stdDeviation="3.2"/>
  </filter>
  <linearGradient id="scan" x1="0" x2="1">
    <stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/>
    <stop offset="0.5" stop-color="{t['accent']}" stop-opacity="0.55"/>
    <stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="frame"><rect width="{w}" height="{h}" rx="16"/></clipPath>
</defs>"""


def background(t, w, h):
    return (
        f'<g clip-path="url(#frame)">'
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#dots)" opacity="0.9"/>'
        f'<rect width="{w}" height="{h}" fill="url(#glowL)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#glowR)"/>'
        f"</g>"
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="none" stroke="{t["line"]}"/>'
    )


def chip(x, y, label, t, size=12):
    w = len(label) * size * MONO_W + 22
    return (
        f'<rect x="{x}" y="{y}" width="{w:.0f}" height="26" rx="13" fill="{t["panel"]}" stroke="{t["line"]}"/>'
        f'<text x="{x + 11}" y="{y + 17}" font-family="{MONO}" font-size="{size}" fill="{t["ink"]}">{esc(label)}</text>'
    ), w


def node(x, y, w, h, title, sub, t, pulse_begin):
    """A service box with a title, a subtitle and a soft activity pulse."""
    return f"""
<g>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{t['panel']}" stroke="{t['line']}"/>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="none" stroke="{t['accent']}" stroke-opacity="0">
    <animate attributeName="stroke-opacity" values="0;0.9;0" keyTimes="0;0.12;0.5" dur="4.8s" begin="{pulse_begin}" repeatCount="indefinite"/>
  </rect>
  <circle cx="{x + 14}" cy="{y + 17}" r="3" fill="{t['ok']}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text x="{x + 24}" y="{y + 21}" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{t['ink']}">{esc(title)}</text>
  <text x="{x + 12}" y="{y + 41}" font-family="{MONO}" font-size="10.5" fill="{t['muted']}">{esc(sub)}</text>
</g>"""


def database(cx, y, t, pulse_begin):
    rx, ry, h = 46, 10, 56
    return f"""
<g>
  <path d="M{cx-rx},{y} v{h} a{rx},{ry} 0 0 0 {2*rx},0 v-{h}" fill="{t['panel']}" stroke="{t['line']}"/>
  <ellipse cx="{cx}" cy="{y}" rx="{rx}" ry="{ry}" fill="{t['panel']}" stroke="{t['line']}"/>
  <path d="M{cx-rx},{y+20} a{rx},{ry} 0 0 0 {2*rx},0" fill="none" stroke="{t['line']}"/>
  <ellipse cx="{cx}" cy="{y}" rx="{rx}" ry="{ry}" fill="none" stroke="{t['accent']}" stroke-opacity="0">
    <animate attributeName="stroke-opacity" values="0;0.9;0" keyTimes="0;0.12;0.5" dur="4.8s" begin="{pulse_begin}" repeatCount="indefinite"/>
  </ellipse>
  <text x="{cx}" y="{y+44}" text-anchor="middle" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{t['ink']}">POSTGRES</text>
</g>"""


def packet(path_id, t, color, begin, dur="4.8s", key=None):
    """A glowing packet travelling along a path for part of the cycle."""
    kp = key or "0;1;1"
    kt = "0;0.42;1"
    return f"""
<g opacity="0">
  <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.04;0.38;0.42;1" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>
  <circle r="7" fill="{color}" filter="url(#soft)" opacity="0.8"/>
  <circle r="3.2" fill="{color}"/>
  <animateMotion dur="{dur}" begin="{begin}" repeatCount="indefinite" keyPoints="{kp}" keyTimes="{kt}" calcMode="linear">
    <mpath href="#{path_id}"/>
  </animateMotion>
</g>"""


def label(x, y, text, t, color=None, begin="0s", anchor="start"):
    c = color or t["muted"]
    return f"""
<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MONO}" font-size="10.5" fill="{c}" opacity="0.25">{esc(text)}
  <animate attributeName="opacity" values="0.25;1;1;0.25" keyTimes="0;0.1;0.45;0.6" dur="4.8s" begin="{begin}" repeatCount="indefinite"/>
</text>"""


def hero(name):
    t = THEMES[name]
    W, H = 1280, 440
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="ht hd">',
        '<title id="ht">Vitor Dutra Melo — Backend Developer, London</title>',
        '<desc id="hd">Animated diagram of a request flowing from a client through an API, authentication and domain services to PostgreSQL and back.</desc>',
        defs(t, W, H),
        background(t, W, H),
    ]

    # --- text block -------------------------------------------------------
    out.append(f"""
<g>
  <circle cx="72" cy="84" r="4" fill="{t['ok']}"><animate attributeName="r" values="4;6;4" dur="2.4s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0.5;1" dur="2.4s" repeatCount="indefinite"/></circle>
  <text x="86" y="89" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{t['accent']}">BACKEND DEVELOPER · LONDON, UK</text>
  <text x="64" y="158" font-family="{SANS}" font-size="58" font-weight="700" letter-spacing="-1.2" fill="{t['ink']}">Vitor Dutra Melo</text>
  <text x="66" y="202" font-family="{SANS}" font-size="21" fill="{t['muted']}">Reliable backend systems, and the real products</text>
  <text x="66" y="230" font-family="{SANS}" font-size="21" fill="{t['muted']}">that run on them.</text>
</g>""")
    x = 66
    for lab in ["Node.js", "TypeScript", "Python", "PostgreSQL", "REST APIs"]:
        s, w = chip(x, 270, lab, t)
        out.append(s)
        x += w + 10
    out.append(
        f'<text x="66" y="340" font-family="{MONO}" font-size="12" fill="{t["faint"]}">'
        f'APIs <tspan fill="{t["line"]}">/</tspan> data <tspan fill="{t["line"]}">/</tspan> business logic '
        f'<tspan fill="{t["line"]}">/</tspan> tests <tspan fill="{t["line"]}">/</tspan> delivery</text>'
    )
    # blinking cursor after the line, a quiet nod to the terminal
    out.append(f'<rect x="414" y="330" width="8" height="13" fill="{t["accent"]}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')

    # --- architecture diagram ---------------------------------------------
    # coordinates
    C = (700, 196, 116, 54)   # client
    A = (868, 196, 128, 54)   # api
    U = (1046, 104, 128, 54)  # auth
    D = (1046, 262, 128, 54)  # domain
    db_cx, db_y = 1110, 404 - 60  # postgres (below domain)

    # region frame
    out.append(f'<rect x="676" y="60" width="580" height="350" rx="14" fill="none" stroke="{t["line"]}" stroke-dasharray="2 6" opacity="0.8"/>')
    out.append(f'<text x="692" y="82" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{t["faint"]}">REQUEST TRACE</text>')

    def mid_r(b):
        return (b[0] + b[2], b[1] + b[3] / 2)

    def mid_l(b):
        return (b[0], b[1] + b[3] / 2)

    c1, a0 = mid_r(C), mid_l(A)
    a1 = mid_r(A)
    u0, d0 = mid_l(U), mid_l(D)
    d_bottom = (D[0] + D[2] / 2, D[1] + D[3])
    paths = {
        "p1": f"M{c1[0]},{c1[1]} L{a0[0]},{a0[1]}",
        "p2": f"M{a1[0]},{a1[1]} C{a1[0]+30},{a1[1]} {u0[0]-30},{u0[1]} {u0[0]},{u0[1]}",
        "p3": f"M{U[0]+U[2]/2},{U[1]+U[3]} L{D[0]+D[2]/2},{D[1]}",
        "p4": f"M{d_bottom[0]},{d_bottom[1]} L{db_cx - 0.01},{db_y - 10}",
        "p5": f"M{d0[0]},{d0[1]} C{d0[0]-40},{d0[1]} {a1[0]+10},{a1[1]+60} {a1[0]-30},{A[1]+A[3]}",
        "p6": f"M{a0[0]},{a0[1]+14} L{c1[0]},{c1[1]+14}",
    }
    out.append("<g fill=\"none\">")
    for pid, d in paths.items():
        dash = ' stroke-dasharray="4 5"' if pid in ("p5", "p6") else ""
        out.append(f'<path id="{pid}" d="{d}" stroke="{t["line"]}" stroke-width="1.4"{dash}/>')
    out.append("</g>")
    # moving dash overlay on forward paths: flowing current
    for pid in ("p1", "p2", "p3", "p4"):
        out.append(
            f'<use href="#{pid}" stroke="{t["accent"]}" stroke-width="1.4" fill="none" stroke-dasharray="2 14" opacity="0.55">'
            f'<animate attributeName="stroke-dashoffset" from="32" to="0" dur="1.6s" repeatCount="indefinite"/></use>'
        )

    out.append(node(*C, "CLIENT", "web · mobile", t, "0s"))
    out.append(node(*A, "API", "Express · REST", t, "0.5s"))
    out.append(node(*U, "AUTH", "JWT · bcrypt", t, "1.1s"))
    out.append(node(*D, "DOMAIN", "rules · ledger", t, "1.7s"))
    out.append(database(db_cx, db_y, t, "2.3s"))

    # packets: a request travels forward, a response returns (staggered)
    seg = 4.8
    out.append(packet("p1", t, t["accent"], "0s"))
    out.append(packet("p2", t, t["accent"], f"{seg*0.12:.2f}s"))
    out.append(packet("p3", t, t["accent2"], f"{seg*0.24:.2f}s"))
    out.append(packet("p4", t, t["accent2"], f"{seg*0.36:.2f}s"))
    out.append(packet("p5", t, t["ok"], f"{seg*0.52:.2f}s"))
    out.append(packet("p6", t, t["ok"], f"{seg*0.66:.2f}s"))

    # trace labels that light up as the request passes
    out.append(label(C[0] + C[2] + 6, C[1] - 8, "POST /transfers", t, t["accent"], "0s"))
    out.append(label(U[0] + U[2] + 2, U[1] - 8, "token verified", t, None, f"{seg*0.18:.2f}s", "end"))
    out.append(label(D[0] - 12, D[1] + D[3] + 46, "BEGIN … COMMIT", t, t["accent2"], f"{seg*0.36:.2f}s", "end"))
    out.append(label(C[0] + C[2] + 6, C[1] + C[3] + 26, "201 Created", t, t["ok"], f"{seg*0.66:.2f}s"))

    out.append("</svg>")
    return "\n".join(out)


def pipeline(name):
    """How I build: six stages lit in sequence by a travelling scan line."""
    t = THEMES[name]
    W, H = 1280, 230
    stages = [
        ("01", "CONTRACT", "routes, schemas,", "error formats"),
        ("02", "DOMAIN", "business rules", "in services"),
        ("03", "DATA", "models, migrations,", "transactions"),
        ("04", "TESTS", "rules that cost", "money or trust"),
        ("05", "CI / CD", "checks on every", "push, then deploy"),
        ("06", "PRODUCT", "shipped, versioned,", "documented"),
    ]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="pt pd">',
        '<title id="pt">How I build</title>',
        '<desc id="pd">Six stages: contract, domain, data, tests, CI/CD and product, highlighted one after another.</desc>',
        defs(t, W, H),
        background(t, W, H),
    ]
    cycle = 9.0
    n = len(stages)
    left, right = 48, W - 48
    gap = 16
    bw = (right - left - gap * (n - 1)) / n
    y, bh = 56, 128
    # rail
    out.append(f'<line x1="{left}" y1="{y-18}" x2="{right}" y2="{y-18}" stroke="{t["line"]}"/>')
    out.append(
        f'<rect x="{left}" y="{y-20}" width="160" height="4" rx="2" fill="url(#scan)">'
        f'<animate attributeName="x" values="{left-160};{right}" dur="{cycle}s" repeatCount="indefinite"/></rect>'
    )
    for i, (num, title, l1, l2) in enumerate(stages):
        x = left + i * (bw + gap)
        b = cycle * (i + 0.6) / (n + 1)
        kt = f"0;{(b/cycle):.3f};{min(b/cycle+0.06,0.99):.3f};{min(b/cycle+0.30,0.995):.3f};1"
        out.append(f"""
<g>
  <rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="12" fill="{t['panel']}" stroke="{t['line']}"/>
  <rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="12" fill="none" stroke="{t['accent']}" stroke-width="1.4" opacity="0">
    <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="{kt}" dur="{cycle}s" repeatCount="indefinite"/>
  </rect>
  <circle cx="{x+20:.1f}" cy="{y-18}" r="4" fill="{t['panel']}" stroke="{t['line']}"/>
  <circle cx="{x+20:.1f}" cy="{y-18}" r="4" fill="{t['accent']}" opacity="0">
    <animate attributeName="opacity" values="0;0;1;0.35;0.35" keyTimes="{kt}" dur="{cycle}s" repeatCount="indefinite"/>
  </circle>
  <text x="{x+18:.1f}" y="{y+30}" font-family="{MONO}" font-size="11" fill="{t['faint']}">{num}</text>
  <text x="{x+18:.1f}" y="{y+56}" font-family="{MONO}" font-size="14" letter-spacing="1.6" fill="{t['ink']}">{esc(title)}</text>
  <text x="{x+18:.1f}" y="{y+84}" font-family="{SANS}" font-size="13" fill="{t['muted']}">{esc(l1)}</text>
  <text x="{x+18:.1f}" y="{y+102}" font-family="{SANS}" font-size="13" fill="{t['muted']}">{esc(l2)}</text>
</g>""")
    out.append("</svg>")
    return "\n".join(out)


def divider(name):
    """A thin animated rule used between major sections."""
    t = THEMES[name]
    W, H = 1280, 24
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/><stop offset="0.5" stop-color="{t['accent']}" stop-opacity="0.9"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></linearGradient></defs>
<line x1="0" y1="12" x2="{W}" y2="12" stroke="{t['line']}"/>
<rect x="-240" y="11" width="240" height="2" fill="url(#g)"><animate attributeName="x" values="-240;{W}" dur="6s" repeatCount="indefinite"/></rect>
<circle cx="{W/2}" cy="12" r="3" fill="{t['accent']}"><animate attributeName="opacity" values="1;0.3;1" dur="2.4s" repeatCount="indefinite"/></circle>
</svg>"""


if __name__ == "__main__":
    out = sys.argv[1]
    for n in THEMES:
        for kind, fn in (("hero", hero), ("pipeline", pipeline), ("divider", divider)):
            with open(f"{out}/{kind}-{n}.svg", "w") as f:
                f.write(fn(n) + "\n")
