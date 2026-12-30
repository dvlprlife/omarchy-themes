#!/usr/bin/env python3
"""Draw the dvlprlife-new-year wallpapers: party hats and fireworks on the dvlprlife wallpapers.

Usage: tools/make-new-year-wallpapers.py [output-dir]
The default output is dvlprlife-new-year/backgrounds. Needs ImageMagick and rsvg-convert.
"""
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "dvlprlife/backgrounds"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "dvlprlife-new-year/backgrounds"
W, H = 2880, 1920
GOLD, DGOLD, LGOLD = "#f2c14e", "#b9832a", "#fbe3a1"
VIOLET, DVIOLET, LVIOLET = "#5a3fa0", "#3b2873", "#a78bfa"
CREAM, SHADE, INK, TEAL, ROSE = "#f7f1e3", "#dcc9a0", "#050505", "#1bc5bd", "#f07a9a"


def render(svg, src, dst):
    """Draw the SVG on top of a dvlprlife wallpaper."""
    with tempfile.TemporaryDirectory() as tmp:
        overlay = Path(tmp) / "overlay.png"
        doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{svg}</svg>'
        subprocess.run(["rsvg-convert", "-o", str(overlay)], input=doc.encode(), check=True)
        subprocess.run(["magick", str(SRC / src), str(overlay), "-composite", "-strip", str(OUT / dst)], check=True)
    print(OUT / dst)


# --- Avatar with the drawn hat

def burst(cx, cy, rad, n, outer, inner, seed, opacity):
    """One firework: two rings of streaks that droop, get brighter and end in a spark."""
    r = random.Random(seed)
    parts = []
    for ring, (size, count, color) in enumerate([(1, n, outer), (.6, int(n * .6), inner)]):
        for i in range(count):
            a = 2 * math.pi * (i + (.5 if ring else 0)) / count + r.uniform(-.05, .05)
            length = rad * size * r.uniform(.88, 1.06)

            def point(t):
                return cx + length * t * math.cos(a), cy + length * t * math.sin(a) + rad * .16 * t * t

            pts = [point(t / 12) for t in range(3, 13)]
            for j in range(9):
                (x0, y0), (x1, y1) = pts[j], pts[j + 1]
                parts.append(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{color}" stroke-width="{1.5 + rad / 300 * j * .55:.1f}" stroke-linecap="round" opacity="{.12 + .085 * j:.2f}"/>')
            x, y = pts[-1]
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3 + rad / 75:.1f}" fill="{CREAM}"/>')
            x, y = point(1.16)
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.5 + rad / 140:.1f}" fill="{color}" opacity=".7"/>')
    g = "".join(parts)
    return f'<g opacity="{opacity}"><g filter="url(#glow)" opacity=".8">{g}</g>{g}</g>'


def confetti(seed, n, avoid):
    r = random.Random(seed)
    out = []
    while len(out) < n:
        x, y = r.uniform(0, W), r.uniform(0, H)
        if any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in avoid):
            continue
        w, h = r.uniform(7, 13), r.uniform(12, 24)
        color = r.choice([GOLD, GOLD, LGOLD, LVIOLET, TEAL, ROSE, CREAM])
        out.append(f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{color}" opacity="{r.uniform(.35, .8):.2f}" transform="translate({x:.0f},{y:.0f}) rotate({r.uniform(0, 180):.0f}) skewX({r.uniform(-25, 25):.0f})"/>')
    return "".join(out)


def fluff(circles):
    s = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 9:.1f}" fill="{INK}"/>' for x, y, r in circles)
    s += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{SHADE}"/>' for x, y, r in circles)
    return s + "".join(f'<circle cx="{x - 2:.1f}" cy="{y - 5:.1f}" r="{r - 4:.1f}" fill="{CREAM}"/>' for x, y, r in circles)


def party_hat(x, y, angle):
    """The hat, with the middle of its base at x, y."""
    half, tall, sag = 138, 318, 34
    cone = f"M{-half},0 L-9,{-tall} Q0,{-tall - 10} 9,{-tall} L{half},0 Q0,{2 * sag} {-half},0 Z"
    stripes = "".join(f'<path d="M-220,{b} Q0,{b + 30} 220,{b - 120} l0,-44 Q0,{b - 14} -220,{b - 44} Z" fill="{VIOLET}"/>'
                      for b in range(120, -330, -92))
    r = random.Random(2)
    trim = []
    for i in range(15):
        t = i / 14
        trim.append((-half - 2 + (2 * half + 4) * t, 4 * sag * t * (1 - t) + r.uniform(-3, 3), 21 + r.uniform(-2, 3)))
    tips = []
    for k in range(16):
        a, length = 2 * math.pi * k / 16 + .1, 62 if k % 2 else 46
        tips.append((length * math.cos(a), -tall - 6 + length * math.sin(a)))

    def tinsel(width, color):
        return "".join(f'<path d="M0,{-tall - 6} L{tx:.1f},{ty:.1f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>' for tx, ty in tips)

    shadow = '<g opacity=".42">' + "".join(
        f'<circle cx="{cx:.1f}" cy="{cy + 20:.1f}" r="{cr + 3:.1f}" fill="#000"/>' for cx, cy, cr in trim[1:-1]) + "</g>"
    return f'''<g transform="translate({x},{y}) rotate({angle})">{shadow}
<clipPath id="c"><path d="{cone}"/></clipPath>
<path d="{cone}" fill="{GOLD}"/>
<g clip-path="url(#c)">{stripes}
<path d="M9,{-tall - 12} L{half + 10},10 L40,60 Q78,-60 0,{-tall - 12} Z" fill="#1a0f33" opacity=".28"/>
<path d="M-20,{-tall + 60} L{-half + 34},-34" stroke="#fff6d8" stroke-width="13" stroke-linecap="round" opacity=".6"/></g>
<path d="{cone}" fill="none" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>
{tinsel(25, INK)}{tinsel(10, GOLD)}<circle cx="0" cy="{-tall - 6}" r="25" fill="{LGOLD}"/>
{fluff(trim)}</g>'''


