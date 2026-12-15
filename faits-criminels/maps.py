"""Cartes de France (16:9, 3840x2160) pour les vidéos « Un fait criminel dans ta région ».

Usage : python3 maps.py <regions.geojson> <dossier> "<nom de région>" "<LIGNE 1|LIGNE 2>" <lat> <lon> "<LIEU>"
Produit carte_region.png (région en rouge + épingle) et carte_fin.png (toutes les régions, question finale).
"""
import json, math, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 3840, 2160
BAND = int(H * 9 / 16)          # largeur de la bande verticale visible (1215 px)
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
RED = (200, 30, 40)


def project(lon, lat):
    k = math.cos(math.radians(46.5))
    return lon * k, -lat


def polys(feature):
    g = feature["geometry"]
    rings = g["coordinates"] if g["type"] == "Polygon" else [p for poly in g["coordinates"] for p in poly]
    return [[project(*pt[:2]) for pt in ring] for ring in rings]


def background():
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - W / 2) / (W * 0.35)) ** 2 + ((y - H / 2) / (H * 0.6)) ** 2)
    v = np.clip(1 - d * 0.55, 0, 1)
    img = np.zeros((H, W, 3), np.uint8)
    img[..., 0] = (14 + 18 * v).astype(np.uint8)
    img[..., 1] = (14 + 16 * v).astype(np.uint8)
    img[..., 2] = (18 + 22 * v).astype(np.uint8)
    noise = np.random.default_rng(1).integers(0, 10, (H, W, 1), dtype=np.uint8)
    return cv2.add(img, np.repeat(noise, 3, axis=2))


def draw_text(img, lines, y, size, color, glow=None):
    pil = Image.fromarray(img)
    d = ImageDraw.Draw(pil)
    f = ImageFont.truetype(FONT, size)
    for line in lines:
        w = d.textlength(line, font=f)
        while w > BAND * 0.9:
            size = int(size * 0.94); f = ImageFont.truetype(FONT, size); w = d.textlength(line, font=f)
        d.text(((W - w) / 2 + 6, y + 6), line, font=f, fill=(0, 0, 0))
        d.text(((W - w) / 2, y), line, font=f, fill=color)
        y += int(size * 1.15)
    return np.array(pil)


def main():
    geo, out, region, title, lat, lon, place = sys.argv[1:8]
    lat, lon = float(lat), float(lon)
    feats = json.load(open(geo))["features"]
    pts = [p for f in feats for r in polys(f) for p in r]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    box = BAND * 0.86
    s = box / max(max(xs) - min(xs), max(ys) - min(ys))
    ox = W / 2 - (min(xs) + max(xs)) / 2 * s
    oy = H * 0.58 - (min(ys) + max(ys)) / 2 * s

    def px(p):
        return [int(round(p[0] * s + ox)), int(round(p[1] * s + oy))]

    for mode in ["region", "fin"]:
        img = background()
        shadow = np.zeros((H, W), np.uint8)
        for f in feats:
            for r in polys(f):
                cv2.fillPoly(shadow, [np.array([px(p) for p in r])], 255, cv2.LINE_AA)
        shadow = cv2.GaussianBlur(shadow, (0, 0), 25)
        img = (img * (1 - shadow[..., None] / 255 * 0.6)).astype(np.uint8)
        palette = [(30, 28, 110), (36, 34, 128), (26, 24, 96), (40, 38, 140)]
        for i, f in enumerate(feats):
            hit = f["properties"]["nom"] == region
            if mode == "region":
                col = RED[::-1] if hit else (58, 54, 52)
            else:
                col = palette[i % 4]
            for r in polys(f):
                cv2.fillPoly(img, [np.array([px(p) for p in r])], col, cv2.LINE_AA)
        for f in feats:
            for r in polys(f):
                cv2.polylines(img, [np.array([px(p) for p in r])], True, (200, 200, 205), 3, cv2.LINE_AA)
        if mode == "region":
            for f in feats:
                if f["properties"]["nom"] == region:
                    for r in polys(f):
                        cv2.polylines(img, [np.array([px(p) for p in r])], True, (90, 120, 255), 7, cv2.LINE_AA)
            cx, cy = px(project(lon, lat))
            cv2.circle(img, (cx, cy), 34, (255, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(img, (cx, cy), 20, RED[::-1], -1, cv2.LINE_AA)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = draw_text(img, ["UN FAIT CRIMINEL", "DANS TA RÉGION"], int(H * 0.04), 110, (235, 235, 235))
            img = draw_text(img, title.split("|"), int(H * 0.17), 120, (230, 45, 55))
            pil = Image.fromarray(img); d = ImageDraw.Draw(pil); fnt = ImageFont.truetype(FONT, 64)
            d.text((cx + 50, cy - 40), place, font=fnt, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
            img = np.array(pil)
            Image.fromarray(img).save(f"{out}/carte_region.png")
        else:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = draw_text(img, ["ET TOI,", "TU VIENS D'OÙ ?"], int(H * 0.06), 140, (235, 235, 235))
            Image.fromarray(img).save(f"{out}/carte_fin.png")


main()
