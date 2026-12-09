"""Generates the profile identity banners (light and dark) as static SVG.

Design notes
- Wordmark set in the system sans stack; labels in the system monospace stack.
  GitHub renders README SVGs as images, so only system fonts are reliable.
- Right-hand motif: three stacked planes (data, service, product) joined by a
  single request line with ember nodes. A tiny pixel cabin sits on the top plane
  as a nod to THE VILAGE without reusing its artwork.
"""

THEMES = {
    "dark": dict(bg="#0F141A", panel="#151C24", line="#2A3441", ink="#EDE7DD",
                 muted="#8A96A3", ember="#E8913A", moss="#7DB38A", roof="#C65A3A",
                 wall="#D9B98C", door="#6B4A2E"),
    "light": dict(bg="#F7F4EE", panel="#EFEAE1", line="#D6CFC3", ink="#1B2128",
                  muted="#5E6873", ember="#B9621C", moss="#3E7A4E", roof="#B04A2C",
                  wall="#C9A472", door="#5A3D24"),
}

SANS = "-apple-system, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

W, H = 1280, 360


def plane(cx, cy, w, h, stroke, fill, label, label_color):
    """Isometric-ish flat plane drawn as a rhombus with a short side edge."""
    hw, hh = w / 2, h / 2
    top = f"{cx},{cy-hh} {cx+hw},{cy} {cx},{cy+hh} {cx-hw},{cy}"
    edge_l = f"{cx-hw},{cy} {cx},{cy+hh} {cx},{cy+hh+8} {cx-hw},{cy+8}"
    edge_r = f"{cx},{cy+hh} {cx+hw},{cy} {cx+hw},{cy+8} {cx},{cy+hh+8}"
    return (
        f'<polygon points="{edge_l}" fill="{stroke}" opacity="0.55"/>'
        f'<polygon points="{edge_r}" fill="{stroke}" opacity="0.35"/>'
        f'<polygon points="{top}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
        f'<text x="{cx+hw+18}" y="{cy+4}" font-family="{MONO}" font-size="12" '
        f'letter-spacing="2" fill="{label_color}">{label}</text>'
    )


def cabin(x, y, t, px=4):
    """8x7 pixel cabin. x,y = top-left."""
    rows = [
        "...RR...",
        "..RRRR..",
        ".RRRRRR.",
        "RRRRRRRR",
        ".WWWWWW.",
        ".WWDDWW.",
        ".WWDDWW.",
    ]
    col = {"R": t["roof"], "W": t["wall"], "D": t["door"]}
    out = []
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c in col:
                out.append(f'<rect x="{x+i*px}" y="{y+j*px}" width="{px}" height="{px}" fill="{col[c]}"/>')
    # chimney smoke: three fading ember pixels
    for k, op in enumerate((0.9, 0.55, 0.25)):
        out.append(f'<rect x="{x+6*px}" y="{y-(k+1)*px*1.5}" width="{px}" height="{px}" '
                   f'fill="{t["muted"]}" opacity="{op}"/>')
    return "".join(out)


def banner(name):
    t = THEMES[name]
    cx = 1000
    planes = [(150, "PRODUCT"), (215, "SERVICE"), (280, "DATA")]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-labelledby="t d">',
        '<title id="t">Vitor Dutra Melo — Backend Engineer</title>',
        '<desc id="d">Backend engineering, independent games and digital products. London, United Kingdom.</desc>',
        f'<rect width="{W}" height="{H}" rx="14" fill="{t["bg"]}"/>',
        # subtle grid on the right half
        f'<g stroke="{t["line"]}" stroke-width="1" opacity="0.55">',
    ]
    for gx in range(760, W - 20, 40):
        parts.append(f'<line x1="{gx}" y1="24" x2="{gx}" y2="{H-24}"/>')
    for gy in range(40, H - 20, 40):
        parts.append(f'<line x1="760" y1="{gy}" x2="{W-24}" y2="{gy}"/>')
    parts.append("</g>")
    # fade the grid into the background towards the text side
    parts.append(
        f'<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{t["bg"]}" stop-opacity="1"/>'
        f'<stop offset="1" stop-color="{t["bg"]}" stop-opacity="0"/></linearGradient></defs>'
        f'<rect x="740" y="0" width="140" height="{H}" fill="url(#fade)"/>'
    )

    # request line through the planes
    for y, label in reversed(planes):
        parts.append(plane(cx, y, 230, 64, t["line"], t["panel"], label, t["muted"]))
    parts.append(f'<line x1="{cx}" y1="70" x2="{cx}" y2="290" stroke="{t["ember"]}" stroke-width="1.6" stroke-dasharray="3 5"/>')
    for y, _ in planes:
        parts.append(f'<circle cx="{cx}" cy="{y}" r="4.5" fill="{t["ember"]}"/>')
        parts.append(f'<circle cx="{cx}" cy="{y}" r="9" fill="none" stroke="{t["ember"]}" stroke-opacity="0.35"/>')
    parts.append(cabin(cx - 60, 112, t))
    parts.append(f'<circle cx="{cx}" cy="70" r="3" fill="{t["moss"]}"/>')
    parts.append(f'<text x="{cx+12}" y="74" font-family="{MONO}" font-size="11" fill="{t["moss"]}" letter-spacing="1">200 OK</text>')

    # text block
    parts += [
        f'<text x="72" y="96" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{t["ember"]}">LONDON, UK · BACKEND ENGINEER</text>',
        f'<text x="70" y="160" font-family="{SANS}" font-size="56" font-weight="700" letter-spacing="-1" fill="{t["ink"]}">Vitor Dutra Melo</text>',
        f'<text x="72" y="204" font-family="{SANS}" font-size="22" fill="{t["muted"]}">Reliable systems underneath. Thoughtful products on top.</text>',
        f'<line x1="72" y1="238" x2="132" y2="238" stroke="{t["ember"]}" stroke-width="2"/>',
        f'<text x="72" y="276" font-family="{MONO}" font-size="13" letter-spacing="1.5" fill="{t["ink"]}">'
        f'BACKEND ENGINEERING<tspan dx="14" fill="{t["muted"]}">/</tspan><tspan dx="14">INDEPENDENT GAMES</tspan>'
        f'<tspan dx="14" fill="{t["muted"]}">/</tspan><tspan dx="14">DIGITAL PRODUCTS</tspan></text>',
        "</svg>",
    ]
    return "\n".join(parts)


if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    for n in THEMES:
        with open(f"{out}/banner-{n}.svg", "w") as f:
            f.write(banner(n) + "\n")
