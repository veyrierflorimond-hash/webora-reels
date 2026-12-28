"""Couverture Histoires Oubliées 1080x1920, au modèle validé par Florimond (28/12/2026, couverture « L'enfant sauvage de l'Aveyron »).

Usage : python3 couverture.py <image 16:9> <centre_x 0-1> "<LIGNE 1|LIGNE 2|LIGNE 3>" <sortie.jpg> [y_badge]
- Pastille jaune arrondie « HISTOIRE VRAIE » (texte noir) au centre, un peu sous le milieu de l'image.
- Dessous, le titre en MAJUSCULES, très gras, centré, contour noir épais : lignes blanches, DERNIÈRE ligne en jaune.
- Pas de bandeau ni de dégradé visible : l'illustration reste pleine. Le texte ne cache jamais un visage
  (changer y_badge ou le recadrage si besoin). Taille du titre FIXE : toutes les couvertures doivent être pareilles.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1080, 1920
YELLOW = (255, 214, 64)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "polices", "Poppins-ExtraBold.ttf")

src, cx, title, out = sys.argv[1:5]
lines = [l.strip() for l in title.split("|") if l.strip()]
# Mesures relevées sur les couvertures déjà publiées sur Instagram (Pape Formose, Phineas Gage, Mary Celeste…) :
# titre en taille fixe 116 (hauteur des capitales ~82 px), interligne 138 px, pastille 74 px de haut,
# 155 px entre le haut de la pastille et le haut des capitales. Le bloc est centré vers y = 1240 :
# pastille à y = 1060 pour 2 lignes, 990 pour 3 lignes.
SIZE, PITCH, MAXW = 116, 138, 960
yb = int(sys.argv[5]) if len(sys.argv) > 5 else 1060 - (len(lines) - 2) * 69
im = Image.open(src).convert("RGB")
iw, ih = im.size
cw = ih * 9 / 16
x0 = min(max(float(cx) * iw - cw / 2, 0), iw - cw)
im = im.crop((int(x0), 0, int(x0 + cw), ih)).resize((W, H), Image.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
im = ImageEnhance.Contrast(im).enhance(1.05)
d = ImageDraw.Draw(im)

# Pastille « HISTOIRE VRAIE »
fb = ImageFont.truetype(FONT, 44)
badge = "HISTOIRE VRAIE"
bw = d.textlength(badge, font=fb)
d.rounded_rectangle(((W - bw) / 2 - 36, yb, (W + bw) / 2 + 36, yb + 74), radius=37, fill=YELLOW)
d.text((W / 2, yb + 37), badge, font=fb, fill=(25, 25, 25), anchor="mm")

# Titre : taille fixe (identique sur toutes les couvertures) ; réduite seulement si une ligne dépasse MAXW
size = SIZE
while max(d.textlength(l, font=ImageFont.truetype(FONT, size)) for l in lines) > MAXW and size > 70:
    size -= 2
f = ImageFont.truetype(FONT, size)
y = yb + 155 + int(size * 0.71)
for i, l in enumerate(lines):
    col = YELLOW if i == len(lines) - 1 else (255, 255, 255)
    d.text((W / 2, y), l, font=f, fill=col, anchor="ms", stroke_width=9, stroke_fill=(0, 0, 0))
    y += PITCH
im.save(out, quality=93)
print(out, size)
