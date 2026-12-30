#!/usr/bin/env python3
"""Draw the dvlprlife-holiday wallpapers: Santa hats and snow on the dvlprlife wallpapers.

Usage: tools/make-holiday-wallpapers.py [output-dir]
The default output is dvlprlife-holiday/backgrounds. Needs ImageMagick and rsvg-convert.
"""
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "dvlprlife/backgrounds"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "dvlprlife-holiday/backgrounds"
W, H = 2880, 1920
RED, DRED, FUR, SHADE, INK = "#d42f36", "#9c1c27", "#f5f3ee", "#cfd6e2", "#050505"
ACCENT, SNOW = "#f0524f", "#e8f0fa"


def render(svg, src, dst, blur):
    """Draw the SVG on top of a dvlprlife wallpaper."""
    with tempfile.TemporaryDirectory() as tmp:
        overlay = Path(tmp) / "overlay.png"
        doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{svg}</svg>'
        subprocess.run(["rsvg-convert", "-o", str(overlay)], input=doc.encode(), check=True)
        subprocess.run(["magick", str(SRC / src), "(", str(overlay), "-blur", blur, ")",
                        "-composite", "-strip", str(OUT / dst)], check=True)
    print(OUT / dst)


# --- Avatar with the drawn hat

def snow(seed, n, avoid):
    r = random.Random(seed)
    out = []
    while len(out) < n:
        x, y = r.uniform(0, W), r.uniform(0, H)
        if any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in avoid):
            continue
        rad = r.uniform(2, 4) if r.random() < .7 else r.uniform(4.5, 8)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad:.1f}" fill="{SNOW}" opacity="{r.uniform(.25, .7):.2f}"/>')
    return "".join(out)


def fluff(circles, scale):
    s = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 9 / scale:.1f}" fill="{INK}"/>' for x, y, r in circles)
    s += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{SHADE}"/>' for x, y, r in circles)
    s += "".join(f'<circle cx="{x - 3:.1f}" cy="{y - 9:.1f}" r="{r - 7:.1f}" fill="{FUR}"/>' for x, y, r in circles)
    return s


def curve(a, b, c, t):
    return tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * b[i] + t * t * c[i] for i in (0, 1))


def santa_hat(x, y, scale=1, shadow=False):
    """The hat at x, y. Outlines are divided by scale to match the avatar's line weight."""
    r = random.Random(4)
    band = []
    for i in range(13):
        bx, by = curve((186, 392), (430, 300), (674, 345), i / 12)
        band += [(bx, by - 20, 36 + r.uniform(-3, 4)), (bx + r.uniform(-6, 6), by + 20, 35 + r.uniform(-3, 4))]
    band += [(168, 392, 38), (692, 348, 38)]
    px, py = 806, 338
    pom = [(px, py, 44)] + [(px + 34 * math.cos(k * math.pi / 4.5), py + 34 * math.sin(k * math.pi / 4.5), 26) for k in range(9)]
    body = ("M146,385 C140,250 205,118 372,52 C520,-6 690,30 770,150 C812,212 832,262 830,318 "
            "L776,326 C764,276 738,232 704,204 C716,250 716,300 712,350 Z")
    under = ""
    if shadow:
        under = '<g opacity=".45">' + "".join(
            f'<circle cx="{cx:.1f}" cy="{cy + 30:.1f}" r="{cr + 4:.1f}" fill="#000"/>'
            for cx, cy, cr in band if 215 < cx < 650) + "</g>"
    return f'''<g transform="translate({x},{y}) scale({scale})">{under}
<defs><clipPath id="b"><path d="{body}"/></clipPath></defs>
<path d="{body}" fill="{RED}"/>
<g clip-path="url(#b)">
<path d="M704,204 C660,160 600,140 540,150 C620,165 680,230 690,360 L712,350 C716,300 716,250 704,204 Z" fill="{DRED}"/>
<path d="M830,330 C832,262 812,212 770,150 C800,230 800,280 790,330 Z" fill="{DRED}"/>
<path d="M120,400 C150,330 300,275 430,268 C560,262 660,280 720,300 L720,400 Z" fill="{DRED}" opacity=".75"/>
<path d="M205,235 C240,160 310,108 390,84" fill="none" stroke="#ee6a68" stroke-width="16" stroke-linecap="round" opacity=".8"/>
</g>
<path d="{body}" fill="none" stroke="{INK}" stroke-width="{10 / scale:.1f}" stroke-linejoin="round"/>
<path d="M704,204 C660,160 600,140 540,150" fill="none" stroke="{INK}" stroke-width="{8 / scale:.1f}" stroke-linecap="round"/>
<path d="M330,215 C350,170 385,135 430,115" fill="none" stroke="{INK}" stroke-width="{6 / scale:.1f}" stroke-linecap="round"/>
{fluff(band, scale)}{fluff(pom, scale)}</g>'''


def underline():
    """Candy-cane stripes over the teal line below the wordmark."""
    x, y, w, h = 1290, 1360, 301, 9
    stripes = "".join(f'<path d="M{i},{y + h} l{h},{-h} h14 l{-h},{h} Z" fill="{FUR}"/>' for i in range(x - 20, x + w + 20, 34))
    return (f'<defs><clipPath id="u"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>'
            f'<g clip-path="url(#u)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{ACCENT}"/>{stripes}</g>')


def avatar(hat, dst):
    render(snow(7, 260, [(1080, 400, 1920, 1390)]) + hat + underline(), "1-avatar.png", dst, "0x0.9")


# --- Pixel sunglasses: 64 px cells for the hat, 16 px cells for the snow

C = 64
HAT = """
......RRRRR.....
....RRRRRRRRR...
...RRRRRRRRDRR..
..RRRRRRRRRDDRR.
..RRRRRRRRRD.DRR
.RRRRRRRRRRD.WWW
.RRRRRRRRRRD.WWW
WWWWWWWWWWWW.SWS
SWWSWWSWWSWWS...""".strip("\n").split("\n")


def pixel_santa(dst):
    color = {"R": RED, "D": DRED, "W": FUR, "S": SHADE}
    r = random.Random(3)
    svg = ""
    n = 0
    while n < 90:
        x, y = r.randrange(W // 16) * 16, r.randrange(H // 16) * 16
        if 380 < x < 2260 and 60 < y < 1320:
            continue
        n += 1
        svg += f'<rect x="{x}" y="{y}" width="16" height="16" fill="{SNOW}" opacity="{r.uniform(.2, .6):.2f}"/>'
    for j, row in enumerate(HAT):
        for i, c in enumerate(row):
            if c != ".":
                svg += f'<rect x="{608 + (6 + i) * C}" y="{688 - (len(HAT) - j) * C}" width="{C}" height="{C}" fill="{color[c]}"/>'
    svg += f'<rect x="416" y="752" width="192" height="64" fill="{ACCENT}"/>'
    render(svg, "2-pixel-shades.png", dst, "0x0")


OUT.mkdir(parents=True, exist_ok=True)
avatar(santa_hat(1144, 367, scale=.7, shadow=True), "1-santa-over-cap.png")
pixel_santa("2-pixel-santa.png")
avatar(santa_hat(1040, 400), "3-santa-avatar.png")
