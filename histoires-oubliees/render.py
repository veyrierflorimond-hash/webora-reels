"""Moteur de rendu Histoires Oubliées.

Usage : python3 render.py <dossier_video>
Le dossier contient scenes.json, les images (PNG/JPG 16:9) et un fichier audio par scène.
Produit <dossier_video>/video.mp4 (1080x1920, 30 i/s, voix + sous-titres) et affiche la durée.

scenes.json :
{
  "title": ["L'HOMME QUI A VENDU", "LA TOUR EIFFEL"],      # 2 lignes max, en haut pendant ~4 s
  "highlights": ["1925", "eiffel", "lustig"],              # mots en jaune (minuscules, sans ponctuation)
  "scenes": [
    {"image": "img1.png", "audio": "v01.mp3", "text": "Texte exact dit dans cette scène.",
     "cam": [[0, 0.66, 0.42, 0.95], [0.5, 0.66, 0.44, 0.88], [1, 0.30, 0.50, 0.90]]}
  ]
}
cam : liste de [moment (0 = début de la scène, 1 = fin), centre x, centre y, hauteur visible],
en fractions de l'image. Hauteur visible 1.0 = toute la hauteur ; plus petit = plus zoomé (min 0.55).
Sans "cam" : léger zoom avant centré.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
GAP = 0.25          # silence entre deux scènes
END_HOLD = 2.0      # carton de fin après la dernière phrase
ENDCARD = ["Abonne-toi :", "une histoire vraie", "chaque jour"]
FONT_DIR = "/usr/share/fonts/truetype/google-fonts/"
FONT = next((FONT_DIR + f for f in ["Poppins-ExtraBold.ttf", "Poppins-Bold.ttf"] if os.path.exists(FONT_DIR + f)),
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def speech_bounds(path, dur):
    """Début et fin de la parole dans un fichier (silences de bord ignorés)."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-38dB:d=0.12",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(l.split("silence_start: ")[1].split()[0]) for l in out.splitlines() if "silence_start:" in l]
    ends = [float(l.split("silence_end: ")[1].split()[0]) for l in out.splitlines() if "silence_end:" in l]
    a, b = 0.0, dur
    if starts and starts[0] < 0.05 and ends:
        a = ends[0]
    if starts and (len(ends) < len(starts) or ends[-1] > dur - 0.05) and starts[-1] > a:
        b = starts[-1]
    return a, b


