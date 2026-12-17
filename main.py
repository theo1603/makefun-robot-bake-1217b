#!/usr/bin/env python3
"""A tiny flour-dusted robot proudly holding a hilariously lopsided sourdough.

Deterministic Pillow illustration, drawn at 2x and downscaled to 1024x1024.
Writes /output/entry.png (falls back to ./entry.png if /output is absent).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = H = 1024 * S
rng = random.Random(1217)  # fixed seed: identical output every run


def C(hexstr, a=255):
    h = hexstr.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)


def rr(d, box, rad, **kw):
    d.rounded_rectangle(box, radius=rad, **kw)


def thick_line(d, pts, width, fill):
    d.line(pts, fill=fill, width=width, joint="curve")
    r = width // 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def blob_points(cx, cy, rx, ry, wobbles, n=90):
    """Closed blob; wobbles = list of (harmonic, amplitude, phase)."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        k = 1.0 + sum(a * math.sin(h * t + p) for h, a, p in wobbles)
        pts.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    return pts


def soft_shadow(base, box, alpha=90, blur=28):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse(box, fill=(70, 35, 15, alpha))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))


def flour_splat(d, cx, cy, r, alpha=235):
    for _ in range(14):
        a = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(0, r)
        rr_ = rng.uniform(r * 0.18, r * 0.5)
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a) * 0.75
        d.ellipse([x - rr_, y - rr_ * 0.7, x + rr_, y + rr_ * 0.7],
                  fill=(255, 252, 244, alpha))


def draw_loaf():
    """The star: a huge, hilariously lopsided sourdough on its own layer."""
    lw, lh = 1500, 980
    loaf = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(loaf)
    # lopsided silhouette: giant bulge left, droopy point right, sagging base
    pts = []
    for i in range(120):
        t = 2 * math.pi * i / 120
        x = math.cos(t)
        y = math.sin(t)
        rx = 640 if x < 0 else 560
        ry = 400 if y < 0 else 330
        bulge = 1 + 0.16 * math.exp(-((t - math.pi) ** 2) / 0.7)      # left hump
        droop = 1 + 0.10 * math.exp(-((t - 0.5) ** 2) / 0.35)        # right sag
        pts.append((lw / 2 + rx * x * bulge, lh / 2 + ry * y * droop
                    + (60 * x if y > 0 else 0)))                      # tilted base
    d.polygon(pts, fill=C("#c97e35"))
    # toasted gradient: clip vertical bands inside silhouette
    grad = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for yy in range(lh):
        gd.line([(0, yy), (lw, yy)], fill=lerp(C("#e8a856"), C("#9c551f"), yy / lh))
    mask = Image.new("L", (lw, lh), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    loaf.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(loaf)
    # pale floury crown
    crown = blob_points(lw / 2 - 90, lh / 2 - 190, 470, 190,
                        [(3, 0.06, 1.0), (5, 0.04, 0.0)])
    d.polygon(crown, fill=C("#eec27e", 200))
    # the great scoring slash, opening like a grin, plus two small cuts
    for (x0, y0, x1, y1, wdt) in [(330, 470, 1010, 300, 92),
                                  (430, 610, 820, 520, 46),
                                  (880, 560, 1170, 470, 40)]:
        thick_line(d, [(x0, y0 + 14), ((x0 + x1) / 2, (y0 + y1) / 2 + 26), (x1, y1 + 14)],
                   wdt, C("#8a4a1a"))
        thick_line(d, [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + 12), (x1, y1)],
                   wdt - 26, C("#f6dcab"))
    # crusty ear flap curling off the top-left
    ear = blob_points(360, 300, 150, 68, [(2, 0.18, 0.6), (4, 0.08, 0.0)])
    d.polygon(ear, fill=C("#a85f22"))
    d.polygon(blob_points(368, 290, 122, 50, [(2, 0.15, 0.6)]), fill=C("#d98f3e"))
    thick_line(d, [(285, 318), (440, 282)], 20, C("#f0cd8e"))
    # a hopeful little bubble bump on the right cheek
    d.ellipse([1140, 460, 1270, 585], fill=C("#cf8438"))
    d.ellipse([1168, 478, 1242, 548], fill=C("#e3a354"))
    # flour dusting + toasted speckles
    for _ in range(260):
        x = rng.gauss(lw / 2 - 60, 330)
        y = rng.gauss(lh / 2 - 130, 200)
        if 60 < x < lw - 60 and 60 < y < lh - 60:
            r = rng.uniform(3, 13)
            col = (255, 246, 226, rng.randint(70, 190)) if rng.random() < 0.7 \
                else (120, 64, 20, rng.randint(50, 130))
            d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=col)
    # warm bottom shade
    shade = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    ImageDraw.Draw(shade).ellipse([120, lh - 330, lw - 120, lh + 160],
                                  fill=(90, 42, 8, 110))
    shade.putalpha(shade.split()[3].point(lambda v: v))
    loaf.alpha_composite(Image.composite(
        shade.filter(ImageFilter.GaussianBlur(40)),
        Image.new("RGBA", (lw, lh), (0, 0, 0, 0)), mask))
    return loaf.rotate(7, resample=Image.BICUBIC, expand=True)