def underline():
    """Gold stripes over the teal line below the wordmark."""
    x, y, w, h = 1290, 1360, 301, 9
    stripes = "".join(f'<path d="M{i},{y + h} l{h},{-h} h14 l{-h},{h} Z" fill="{CREAM}"/>' for i in range(x - 20, x + w + 20, 34))
    return (f'<clipPath id="u"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
            f'<g clip-path="url(#u)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{GOLD}"/>{stripes}</g>')


def avatar(dst):
    glow = '<defs><filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter></defs>'
    fireworks = (burst(560, 560, 330, 34, GOLD, LGOLD, 1, .95) + burst(2330, 520, 350, 36, LVIOLET, ROSE, 2, .95)
                 + burst(2560, 1180, 190, 24, GOLD, LGOLD, 3, .7) + burst(330, 1240, 210, 26, TEAL, LVIOLET, 4, .7)
                 + burst(900, 290, 130, 18, ROSE, LGOLD, 5, .6) + burst(1920, 260, 120, 18, TEAL, CREAM, 6, .6))
    render(glow + fireworks + confetti(7, 120, [(1080, 150, 1840, 1420)]) + party_hat(1446, 592, -7) + underline(),
           "1-avatar.png", dst)


# --- Pixel sunglasses: 64 px cells for the hat, 32 px for its pom, 16 px for the sky

C = 64


def cell(x, y, color, size=C, opacity=1):
    return f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="{color}" opacity="{opacity:.2f}"/>'


def pixel_burst(cx, cy, n, outer, inner, opacity):
    """Eight arms, n cells long, with sparks between them."""
    out = ""
    for dx, dy in [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]:
        length = round(n * .72) if dx and dy else n
        for t in range(3, length + 1):
            if t != length - 1:
                color = CREAM if t == length else outer if t > length * .5 else inner
                out += cell(cx + dx * t * 16, cy + dy * t * 16, color, 16, opacity * (.35 + .65 * t / length))
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        for f, color in ((.62, inner), (.9, outer)):
            out += cell(cx + round(n * f * math.cos(a)) * 16, cy + round(n * f * math.sin(a)) * 16, color, 16, opacity * .8)
    return out


def pixel_confetti(seed, n, avoid):
    r = random.Random(seed)
    out = ""
    k = 0
    while k < n:
        x, y = r.randrange(W // 16) * 16, r.randrange(H // 16) * 16
        if any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in avoid):
            continue
        k += 1
        out += cell(x, y, r.choice([GOLD, LGOLD, LVIOLET, TEAL, ROSE, CREAM]), 16, r.uniform(.3, .7))
    return out


def pixel_party(dst):
    svg = (pixel_burst(304, 416, 15, GOLD, LGOLD, .95) + pixel_burst(2560, 448, 16, LVIOLET, ROSE, .95)
           + pixel_burst(2400, 1408, 11, GOLD, LGOLD, .7) + pixel_burst(480, 1440, 12, TEAL, LVIOLET, .7)
           + pixel_confetti(3, 80, [(380, 60, 2260, 1320)]))
    widths = [1, 3, 3, 5, 5, 7]
    for j, w in enumerate(widths):
        for i in range(-(w // 2), w // 2 + 1):
            edge = w > 3 and i == w // 2
            striped = (i + j) % 4 in (1, 2)
            color = (DVIOLET if edge else VIOLET) if striped else (DGOLD if edge else GOLD)
            svg += cell(1376 + i * C, 688 - (len(widths) + 1 - j) * C, color)
    for i in range(-4, 5):
        svg += cell(1376 + i * C, 688 - C, SHADE if i % 2 else CREAM)
    for j, row in enumerate(["G.G.G", ".GLG.", "GLWLG", ".GLG.", "G.G.G"]):
        for i, c in enumerate(row):
            if c != ".":
                svg += cell(1328 + i * 32, 176 + j * 32, {"G": GOLD, "L": LGOLD, "W": CREAM}[c], 32)
    svg += f'<rect x="416" y="752" width="192" height="64" fill="{GOLD}"/>'
    render(svg, "2-pixel-shades.png", dst)


OUT.mkdir(parents=True, exist_ok=True)
avatar("1-party-hat.png")
pixel_party("2-pixel-party.png")