def chunks_of(text):
    for p in ["!", "?", ":", ";"]:
        text = text.replace(" " + p, " " + p)
    words, chunks, cur = text.split(), [], []
    for w in words:
        cand = " ".join(cur + [w])
        sentence_end = cur and cur[-1].rstrip(" !?:;").endswith((".", "…")) or (cur and cur[-1][-1] in "!?")
        if cur and (len(cand) > 20 or len(cur) >= 4 or sentence_end):
            chunks.append(" ".join(cur)); cur = [w]
        else:
            cur.append(w)
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def main(folder):
    cfg = json.load(open(os.path.join(folder, "scenes.json"), encoding="utf-8"))
    hl = {h.lower() for h in cfg.get("highlights", [])}
    title = cfg.get("title", [])

    # Chronologie
    timeline, caps, t = [], [], 0.0
    n = len(cfg["scenes"])
    for i, sc in enumerate(cfg["scenes"]):
        ap = os.path.join(folder, sc["audio"])
        d = duration(ap)
        a, b = speech_bounds(ap, d)
        length = d + (END_HOLD if i == n - 1 else GAP)
        timeline.append(dict(sc, start=t, end=t + length, audio_dur=d))
        ch = chunks_of(sc["text"])
        total = sum(len(c) for c in ch) or 1
        ct = t + a
        for j, c in enumerate(ch):
            dd = (b - a) * len(c) / total
            end = ct + dd if j < len(ch) - 1 else t + min(b + 0.3, d + GAP)
            caps.append((ct, end, c))
            ct += dd
        t += length
    total_dur = t

    # Piste audio
    parts, inputs = [], []
    for i, sc in enumerate(timeline):
        inputs += ["-i", os.path.join(folder, sc["audio"])]
        pad = END_HOLD if i == n - 1 else GAP
        parts.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur={pad}[a{i}]")
    filt = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[out]"
    wav = os.path.join(folder, "voix.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", filt, "-map", "[out]",
                    "-c:a", "pcm_s16le", wav], check=True)

    imgs = {}
    for sc in timeline:
        if sc["image"] not in imgs:
            imgs[sc["image"]] = Image.open(os.path.join(folder, sc["image"])).convert("RGB")
    font_cap = ImageFont.truetype(FONT, 86)
    font_title = ImageFont.truetype(FONT, 72)
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig = np.clip(1.0 - 0.45 * np.clip(dist - 0.55, 0, None) ** 1.6, 0.55, 1.0)[..., None].astype(np.float32)

    def cam(sc, lt):
        keys = sc.get("cam") or [[0, 0.5, 0.5, 1.0], [1, 0.5, 0.45, 0.85]]
        L = sc["end"] - sc["start"]
        k = [(kk[0] * L, kk[1:]) for kk in keys]
        for i in range(len(k) - 1):
            (t0, a), (t1, b) = k[i], k[i + 1]
            if lt <= t1:
                e = ease((lt - t0) / (t1 - t0)) if t1 > t0 else 1
                return [a[j] + (b[j] - a[j]) * e for j in range(3)]
        return k[-1][1]

    def frame_image(img, cx, cy, zh):
        iw, ih = img.size
        zh = max(0.55, min(1.0, zh))
        ch = zh * ih; cw = ch * W / H
        x0 = min(max(cx * iw - cw / 2, 0), iw - cw)
        y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
        return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)

    def is_hl(w):
        k = w.lower().replace(" ", "").strip(".,!?:;…\"'«»()")
        return k in hl

    def draw_block(im, lines, alpha, y0=230):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(layer)
        y = y0
        for ln in lines:
            wd = dr.textlength(ln, font=font_title)
            dr.text(((W - wd) / 2, y), ln, font=font_title, fill=(255, 255, 255, 255), stroke_width=8,
                    stroke_fill=(0, 0, 0, 255))
            y += 95
        arr = np.array(layer); arr[..., 3] = (arr[..., 3] * alpha).astype(np.uint8)
        lay = Image.fromarray(arr); im.paste(lay, (0, 0), lay)

    def render(t):
        for i, sc in enumerate(timeline):
            last = i == n - 1
            if sc["start"] <= t < sc["end"] or (last and t >= sc["start"]):
                lt = t - sc["start"]
                im = frame_image(imgs[sc["image"]], *cam(sc, lt))
                fin = (total_dur - t) / 0.6 if last else (sc["end"] - t) / 0.12
                fade = min(1.0, (lt / 0.12) if i else 1.0, fin)
                arr = np.asarray(im).astype(np.float32) * vig * fade
                im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
                break
        if title and t < 4.2:
            draw_block(im, title, min(1, t / 0.25 if t > 0 else 1, (4.2 - t) / 0.35))
        if t >= total_dur - END_HOLD + 0.1:
            draw_block(im, ENDCARD, min(1, (t - (total_dur - END_HOLD + 0.1)) / 0.25))
        for (a, b, text) in caps:
            if a <= t < b:
                dr = ImageDraw.Draw(im)
                words = text.split(" ")
                space = dr.textlength(" ", font=font_cap)
                widths = [dr.textlength(w, font=font_cap) for w in words]
                tw = sum(widths) + space * (len(words) - 1)
                p = ease((t - a) / 0.12)
                x = (W - tw) / 2; y = 1300 - 18 * (1 - p)
                for w, wd in zip(words, widths):
                    dr.text((x, y), w, font=font_cap, fill=(255, 214, 64) if is_hl(w) else (255, 255, 255),
                            stroke_width=9, stroke_fill=(0, 0, 0))
                    x += wd + space
                break
        return im

    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        ts = [float(x) for x in sys.argv[3:]] or [i * total_dur / 8 + 1 for i in range(8)]
        ims = [render(x).resize((360, 640)) for x in ts]
        sheet = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims):
            sheet.paste(im, (i * 360, 0))
        sheet.save(os.path.join(folder, "planche.jpg"), quality=85)
        print(f"planche.jpg ({len(ims)} images), durée prévue {total_dur:.1f} s")
        return

    tmp = os.path.join(folder, "video_muette.tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "23", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(round(total_dur * FPS))):
        p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("échec du rendu vidéo")
    final_tmp = os.path.join(folder, "video.tmp.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-t", f"{total_dur:.3f}", "-movflags", "+faststart",
                    final_tmp], check=True)
    os.replace(final_tmp, os.path.join(folder, "video.mp4"))
    os.remove(tmp)
    d = duration(os.path.join(folder, "video.mp4"))
    print(f"video.mp4 : {d:.1f} s" + ("  ATTENTION : moins de 61 s, allonger le script" if d < 61 else ""))


if __name__ == "__main__":
    main(sys.argv[1])
