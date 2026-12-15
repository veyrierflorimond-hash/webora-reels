"""Couverture verticale 1080x1920 avec titre accrocheur (style des vidéos : Oswald, blanc + rouge).

Usage : python3 couverture.py <image 16:9> <centre_x 0-1> "<BADGE>" "<LIGNE BLANCHE>" "<LIGNE ROUGE>" "<sous-titre>" <sortie.jpg> [haut|bas]
"bas" : texte sous le sujet (quand un visage est en haut de l'image), "haut" par défaut. Ne jamais cacher un visage.
Le texte reste dans la zone centrale (visible dans la grille Instagram 4:5 et 1:1, au-dessus des boutons TikTok/Reels).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

W, H = 1080, 1920
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "polices", "oswald-latin-700-normal.woff")
RED = (228, 36, 44)

src, cx, badge, white, red, sub, out = sys.argv[1:8]
pos = sys.argv[8] if len(sys.argv) > 8 else "haut"
im = Image.open(src).convert("RGB")
iw, ih = im.size
cw = int(ih * 9 / 16)
x0 = int(min(max(float(cx) * iw - cw / 2, 0), iw - cw))
im = im.crop((x0, 0, x0 + cw, ih)).resize((W, H), Image.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
im = ImageEnhance.Contrast(im).enhance(1.12)
# Assombrir le haut et le bas pour la lisibilité, vignette
y = np.linspace(0, 1, H)[:, None]
if pos == "bas":
    shade = 1 - 0.35 * np.clip((0.2 - y) / 0.2, 0, 1) - 0.82 * np.clip((y - 0.5) / 0.3, 0, 1) ** 1.1
    shade = np.clip(shade, 0.12, 1)
else:
    shade = 1 - 0.78 * np.clip((0.55 - y) / 0.55, 0, 1) ** 1.2 - 0.6 * np.clip((y - 0.78) / 0.22, 0, 1)
xx = np.linspace(-1, 1, W)[None, :]
vig = 1 - 0.25 * np.abs(xx) ** 2
arr = (np.asarray(im).astype(np.float32) * (shade * vig)[..., None]).clip(0, 255).astype(np.uint8)
im = Image.fromarray(arr)
d = ImageDraw.Draw(im)


def fit(txt, size, maxw):
    f = ImageFont.truetype(FONT, size)
    while d.textlength(txt, font=f) > maxw:
        size -= 4; f = ImageFont.truetype(FONT, size)
    return f


yy = 330 if pos != "bas" else 1060
# Badge rouge
fb = ImageFont.truetype(FONT, 46)
bw = d.textlength(badge, font=fb)
d.rounded_rectangle(((W - bw) / 2 - 26, yy, (W + bw) / 2 + 26, yy + 76), radius=10, fill=RED)
d.text(((W - bw) / 2, yy + 6), badge, font=fb, fill=(255, 255, 255))
yy += 120
for txt, col, size in ((white, (255, 255, 255), 150), (red, RED, 170)):
    for line in txt.split("|"):
        f = fit(line, size, W * 0.9)
        w = d.textlength(line, font=f)
        d.text(((W - w) / 2, yy), line, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
        yy += int(f.size * 1.18)
if sub:
    f = fit(sub, 54, W * 0.85)
    w = d.textlength(sub, font=f)
    d.text(((W - w) / 2, yy + 10), sub, font=f, fill=(235, 235, 235), stroke_width=5, stroke_fill=(0, 0, 0))
im.save(out, quality=93)
print(out)
