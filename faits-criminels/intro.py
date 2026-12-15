"""Intro animée « Un fait criminel dans ta région » (1080x1920, 30 i/s), images JPG numérotées.

Usage : python3 intro.py <regions.geojson> <dossier_sortie> <durée_s> "<Nom de région (geojson)>" "<TITRE RÉGION>"
        "<Lieu1:lat:lon,Lieu2:lat:lon,...>" "<LIEU PRINCIPAL:lat:lon>"
Déroulé : titre + carte rouge, des régions s'allument au hasard (roulette), arrêt sur la région,
puis zoom sur la région avec ses villes et le lieu de l'affaire.
"""
import json, math, os, sys, random
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "polices", "oswald-latin-700-normal.woff")
RED_BRIGHT = (225, 40, 45)
BASE = (92, 26, 28)
EDGE = (215, 120, 120)


def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def project(lon, lat):
    return lon * math.cos(math.radians(46.5)), -lat


def rings(f):
    g = f["geometry"]
    rs = g["coordinates"] if g["type"] == "Polygon" else [p for poly in g["coordinates"] for p in poly]
    return [np.array([project(*pt[:2]) for pt in r]) for r in rs]


def background():
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - W / 2) / (W * 0.7)) ** 2 + ((y - H * 0.55) / (H * 0.55)) ** 2)
    v = np.clip(1 - d, 0, 1) ** 1.3
    img = np.zeros((H, W, 3), np.float32)
    img[..., 2] = 18 + 70 * v; img[..., 1] = 6 + 10 * v; img[..., 0] = 8 + 12 * v
    noise = np.random.default_rng(3).normal(0, 4, (H, W, 1))
    return np.clip(img + noise, 0, 255).astype(np.uint8)


def text_center(draw, y, txt, size, fill):
    f = ImageFont.truetype(FONT, size)
    while draw.textlength(txt, font=f) > W * 0.92:
        size -= 4; f = ImageFont.truetype(FONT, size)
    w = draw.textlength(txt, font=f)
    draw.text(((W - w) / 2, y), txt, font=f, fill=fill, stroke_width=6, stroke_fill=(0, 0, 0))
    return size


def main():
    geo, out, dur, region, title, places, main_place = sys.argv[1:8]
    dur = float(dur)
    os.makedirs(out, exist_ok=True)
    feats = json.load(open(geo))["features"]
    R = {f["properties"]["nom"]: rings(f) for f in feats}
    names = list(R)
    allpts = np.concatenate([r for rs in R.values() for r in rs])
    tgt = np.concatenate(R[region])
    places = [(p.split(":")[0], float(p.split(":")[1]), float(p.split(":")[2])) for p in places.split(",") if p]
    mp = main_place.split(":"); mp = (mp[0], float(mp[1]), float(mp[2]))

    def fit(pts, box_w, box_h, cy):
        mn, mx = pts.min(0), pts.max(0)
        s = min(box_w / (mx[0] - mn[0]), box_h / (mx[1] - mn[1]))
        c = (mn + mx) / 2
        return s, np.array([W / 2, cy]) - c * s

    s0, o0 = fit(allpts, W * 0.86, H * 0.50, H * 0.56)
    s1, o1 = fit(tgt, W * 0.84, H * 0.46, H * 0.57)
    bg = background()
    rnd = random.Random(7)
    # roulette : instants où l'on change de régions allumées (de plus en plus lent)
    T_ROUL, T_LAND, T_ZOOM = 0.35, min(2.1, dur * 0.45), min(2.7, dur * 0.58)
    steps, t = [], T_ROUL
    gap = 0.11
    while t < T_LAND:
        steps.append((t, rnd.sample([n for n in names if n != region], 2)))
        t += gap; gap *= 1.12
    n_frames = int(round(dur * FPS))
    for i in range(n_frames):
        t = i / FPS
        z = ease((t - T_ZOOM) / 0.9)
        s = s0 + (s1 - s0) * z; o = o0 + (o1 - o0) * z
        lit = set()
        if T_ROUL <= t < T_LAND:
            lit = set(next(n for (tt, n) in reversed(steps) if tt <= t))
        img = bg.copy()
        layer = img.copy()
        for n in names:
            if n == region and t >= T_LAND:
                col = RED_BRIGHT
            elif n in lit:
                col = RED_BRIGHT
            else:
                dim = 1 - 0.55 * z if n != region else 1
                col = tuple(int(c * dim) for c in BASE)
            for r in R[n]:
                cv2.fillPoly(layer, [np.round(r * s + o).astype(np.int32)], col[::-1], cv2.LINE_AA)
        img = layer
        for n in names:
            for r in R[n]:
                a = 1 - 0.6 * z if n != region else 1
                ec = tuple(int(c * a) for c in EDGE)
                cv2.polylines(img, [np.round(r * s + o).astype(np.int32)], True, ec[::-1], 2, cv2.LINE_AA)
        if t >= T_LAND:
            glow = np.zeros((H, W), np.uint8)
            for r in R[region]:
                cv2.polylines(glow, [np.round(r * s + o).astype(np.int32)], True, 255, 10, cv2.LINE_AA)
            glow = cv2.GaussianBlur(glow, (0, 0), 9)
            img = cv2.add(img, cv2.merge([glow // 6, glow // 6, glow // 2]))
            for r in R[region]:
                cv2.polylines(img, [np.round(r * s + o).astype(np.int32)], True, (235, 235, 255), 4, cv2.LINE_AA)
        pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        d = ImageDraw.Draw(pil)
        if t < T_ZOOM + 0.2:
            text_center(d, 120, "UN FAIT CRIMINEL", 150, (240, 240, 240))
            text_center(d, 300, "DANS TA RÉGION", 150, RED_BRIGHT)
        else:
            a = ease((t - T_ZOOM - 0.2) / 0.3)
            lines = title.split("|")
            y = 120
            for k, ln in enumerate(lines):
                text_center(d, y, ln, 150, (240, 240, 240) if k == 0 else RED_BRIGHT)
                y += 180
        if z > 0.6:
            a = ease((z - 0.6) / 0.4)
            fs = ImageFont.truetype(FONT, 56)
            for (nm, la, lo) in places:
                x, y = np.array(project(lo, la)) * s + o
                d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 255, 255))
                d.text((x + 16, y - 30), nm.upper(), font=fs, fill=(240, 240, 240), stroke_width=4, stroke_fill=(0, 0, 0))
            x, y = np.array(project(mp[2], mp[1])) * s + o
            pulse = 1 + 0.25 * math.sin(t * 8)
            rr = 34 * pulse
            d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 255, 255), width=5)
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 255, 255))
            fb = ImageFont.truetype(FONT, 88)
            d.text((x - d.textlength(mp[0], font=fb) / 2, y + 40), mp[0], font=fb, fill=(255, 255, 255),
                   stroke_width=6, stroke_fill=(0, 0, 0))
        pil.save(f"{out}/{i:04d}.jpg", quality=90)
    print(n_frames, "images")


main()