def main():
    img = Image.new("RGBA", (W, H), C("#f6cf9e"))
    d = ImageDraw.Draw(img)

    # ---- warm kitchen wall: vertical gradient + faint tiles ----
    for yy in range(H):
        d.line([(0, yy), (W, yy)],
               fill=lerp(C("#f9dcb2"), C("#eda96f"), yy / H))
    for gx in range(0, W + 1, 256):
        d.line([(gx, 0), (gx, 1560)], fill=C("#ffffff", 36), width=5)
    for gy in range(0, 1561, 256):
        d.line([(0, gy), (W, gy)], fill=C("#ffffff", 36), width=5)

    # big soft halo arch behind the hero (spotlight staging)
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([W // 2 - 800, 60, W // 2 + 800, 1660], fill=C("#fff3d9", 215))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.ellipse([W // 2 - 800, 60, W // 2 + 800, 1660], outline=C("#e0a05c", 160), width=10)

    # little shelf with jars, upper corners (kept quiet)
    for sx, flip in [(70, 1), (W - 70, -1)]:
        d.rectangle([min(sx, sx + flip * 330), 470, max(sx, sx + flip * 330), 502],
                    fill=C("#9c5a2e"))
        for i, (jw, jh, col) in enumerate([(86, 150, "#b7d3c5"), (70, 112, "#e8b4a0"),
                                           (92, 176, "#f2d492")]):
            jx = sx + flip * (40 + i * 108)
            rr(d, [min(jx, jx + flip * jw), 470 - jh, max(jx, jx + flip * jw), 470],
               18, fill=C(col), outline=C("#8a5a34"), width=5)
            d.rectangle([min(jx, jx + flip * jw) + 6, 470 - jh - 22,
                         max(jx, jx + flip * jw) - 6, 470 - jh + 4], fill=C("#8a5a34"))

    # ---- wooden counter ----
    for yy in range(1560, H):
        d.line([(0, yy), (W, yy)],
               fill=lerp(C("#b5713d"), C("#7e4a22"), (yy - 1560) / (H - 1560)))
    d.rectangle([0, 1560, W, 1596], fill=C("#cf8a4e"))
    for gy in (1720, 1880):
        d.line([(0, gy), (W, gy)], fill=C("#6e3f1c", 120), width=6)
    for _ in range(46):  # flour scattered on the counter
        x, y = rng.uniform(60, W - 60), rng.uniform(1600, 1990)
        r = rng.uniform(6, 30)
        d.ellipse([x - r, y - r * 0.32, x + r, y + r * 0.32],
                  fill=(255, 250, 238, rng.randint(60, 170)))

    soft_shadow(img, [W // 2 - 470, 1640, W // 2 + 470, 1780], alpha=105, blur=34)
    d = ImageDraw.Draw(img)

    cx = W // 2

    # ---- arms raised high (behind head, in front of halo) ----
    for side in (-1, 1):
        shoulder = (cx + side * 300, 1420)
        elbow = (cx + side * 520, 1120)
        hand = (cx + side * 470, 800)
        thick_line(d, [shoulder, elbow, hand], 96, C("#5f8f8a"))
        thick_line(d, [shoulder, elbow, hand], 62, C("#7fb3ac"))
        d.ellipse([elbow[0] - 58, elbow[1] - 58, elbow[0] + 58, elbow[1] + 58],
                  fill=C("#4d7a75"))

    # ---- body: tiny teal torso, apron, stubby legs ----
    for side in (-1, 1):  # feet planted proudly apart
        thick_line(d, [(cx + side * 140, 1600), (cx + side * 270, 1700)], 84, C("#4d7a75"))
        rr(d, [cx + side * 270 - 110, 1686, cx + side * 270 + 110, 1766], 38,
           fill=C("#c9503c"), outline=C("#93392b"), width=6)
    body = blob_points(cx, 1490, 330, 270, [(2, 0.05, 1.57)])
    d.polygon(body, fill=C("#6fa8a1"), outline=C("#4d7a75"))
    # apron
    apron = [(cx - 215, 1330), (cx + 215, 1330), (cx + 265, 1680), (cx - 265, 1680)]
    d.polygon(apron, fill=C("#fff7ea"))
    d.line(apron + [apron[0]], fill=C("#d8c3a5"), width=7, joint="curve")
    rr(d, [cx - 105, 1500, cx + 105, 1645], 26, outline=C("#d8c3a5"), width=7)
    flour_splat(d, cx - 90, 1430, 95)          # flour all over the apron
    flour_splat(d, cx + 130, 1560, 70)
    for hx_ in (-34, 34):
        d.ellipse([cx + hx_ - 36, 1548, cx + hx_ + 36, 1620], fill=C("#d96a57"))
    d.polygon([(cx - 66, 1596), (cx + 66, 1596), (cx, 1686)], fill=C("#d96a57"))

    # ---- head ----
    hx0, hy0, hx1, hy1 = cx - 380, 830, cx + 380, 1420
    for side in (-1, 1):  # ear knobs
        d.ellipse([cx + side * 380 - 62, 1080, cx + side * 380 + 62, 1204],
                  fill=C("#e8a13c"), outline=C("#b97a24"), width=6)
        d.ellipse([cx + side * 380 - 26, 1116, cx + side * 380 + 26, 1168],
                  fill=C("#b97a24"))
    rr(d, [hx0, hy0, hx1, hy1], 210, fill=C("#fdf3e0"), outline=C("#d9b98c"), width=8)
    # face screen
    rr(d, [cx - 310, 920, cx + 310, 1330], 170, fill=C("#33424e"))
    # eyes: huge, glossy, gazing up at the loaf in wonder
    for side in (-1, 1):
        ex = cx + side * 150
        d.ellipse([ex - 88, 1005, ex + 88, 1195], fill=C("#ffffff"))
        d.ellipse([ex - 52, 992, ex + 52, 1116], fill=C("#2b2118"))   # pupil up
        d.ellipse([ex - 34, 1006, ex + 6, 1046], fill=C("#ffffff"))
        d.ellipse([ex + 12, 1062, ex + 38, 1088], fill=C("#ffffff", 220))
        # raised happy brow
        d.arc([ex - 95, 905, ex + 95, 1010], start=200, end=340,
              fill=C("#ffd9a0"), width=20)
    # rosy cheeks (one flour-dusted)
    for side in (-1, 1):
        d.ellipse([cx + side * 235 - 72, 1148, cx + side * 235 + 72, 1232],
                  fill=C("#f2a18e", 200))
    # open, delighted smile with a little tongue
    d.pieslice([cx - 105, 1108, cx + 105, 1298], start=15, end=165, fill=C("#7c3a2d"))
    d.pieslice([cx - 62, 1178, cx + 62, 1290], start=20, end=160, fill=C("#ef8f7d"))
    d.arc([cx - 105, 1108, cx + 105, 1298], start=15, end=165,
          fill=C("#ffd9a0"), width=10)
    # flour splats on forehead + cheek: he has been WORKING
    flour_splat(d, cx - 235, 905, 105)
    flour_splat(d, cx + 268, 1215, 78)
    flour_splat(d, cx + 60, 862, 62)

    # ---- THE LOAF, held overhead like a trophy ----
    soft_shadow(img, [cx - 620, 700, cx + 620, 900], alpha=55, blur=46)
    loaf = draw_loaf()
    img.alpha_composite(loaf, (cx - loaf.width // 2 + 40, 6))
    d = ImageDraw.Draw(img)

    # chef hat, squished and tilting under the loaf's glory
    hat = Image.new("RGBA", (760, 520), (0, 0, 0, 0))
    hd2 = ImageDraw.Draw(hat)
    for (px, py, pr) in [(210, 250, 150), (380, 180, 185), (550, 250, 150),
                         (300, 300, 150), (465, 300, 150)]:
        hd2.ellipse([px - pr, py - pr, px + pr, py + pr], fill=C("#fffdf6"))
    rr(hd2, [150, 330, 610, 470], 46, fill=C("#fffdf6"), outline=C("#e3d3b8"), width=7)
    flour_splat(hd2, 380, 210, 90)
    hat = hat.rotate(-24, resample=Image.BICUBIC, expand=True)
    hat = hat.resize((int(hat.width * 0.62), int(hat.height * 0.62)), Image.LANCZOS)
    img.alpha_composite(hat, (cx - 795, 565))
    d = ImageDraw.Draw(img)


    # oven mitts gripping the loaf's underside
    for side in (-1, 1):
        mx, my = cx + side * 470, 800
        d.ellipse([mx - 105, my - 95, mx + 105, my + 105], fill=C("#c9503c"),
                  outline=C("#93392b"), width=7)
        d.ellipse([mx + side * 55 - 52, my - 88, mx + side * 55 + 52, my + 8],
                  fill=C("#c9503c"), outline=C("#93392b"), width=7)  # thumb
        for i in range(3):
            d.arc([mx - 80 + i * 8, my - 60 + i * 34, mx + 80 - i * 8, my + 40 + i * 34],
                  start=20, end=160, fill=C("#93392b", 160), width=8)
        flour_splat(d, mx - side * 30, my + 20, 55)

    # steam curls of fresh-bread triumph
    for sx, phase in [(cx - 380, 0.0), (cx + 30, 1.6), (cx + 430, 3.1)]:
        pts = []
        for i in range(41):
            t = i / 40
            pts.append((sx + 52 * math.sin(phase + t * 5.2), 300 - t * 240))
        thick_line(d, pts, 30, C("#ffffff", 165))

    # ---- props: tipped flour sack (left), rolling pin + bowl (right) ----
    sack = [(120, 1760), (150, 1520), (330, 1470), (430, 1560), (420, 1760)]
    d.polygon(sack, fill=C("#e6d3ae"), outline=C("#b99b6b"))
    d.line(sack + [sack[0]], fill=C("#b99b6b"), width=7, joint="curve")
    rr(d, [185, 1585, 375, 1690], 20, outline=C("#b99b6b"), width=6)
    d.ellipse([215, 1490, 400, 1560], fill=C("#fffaf0"))       # flour heaped on top
    d.ellipse([215, 1608, 345, 1678], fill=C("#c97e35"))
    thick_line(d, [(245, 1648), (315, 1628)], 13, C("#f6dcab"))
    flour_splat(d, 470, 1745, 110)                              # spill
    # rolling pin
    thick_line(d, [(1560, 1725), (1900, 1665)], 92, C("#d9a566"))
    thick_line(d, [(1470, 1742), (1560, 1725)], 44, C("#a96f38"))
    thick_line(d, [(1900, 1665), (1990, 1648)], 44, C("#a96f38"))
    flour_splat(d, 1740, 1685, 60)
    # mixing bowl with dough ball, far right
    d.pieslice([1660, 1310, 1980, 1630], start=0, end=180, fill=C("#7fb3ac"),
               outline=C("#4d7a75"))
    d.ellipse([1660, 1422, 1980, 1518], fill=C("#a8ccc6"), outline=C("#4d7a75"), width=6)
    d.ellipse([1745, 1330, 1895, 1465], fill=C("#f3dfba"))      # next dough, waiting
    flour_splat(d, 1820, 1390, 55)

    # airborne flour puffs + sparkle of pride
    for _ in range(90):
        x, y = rng.uniform(120, W - 120), rng.uniform(200, 1500)
        r = rng.uniform(3, 10)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 252, 244, rng.randint(60, 150)))
    for (sx, sy, sr) in [(330, 640, 46), (1720, 560, 56), (1620, 980, 38), (400, 1080, 34)]:
        d.polygon([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28), (sx + sr, sy),
                   (sx + sr * 0.28, sy + sr * 0.28), (sx, sy + sr),
                   (sx - sr * 0.28, sy + sr * 0.28), (sx - sr, sy),
                   (sx - sr * 0.28, sy - sr * 0.28)], fill=C("#ffcf6e"))

    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    path = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    out.save(path, optimize=True)
    print(f"wrote {path} {out.size}")


if __name__ == "__main__":
    main()
