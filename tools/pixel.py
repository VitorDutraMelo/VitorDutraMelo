"""Pixel-art identity for the profile: hero scene, project cards, pipeline and
footer, in light (day) and dark (night) versions.

The scene uses official THE VILAGE sprites (buildings, trees, lantern, campfire)
embedded as data URIs and recast as a backend: the watchtower is the API
gateway, the cabin handles auth, the cottage runs the services and the
warehouse is PostgreSQL. Everything is static SVG with SMIL animation.

Usage:  python3 tools/pixel.py <sprites-dir> <out-dir>
"""

import base64
import io
import os
import sys


# ---------------------------------------------------------------------------
# 5x7 pixel font
# ---------------------------------------------------------------------------
G = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "10101", "11001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    " ": ["00000"] * 7,
    ".": ["00000"] * 6 + ["00100"],
    ",": ["00000"] * 5 + ["00100", "01000"],
    ":": ["00000", "00100", "00000", "00000", "00000", "00100", "00000"],
    "·": ["00000", "00000", "00000", "00100", "00000", "00000", "00000"],
    "/": ["00001", "00001", "00010", "00100", "01000", "10000", "10000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "#": ["01010", "11111", "01010", "01010", "01010", "11111", "01010"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    ">": ["10000", "01000", "00100", "00010", "00100", "01000", "10000"],
    "_": ["00000"] * 6 + ["11111"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
}


def ptext_width(s, p, gap=1):
    return len(s) * (5 + gap) * p - gap * p


def ptext(s, x, y, p, fill, gap=1, shadow=None, extra=""):
    """Pixel text as a single path (fast to render)."""
    def path(ox, oy):
        d = []
        cx = ox
        for ch in s.upper():
            g = G.get(ch, G[" "])
            for j, row in enumerate(g):
                i = 0
                while i < 5:
                    if row[i] == "1":
                        k = i
                        while k < 5 and row[k] == "1":
                            k += 1
                        d.append(f"M{cx+i*p:.1f},{oy+j*p:.1f}h{(k-i)*p:.1f}v{p:.1f}h-{(k-i)*p:.1f}z")
                        i = k
                    else:
                        i += 1
            cx += (5 + gap) * p
        return "".join(d)
    out = ""
    if shadow:
        out += f'<path d="{path(x + p, y + p)}" fill="{shadow}"/>'
    out += f'<path d="{path(x, y)}" fill="{fill}" {extra}/>'
    return out


def sprite(grid, pal, x, y, p, extra=""):
    """Draws an ASCII pixel grid. '.' is transparent; other chars map to pal."""
    by = {}
    for j, row in enumerate(grid):
        for i, ch in enumerate(row):
            if ch in pal:
                by.setdefault(ch, []).append(f"M{x+i*p:.1f},{y+j*p:.1f}h{p}v{p}h-{p}z")
    return f'<g {extra}>' + "".join(f'<path d="{"".join(v)}" fill="{pal[k]}"/>' for k, v in by.items()) + "</g>"


def data_uri(img, fmt="PNG"):
    buf = io.BytesIO()
    img.save(buf, fmt)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


def half(img, which):
    """Day/night sprites hold two frames side by side."""
    w = img.width // 2
    return img.crop((0, 0, w, img.height)) if which == 0 else img.crop((w, 0, img.width, img.height))


PIX = "image-rendering:pixelated;image-rendering:crisp-edges"

THEME = {
    "dark": dict(sky0="#0B1026", sky1="#1B2350", sky2="#3A2F5E", ground="#2E4A2C", ground2="#22381F",
                 ink="#F4F1E8", sub="#9FB3D9", gold="#F2C14E", shadow="#1A1230", accent="#4FE3FF",
                 panel="#141A33", line="#2B3566"),
    "light": dict(sky0="#7EC8F2", sky1="#B8E3FA", sky2="#FDE7C6", ground="#5FA84B", ground2="#4C8D3B",
                  ink="#16213E", sub="#2F4A7A", gold="#C9781A", shadow="", accent="#0E7FA8",
                  panel="#FFFFFF", line="#D5DEEA"),
}


# ---------------------------------------------------------------------------
# Hero: the Backend Village
# ---------------------------------------------------------------------------
def hero(name, S):
    t = THEME[name]
    night = name == "dark"
    fr = 1 if night else 0
    W, H = 1280, 500
    gy = 420  # ground line
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
         '<title id="t">Vitor Dutra Melo — Backend Developer, London</title>',
         '<desc id="d">An animated pixel-art village where each building is a backend service: API gateway, auth, services and a PostgreSQL warehouse, with data packets travelling between them.</desc>',
         f'''<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['sky0']}"/><stop offset="0.6" stop-color="{t['sky1']}"/><stop offset="1" stop-color="{t['sky2']}"/></linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>''',
         '<g clip-path="url(#frame)">',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    # stars or sun
    import random
    rnd = random.Random(7)
    if night:
        for i in range(70):
            x, y = rnd.randint(10, W - 10), rnd.randint(10, 300)
            s = rnd.choice((2, 2, 3, 4))
            d = rnd.uniform(1.6, 4.0)
            o.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="#FFFFFF" opacity="0.8"><animate attributeName="opacity" values="0.15;1;0.15" dur="{d:.1f}s" begin="{rnd.uniform(0,3):.1f}s" repeatCount="indefinite"/></rect>')
        moon = ["..WWWW..", ".WWWWWW.", "WWWWWW..", "WWWWW...", "WWWWW...", "WWWWWW..", ".WWWWWW.", "..WWWW.."]
        o.append(sprite(moon, {"W": "#FFF4C8"}, 1130, 54, 7))
        # shooting star
        o.append(f'<rect x="0" y="0" width="60" height="3" fill="#FFFFFF" opacity="0" transform="rotate(20)"><animate attributeName="x" values="300;900" dur="9s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0.9;0;0" keyTimes="0;0.05;0.12;1" dur="9s" repeatCount="indefinite"/></rect>')
    else:
        sun = ["..YYYY..", ".YYYYYY.", "YYYYYYYY", "YYYYYYYY", "YYYYYYYY", "YYYYYYYY", ".YYYYYY.", "..YYYY.."]
        o.append(f'<circle cx="1158" cy="82" r="44" fill="#FFE27A" opacity="0.35" filter="url(#glow)"><animate attributeName="r" values="40;50;40" dur="4s" repeatCount="indefinite"/></circle>')
        o.append(sprite(sun, {"Y": "#FFD447"}, 1130, 54, 7))
    # clouds drifting
    cloud = [".....WWWW......", "...WWWWWWWW....", ".WWWWWWWWWWWW..", "WWWWWWWWWWWWWWW"]
    ccol = "#2E3A70" if night else "#FFFFFF"
    for i, (cy, dur, beg, sc) in enumerate(((120, 70, 0, 6), (190, 95, -40, 5), (70, 120, -80, 4))):
        o.append(f'<g opacity="{0.55 if night else 0.95}">{sprite(cloud, {"W": ccol}, 0, cy, sc)}<animateTransform attributeName="transform" type="translate" values="-120 0;{W+40} 0" dur="{dur}s" begin="{beg}s" repeatCount="indefinite"/></g>')

    # distant hills
    hill = t["ground2"]
    o.append(f'<path d="M0,{gy-40} q120,-60 260,-20 q140,40 300,-30 q170,-60 340,10 q160,40 380,-30 L{W},{gy} L0,{gy}z" fill="{hill}" opacity="0.55"/>')

    # ground strip with pixel grass
    o.append(f'<rect x="0" y="{gy}" width="{W}" height="{H-gy}" fill="{t["ground"]}"/>')
    o.append(f'<rect x="0" y="{gy}" width="{W}" height="6" fill="{t["ground2"]}"/>')
    for x in range(0, W, 12):
        h = 4 if (x // 12) % 3 else 8
        o.append(f'<rect x="{x}" y="{gy-h+2}" width="4" height="{h}" fill="{t["ground"]}"/>')
    # path of stones
    for x in range(560, 1270, 26):
        o.append(f'<rect x="{x}" y="{gy+30 + (6 if (x//26)%2 else 0)}" width="16" height="8" fill="{"#5A5F73" if night else "#C9B58C"}" opacity="0.9"/>')

    def img(key, x, y, scale=1.0, frame=fr, two=True):
        im = S[key]
        if two:
            im = half(im, frame)
        w, h = im.width * scale, im.height * scale
        return f'<image href="{data_uri(im)}" x="{x}" y="{y - h:.0f}" width="{w:.0f}" height="{h:.0f}" style="{PIX}"/>', w, h

    # trees behind
    for key, x, sc in (("tree-pine-a", 520, 1.0), ("tree-oak-a", 1180, 0.9), ("tree-pine-b", 1225, 0.8), ("tree-oak-b", 470, 0.8)):
        s, _, _ = img(key, x, gy + 6, sc, two=False)
        o.append(s)

    # services (buildings) with sign labels
    services = [
        ("watchtower", 600, 1.05, "API", "gateway"),
        ("cabin", 720, 0.95, "AUTH", "jwt"),
        ("cottage", 905, 1.0, "LOGIC", "rules"),
        ("warehouse", 1050, 0.95, "DB", "data"),
    ]
    anchors = []
    for key, x, sc, lab, sub in services:
        s, w, h = img(key, x, gy + 8, sc, frame=1 if key == "warehouse" else fr)
        o.append(s)
        cx = x + w / 2
        anchors.append((cx, gy + 8 - h))
        # sign above roof
        lw = ptext_width(lab, 3) + 16
        sy = gy + 8 - h - 34
        o.append(f'<rect x="{cx - lw/2:.0f}" y="{sy:.0f}" width="{lw:.0f}" height="26" fill="#6B4A2E" stroke="#3B2716" stroke-width="3"/>')
        o.append(ptext(lab, cx - ptext_width(lab, 3) / 2, sy + 3 + 2.5, 3, "#F8E7C0"))
        o.append(f'<rect x="{cx-2:.0f}" y="{sy+26:.0f}" width="4" height="10" fill="#3B2716"/>')
        if night and key != "warehouse":
            # flicker of the lit windows: overlay the day frame fading in and out
            d, _, _ = img(key, x, gy + 8, sc, frame=0)
            o.append(d.replace("<image ", '<image opacity="0" ').replace("/>", f'><animate attributeName="opacity" values="0;0;0.45;0;0" keyTimes="0;0.4;0.5;0.6;1" dur="{3.2 + len(lab)*0.3:.1f}s" repeatCount="indefinite"/></image>', 1))

    # lanterns
    for x in (690, 1020):
        s, _, _ = img("lantern-post", x, gy + 10, 1.0)
        o.append(s)

    # campfire (official sprite, 6 frames)
    fx, fy, sc = 812, gy + 26, 1.0
    base = S["campfire-base"]
    flame = S["campfire-flame"]
    bw, bh = base.width * sc, base.height * sc
    o.append(f'<image href="{data_uri(base)}" x="{fx}" y="{fy - bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" style="{PIX}"/>')
    fw, fh = 32 * sc, 44 * sc
    fxx = fx + (bw - fw) / 2
    fyy = fy - bh - fh + 22
    o.append(f'<clipPath id="fl"><rect x="{fxx:.1f}" y="{fyy:.1f}" width="{fw:.1f}" height="{fh:.1f}"/></clipPath>')
    o.append(f'<g clip-path="url(#fl)"><image href="{data_uri(flame)}" x="{fxx:.1f}" y="{fyy:.1f}" width="{192*sc:.1f}" height="{fh:.1f}" style="{PIX}">'
             f'<animate attributeName="x" values="{";".join(f"{fxx - i*fw:.1f}" for i in range(6))}" dur="0.6s" calcMode="discrete" repeatCount="indefinite"/></image></g>')
    o.append(f'<ellipse cx="{fx+bw/2:.0f}" cy="{fy-4}" rx="60" ry="12" fill="#FFB347" opacity="0.25"><animate attributeName="opacity" values="0.15;0.35;0.15" dur="1.6s" repeatCount="indefinite"/></ellipse>')

    # data packets hopping between services along arcs
    for i in range(3):
        (ax, ay), (bx, by) = anchors[i], anchors[i + 1]
        mx = (ax + bx) / 2
        top = min(ay, by) - 70
        pid = f"arc{i}"
        o.append(f'<path id="{pid}" d="M{ax:.0f},{ay:.0f} Q{mx:.0f},{top:.0f} {bx:.0f},{by:.0f}" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="4 8" opacity="0.55"><animate attributeName="stroke-dashoffset" values="24;0" dur="1s" repeatCount="indefinite"/></path>')
        for k, col in enumerate((t["accent"], t["gold"])):
            beg = f"{i*0.7 + k*1.6:.1f}s"
            o.append(f'<g><rect x="-6" y="-6" width="12" height="12" fill="{col}" filter="url(#glow)" opacity="0.8"/><rect x="-4" y="-4" width="8" height="8" fill="{col}"/>'
                     f'<animateMotion dur="2.2s" begin="{beg}" repeatCount="indefinite" rotate="0"><mpath href="#{pid}"/></animateMotion></g>')

    # ---- text block ------------------------------------------------------
    o.append(f'<rect x="40" y="40" width="560" height="250" rx="0" fill="{t["panel"]}" opacity="{0.55 if night else 0.65}"/>')
    # pixel frame corners
    for (cx, cy) in ((40, 40), (592, 40), (40, 282), (592, 282)):
        o.append(f'<rect x="{cx}" y="{cy}" width="8" height="8" fill="{t["gold"]}"/>')
    o.append(f'<rect x="40" y="40" width="560" height="250" fill="none" stroke="{t["gold"]}" stroke-width="2" opacity="0.7"/>')
    o.append(ptext("HELLO, WORLD! I'M", 68, 66, 3, t["accent"]))
    o.append(ptext("VITOR", 66, 100, 9, t["gold"], shadow=t["shadow"]))
    o.append(ptext("DUTRA MELO", 66, 176, 7, t["ink"], shadow=t["shadow"]))
    o.append(ptext("BACKEND DEVELOPER · LONDON", 68, 244, 3, t["sub"]))
    # blinking cursor
    o.append(f'<rect x="{68 + ptext_width("BACKEND DEVELOPER · LONDON", 3) + 8:.0f}" y="244" width="9" height="21" fill="{t["accent"]}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect>')

    # tech chips, pixel style, along the bottom
    x = 40
    for lab, col in (("NODE.JS", "#5FA04E"), ("TYPESCRIPT", "#3178C6"), ("PYTHON", "#E5B92E"), ("POSTGRESQL", "#4169E1"), ("REST APIS", "#E0533D")):
        w = ptext_width(lab, 2) + 20
        o.append(f'<rect x="{x}" y="{gy+38}" width="{w:.0f}" height="26" fill="{col}"/><rect x="{x}" y="{gy+60}" width="{w:.0f}" height="4" fill="#000" opacity="0.25"/>')
        o.append(ptext(lab, x + 10, gy + 45, 2, "#FFFFFF"))
        x += w + 10

    o.append("</g>")
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="{t["line"]}" stroke-width="2"/>')
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------------------
# Illustrated, colourful project cards (one version works on both themes)
# ---------------------------------------------------------------------------
W_, K, Y_, R_, B_, G_, O_ = "#FFFFFF", "#1B1B2F", "#FFD447", "#FF5C5C", "#5CC8FF", "#5BE38B", "#FF9F43"

ICONS = {
    # 16x16-ish grids
    "chain": (["......KKKK......", ".....KWWWWK.....", "....KWKKKKWK....", "....KWK..KWK....", "....KWK..KWK....",
               "....KWKKKKWK....", ".....KWWWWK.....", "......KWWK......", "......KWWK......", ".....KWWWWK.....",
               "....KWKKKKWK....", "....KWK..KWK....", "....KWK..KWK....", "....KWKKKKWK....", ".....KWWWWK.....", "......KKKK......"],
              {"K": K, "W": B_}),
    "wallet": (["................", "..KKKKKKKKKKKK..", ".KOOOOOOOOOOOOK.", ".KOOOOOOOOOOOOK.", ".KOOOOOOOKKKKKK.",
                ".KOOOOOOKYYYYK..", ".KOOOOOOKYKKYK..", ".KOOOOOOKYYYYK..", ".KOOOOOOOKKKKKK.", ".KOOOOOOOOOOOOK.",
                ".KOOOOOOOOOOOOK.", "..KKKKKKKKKKKK..", "................"], {"K": K, "O": "#8E5CF5", "Y": Y_}),
    "mail": (["................", "KKKKKKKKKKKKKKKK", "KWKWWWWWWWWWWKWK", "KWWKWWWWWWWWKWWK", "KWWWKWWWWWWKWWWK",
              "KWWWWKWWWWKWWWWK", "KWWWWWKKKKWWWWWK", "KWWWWWWWWWWWWWWK", "KWWWWWWWWWWWWWWK", "KKKKKKKKKKKKKKKK"],
             {"K": K, "W": W_}),
    "cup": (["....W..W..W.....", "...W..W..W......", "....W..W..W.....", "................", "..KKKKKKKKKKK...",
             "..KRRRRRRRRRKKK.", "..KRRRRRRRRRK.K.", "..KRRWRRRRRRK.K.", "..KRRWRRRRRRKKK.", "..KRRRRRRRRRK...",
             "...KRRRRRRRK....", "....KKKKKKK.....", ".KKKKKKKKKKKKK.."], {"K": K, "R": "#E76F51", "W": W_}),
    "clock": ([".....KKKKKK.....", "...KKWWWWWWKK...", "..KWWWWKWWWWWK..", ".KWWWWWKWWWWWWK.", ".KWWWWWKWWWWWWK.",
               "KWWWWWWKWWWWWWWK", "KWWWWWWKWWWWWWWK", "KWWWWWWKWWWWWWWK", "KWWWWWWWWWWWWWWK", "KWWWWWWWWWWWWWWK",
               ".KWWWWWWWWWWWWK.", ".KWWWWWWWWWWWWK.", "..KWWWWWWWWWWK..", "...KKWWWWWWKK...", ".....KKKKKK....."],
              {"K": K, "W": W_}),
    "trophy": (["KK..............", ".KK.............", "..KKKKKKKKKKKKKK", "..KYYYYYYYYYYYYK", "..KYYKYYKYYKYYYK",
                "...KYYYYYYYYYYK.", "...KYYKYYKYYKYK.", "....KYYYYYYYYK..", "....KKKKKKKKKK..", "....K...........",
                ".....KKKKKKKKK..", "......KOK..KOK..", "......KKK..KKK.."], {"K": K, "Y": Y_, "O": O_}),
}


def anim_icon(kind, x, y, p):
    grid, pal = ICONS[kind]
    s = sprite(grid, pal, x, y, p)
    extras = ""
    if kind == "chain":
        # rising analytics bars beside the link
        for i, h in enumerate((3, 6, 9, 12)):
            bx = x + 17 * p + i * 3 * p
            extras += (f'<rect x="{bx}" y="{y+16*p}" width="{2*p}" height="0" fill="{Y_}" stroke="{K}" stroke-width="2">'
                       f'<animate attributeName="height" values="0;{h*p};{h*p};0" keyTimes="0;0.3;0.85;1" dur="3s" begin="{i*0.2:.1f}s" repeatCount="indefinite"/>'
                       f'<animate attributeName="y" values="{y+16*p};{y+16*p-h*p};{y+16*p-h*p};{y+16*p}" keyTimes="0;0.3;0.85;1" dur="3s" begin="{i*0.2:.1f}s" repeatCount="indefinite"/></rect>')
        return f'<g><animateTransform attributeName="transform" type="rotate" values="-6 {x+8*p} {y+8*p};6 {x+8*p} {y+8*p};-6 {x+8*p} {y+8*p}" dur="3s" repeatCount="indefinite"/>{s}</g>' + extras
    if kind == "wallet":
        coin = [".KKK.", "KYYYK", "KYKYK", "KYYYK", ".KKK."]
        for i in range(3):
            cx = x + (4 + i * 4) * p
            extras += (f'<g opacity="0">{sprite(coin, {"K": K, "Y": Y_}, cx, y - 8 * p, p * 0.8)}'
                       f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {8*p}" dur="1.8s" begin="{i*0.6:.1f}s" repeatCount="indefinite"/>'
                       f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.2;0.8;1" dur="1.8s" begin="{i*0.6:.1f}s" repeatCount="indefinite"/></g>')
        return extras + s
    if kind == "mail":
        return (f'<g><animateTransform attributeName="transform" type="translate" values="-10 6;10 -6;-10 6" dur="2.6s" repeatCount="indefinite"/>{s}</g>'
                + "".join(f'<rect x="{x - (6+i*5)*p}" y="{y + (3+i*2)*p}" width="{(3-i)*p}" height="{p}" fill="{W_}" opacity="0.6"><animate attributeName="opacity" values="0.1;0.8;0.1" dur="1.3s" begin="{i*0.3:.1f}s" repeatCount="indefinite"/></rect>' for i in range(3)))
    if kind == "cup":
        # steam pixels flicker, plus a sparkline drawing itself
        steam = "".join(f'<animate attributeName="opacity" values="0.2;1;0.2" dur="1.4s" begin="{i*0.35:.2f}s" repeatCount="indefinite"/>' for i in range(1))
        g = f'<g>{steam}{sprite(grid[:3], pal, x, y, p)}</g>' + sprite(grid[3:], pal, x, y + 3 * p, p)
        px = x + 18 * p
        pts = [(0, 10), (3, 7), (6, 9), (9, 4), (12, 6), (15, 1)]
        d = "M" + " L".join(f"{px + a*p:.0f},{y + b*p:.0f}" for a, b in pts)
        g += (f'<path d="{d}" fill="none" stroke="{Y_}" stroke-width="{p}" stroke-linejoin="miter" stroke-dasharray="400" stroke-dashoffset="400">'
              f'<animate attributeName="stroke-dashoffset" values="400;0;0;400" keyTimes="0;0.45;0.85;1" dur="3.4s" repeatCount="indefinite"/></path>')
        return g
    if kind == "clock":
        c = (x + 8 * p, y + 8 * p)
        return (s + f'<rect x="{c[0]-p/2}" y="{c[1]-5*p}" width="{p}" height="{5*p}" fill="{R_}"><animateTransform attributeName="transform" type="rotate" values="0 {c[0]} {c[1]};360 {c[0]} {c[1]}" dur="4s" repeatCount="indefinite"/></rect>'
                f'<rect x="{c[0]-p}" y="{c[1]-p}" width="{2*p}" height="{2*p}" fill="{K}"/>')
    if kind == "trophy":
        sp = ""
        for i, (dx, dy) in enumerate(((-3, -2), (17, 1), (15, 12), (-2, 10))):
            sp += (f'<path d="M{x+dx*p},{y+dy*p-p} h{p} v{p} h{p} v{p} h-{p} v{p} h-{p} v-{p} h-{p} v-{p} h{p}z" fill="{W_}" opacity="0">'
                   f'<animate attributeName="opacity" values="0;1;0" dur="1.6s" begin="{i*0.4:.1f}s" repeatCount="indefinite"/></path>')
        return f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="2s" repeatCount="indefinite"/>{s}</g>' + sp
    return s


CARDS = [
    ("link-analytics", "chain", ("#3A1C71", "#2D6CDF"), "LINK ANALYTICS", "Short links, real click analytics",
     ["TypeScript", "Express 5", "PostgreSQL", "Prisma"]),
    ("payment-wallet", "wallet", ("#11998E", "#2E7D5B"), "WALLET API", "Deposits, transfers, JWT auth",
     ["Node.js", "PostgreSQL", "Prisma", "JWT"]),
    ("taskflow", "mail", ("#C2185B", "#7B1FA2"), "TASKFLOW API", "Tasks + email notifications",
     ["TypeScript", "Prisma", "Mailgun", "OpenAPI"]),
    ("transaction-stats", "cup", ("#E65C00", "#B23A48"), "TRANSACTION STATS", "Live stats, sliding window",
     ["Java 21", "Spring Boot", "JUnit"]),
    ("shiftmark", "clock", ("#0F4C81", "#1597BB"), "SHIFTMARK", "Offline-first, shipped by CI",
     ["React", "TypeScript", "IndexedDB"]),
    ("retail-pos", "trophy", ("#5B3A9E", "#D9480F"), "RETAIL POS API", "Products, stock and sales",
     ["TypeScript", "Express", "Prisma", "JWT"]),
]
SANS = "-apple-system, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"


def card(slug, icon, cols, title, line, chips, idx):
    W, H = 600, 300
    p = 7
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">',
         f'<title id="t">{title.title()}: {line}. {", ".join(chips)}.</title>'.replace('&', 'and'),
         f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{cols[0]}"/><stop offset="1" stop-color="{cols[1]}"/></linearGradient>'
         f'<pattern id="d" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="2" height="2" fill="#FFFFFF" opacity="0.12"/></pattern>'
         f'<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>',
         '<g clip-path="url(#c)">',
         f'<rect width="{W}" height="{H}" fill="url(#g)"/>',
         f'<rect width="{W}" height="{H}" fill="url(#d)"/>',
         # shine sweep
         f'<rect x="-200" y="-50" width="80" height="{H+100}" fill="#FFFFFF" opacity="0.10" transform="skewX(-20)"><animate attributeName="x" values="-200;{W+200}" dur="5s" begin="{idx*0.7:.1f}s" repeatCount="indefinite"/></rect>',
         # big icon on the right
         anim_icon(icon, 330 if icon in ('chain', 'cup') else 400, 80, p),
         # title + line
         ptext(title, 30, 34, 4 if len(title) < 16 else 3, "#FFFFFF", shadow="#00000055"),
         f'<text x="30" y="{100 if len(title) < 16 else 92}" font-family="{SANS}" font-size="20" font-weight="600" fill="#FFFFFF" opacity="0.92">{line}</text>',
         ]
    y = 220
    x = 30
    for c in chips:
        w = len(c) * 8.6 + 22
        o.append(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="30" rx="15" fill="#FFFFFF" opacity="0.18"/>')
        o.append(f'<text x="{x+11}" y="{y+20}" font-family="{SANS}" font-size="14" font-weight="600" fill="#FFFFFF">{c}</text>')
        x += w + 8
    # arrow
    o.append(f'<g>{ptext(">", W-50, 34, 3, "#FFFFFF")}<animateTransform attributeName="transform" type="translate" values="0 0;6 0;0 0" dur="1.4s" repeatCount="indefinite"/></g>')
    o.append("</g></svg>")
    return "\n".join(o)


# ---------------------------------------------------------------------------
# Pipeline: a pixel packet walks across six coloured stages
# ---------------------------------------------------------------------------
STAGES = [("CONTRACT", "#7C4DFF"), ("DOMAIN", "#2D6CDF"), ("DATA", "#11998E"), ("TESTS", "#F4A300"), ("CI/CD", "#E8505B"), ("SHIP", "#14B8A6")]
STAGE_ICONS = {
    "CONTRACT": ["KKKKKK..", "KWWWWKK.", "KWKKWWK.", "KWWWWWK.", "KWKKKWK.", "KWWWWWK.", "KKKKKKK."],
    "DOMAIN": ["..KKK...", ".KWWWK..", "KWWKWWK.", "KWKKKWK.", "KWWKWWK.", ".KWWWK..", "..KKK..."],
    "DATA": [".KKKKK..", "KWWWWWK.", "KKKKKKK.", "KWWWWWK.", "KKKKKKK.", "KWWWWWK.", ".KKKKK.."],
    "TESTS": [".......K", "......KW", ".....KW.", "K...KW..", "WK.KW...", ".WKW....", "..W....."],
    "CI/CD": ["..KKKK..", ".KW..WK.", "KW....K.", "K...KKKK", "KKKK...K", ".K....WK", ".KW..WK.", "..KKKK.."],
    "SHIP": ["...K....", "..KWK...", "..KWK...", ".KWWWK..", ".KWWWK..", "KWKWKWK.", "K.KKK.K."],
}


def pipeline(name):
    t = THEME[name]
    W, H = 1280, 210
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">',
         '<title id="t">How I build: contract, domain, data, tests, CI/CD, ship.</title>',
         f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath><filter id="glow"><feGaussianBlur stdDeviation="3"/></filter></defs>',
         '<g clip-path="url(#c)">',
         f'<rect width="{W}" height="{H}" fill="{t["panel"]}"/>']
    n = len(STAGES)
    bw, gap, x0, y0 = 178, 22, 40, 50
    cyc = 7.2
    rail_y = y0 + 120
    o.append(f'<rect x="{x0}" y="{rail_y}" width="{n*bw+(n-1)*gap}" height="6" fill="{t["line"]}"/>')
    for i, (lab, col) in enumerate(STAGES):
        x = x0 + i * (bw + gap)
        k = (i + 0.5) / n
        o.append(f'<g><rect x="{x}" y="{y0}" width="{bw}" height="100" fill="{col}"/><rect x="{x}" y="{y0+92}" width="{bw}" height="8" fill="#000" opacity="0.25"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -8;0 0;0 0" keyTimes="0;{max(k-0.06,0):.3f};{k:.3f};{min(k+0.06,1):.3f};1" dur="{cyc}s" repeatCount="indefinite"/>'
                 f'{sprite(STAGE_ICONS[lab], {"K": "#FFFFFF", "W": col}, x + 16, y0 + 18, 5)}'
                 f'{ptext(lab, x + 16, y0 + 66, 3, "#FFFFFF")}'
                 f'{ptext(f"0{i+1}", x + bw - 40, y0 + 18, 2, "#FFFFFF", extra=chr(32)+"opacity=\"0.6\"")}</g>')
        o.append(f'<rect x="{x + bw/2 - 6}" y="{rail_y - 3}" width="12" height="12" fill="{t["line"]}"/>')
        o.append(f'<rect x="{x + bw/2 - 6}" y="{rail_y - 3}" width="12" height="12" fill="{col}" opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{k:.3f};{min(k+0.01,1):.3f};1" dur="{cyc}s" repeatCount="indefinite"/></rect>')
    # the walking packet
    end = x0 + n * bw + (n - 1) * gap
    o.append(f'<g><rect x="-8" y="{rail_y-12}" width="16" height="16" fill="{t["accent"]}" filter="url(#glow)"/><rect x="-6" y="{rail_y-10}" width="12" height="12" fill="{t["accent"]}"/>'
             f'<animateTransform attributeName="transform" type="translate" values="{x0} 0;{end} 0" dur="{cyc}s" repeatCount="indefinite"/></g>')
    o.append("</g></svg>")
    return "\n".join(o)


# ---------------------------------------------------------------------------
# Footer: a strip of the village at night/day
# ---------------------------------------------------------------------------
def footer(name, S):
    t = THEME[name]
    fr = 1 if name == "dark" else 0
    W, H = 1280, 170
    gy = 140
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">',
         '<title id="t">Thanks for stopping by. Backend by trade, builder by choice.</title>',
         f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["sky0"]}"/><stop offset="1" stop-color="{t["sky2"]}"/></linearGradient>'
         f'<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>',
         '<g clip-path="url(#c)">',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    if name == "dark":
        import random
        r = random.Random(3)
        for _ in range(30):
            o.append(f'<rect x="{r.randint(0,W)}" y="{r.randint(5,90)}" width="2" height="2" fill="#fff"><animate attributeName="opacity" values="0.2;1;0.2" dur="{r.uniform(1.5,3.5):.1f}s" repeatCount="indefinite"/></rect>')
    o.append(f'<rect x="0" y="{gy}" width="{W}" height="{H-gy}" fill="{t["ground"]}"/>')
    for key, x, sc in (("tree-pine-a", 30, 0.7), ("tree-oak-a", 1130, 0.65)):
        im = S[key]
        o.append(f'<image href="{data_uri(im)}" x="{x}" y="{gy+4-im.height*sc:.0f}" width="{im.width*sc:.0f}" height="{im.height*sc:.0f}" style="{PIX}"/>')
    im = half(S["cottage"], fr)
    o.append(f'<image href="{data_uri(im)}" x="150" y="{gy+6-im.height*0.8:.0f}" width="{im.width*0.8:.0f}" height="{im.height*0.8:.0f}" style="{PIX}"/>')
    o.append(ptext("THANKS FOR STOPPING BY", W/2 - ptext_width("THANKS FOR STOPPING BY", 5)/2, 36, 5, t["gold"], shadow=t["shadow"]))
    sub = "BACKEND BY TRADE · BUILDER BY CHOICE"
    o.append(ptext(sub, W/2 - ptext_width(sub, 2)/2, 88, 2, t["ink"]))
    # walking packet
    o.append(f'<g><rect x="0" y="{gy-14}" width="12" height="12" fill="{t["accent"]}"/><animateTransform attributeName="transform" type="translate" values="300 0;1080 0" dur="8s" repeatCount="indefinite"/>'
             f'<animateTransform attributeName="transform" type="translate" additive="sum" values="0 0;0 -10;0 0" dur="0.5s" repeatCount="indefinite"/></g>')
    o.append("</g></svg>")
    return "\n".join(o)


if __name__ == "__main__":
    from PIL import Image
    src, out = sys.argv[1], sys.argv[2]
    S = {os.path.splitext(f)[0]: Image.open(os.path.join(src, f)).convert("RGBA") for f in os.listdir(src) if f.endswith(".png")}
    for n in THEME:
        open(f"{out}/hero-{n}.svg", "w").write(hero(n, S) + "\n")
        open(f"{out}/pipeline-{n}.svg", "w").write(pipeline(n) + "\n")
        open(f"{out}/footer-{n}.svg", "w").write(footer(n, S) + "\n")
    for i, c in enumerate(CARDS):
        open(f"{out}/card-{c[0]}.svg", "w").write(card(*c, i) + "\n")
