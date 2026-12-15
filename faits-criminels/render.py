"""Moteur de rendu Histoires Oubliées.

Usage : python3 render.py <dossier_video>
Le dossier contient scenes.json, les images (PNG/JPG 16:9) et un fichier audio par scène.
Produit <dossier_video>/video.mp4 (1080x1920, 30 i/s, voix + sous-titres) et affiche la durée.

scenes.json :
{
  "title": ["L'HOMME QUI A VENDU", "LA TOUR EIFFEL"],      # facultatif, affiché seulement avec "show_title": true
  "highlights": ["1925", "eiffel", "lustig"],              # mots en jaune (minuscules, sans ponctuation)
  "scenes": [
    {"image": "img1.png", "audio": "v01.mp3", "text": "Texte exact dit dans cette scène.",
     "cam": [[0, 0.66, 0.42, 0.95], [0.5, 0.66, 0.44, 0.88], [1, 0.30, 0.50, 0.90]]}
  ]
}
cam : liste de [moment (0 = début de la scène, 1 = fin), centre x, centre y, hauteur visible],
en fractions de l'image. Hauteur visible 1.0 = toute la hauteur ; plus petit = plus zoomé (min 0.55).
Sans "cam" : léger zoom avant centré.
"words" (facultatif) : fichier JSON des mots horodatés de la scène (transcription ElevenLabs,
[{"text", "start", "end"}, ...]). Avec lui, les sous-titres suivent exactement la voix et le mot
prononcé s'allume ; sans lui, le temps de chaque groupe de mots est estimé.
"music" (facultatif) : fichier audio de musique de fond (dans le dossier ou chemin relatif au dossier),
mixé très bas sous la voix (baisse automatique quand la voix parle, fondu au début et à la fin).
"music_db" (facultatif) : volume de la musique en dB avant baisse automatique (défaut MUSIC_DB).
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
GAP = 0.25          # silence entre deux scènes
END_HOLD = 2.0      # carton de fin après la dernière phrase
ENDCARD = ["Abonne-toi :", "une affaire", "par région"]
CAP_SIZE = 72             # taille des sous-titres (86 avant le 10/12/2026)
CAP_Y = 1330              # hauteur des sous-titres
MUSIC_DB = -10            # volume de base de la musique de fond (puis baissée quand la voix parle)
ACTIVE = (255, 214, 64)   # couleur du mot en train d'être dit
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
        comma = cur and len(cur) >= 2 and cur[-1].endswith(",")
        if cur and (len(cand) > 20 or len(cur) >= 4 or sentence_end or comma):
            chunks.append(" ".join(cur)); cur = [w]
        else:
            cur.append(w)
    if cur:
        chunks.append(" ".join(cur))
    # Ne pas finir un groupe sur un petit mot (« de », « la »…) : il passe au groupe suivant
    small = {"de", "du", "des", "le", "la", "les", "un", "une", "et", "à", "au", "aux", "en", "par", "pour",
             "sur", "dans", "a", "est", "son", "sa", "ses", "ce", "qui", "que", "il", "elle", "on"}
    for i in range(len(chunks) - 1):
        ws = chunks[i].split()
        while len(ws) >= 2 and ws[-1].lower() in small and len(ws[-1] + " " + chunks[i + 1]) <= 21:
            chunks[i + 1] = ws.pop() + " " + chunks[i + 1]
        chunks[i] = " ".join(ws)
    return chunks


def norm(w):
    return "".join(c for c in w.lower() if c.isalnum())


def load_words(path):
    """Mots horodatés (format ElevenLabs : [{"text","start","end"}]) sans les tags [..] ni la ponctuation seule."""
    out, depth = [], 0
    for x in json.load(open(path, encoding="utf-8")):
        t = x["text"].strip()
        if not t:
            continue
        opens, closes = t.count("["), t.count("]")
        if depth or opens:
            depth += opens - closes
            continue
        if not norm(t):
            continue
        out.append((norm(t), float(x["start"]), float(x["end"])))
    return out


def word_times(text, words_path):
    """Associe chaque mot du texte du script à son temps réel (début, fin) dans l'audio de la scène."""
    import difflib
    tw = text.split()
    ts = load_words(words_path)
    a = [norm(w) for w in tw]
    b = [w[0] for w in ts]
    times = [None] * len(tw)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = ts[blk.b + k][1:]
    # Mots non retrouvés (rare) : interpolés entre leurs voisins
    for i in range(len(times)):
        if times[i] is None:
            prev = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), ts[0][1] if ts else 0.0)
            nxt = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), prev + 0.3)
            times[i] = (prev, max(prev + 0.05, nxt))
    return list(zip(tw, times))


def main(folder):
    cfg = json.load(open(os.path.join(folder, "scenes.json"), encoding="utf-8"))
    hl = {h.lower() for h in cfg.get("highlights", [])}
    title = cfg.get("title", []) if cfg.get("show_title") else []   # plus de titre par défaut (choix de Florimond)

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
        wpath = os.path.join(folder, sc["words"]) if sc.get("words") else None
        if wpath and os.path.exists(wpath):
            # Calage exact sur la voix : chaque groupe apparaît quand son 1er mot est dit,
            # et chaque mot s'allume au moment où il est prononcé.
            wt = word_times(sc["text"], wpath)
            k, groups = 0, []
            for c in ch:
                n_w = len(c.split())
                groups.append([(w, t + s, t + e) for w, (s, e) in wt[k:k + n_w]])
                k += n_w
            for j, g in enumerate(groups):
                start = g[0][1] - 0.05
                if j < len(groups) - 1:
                    end = groups[j + 1][0][1] - 0.05
                else:
                    end = t + min(g[-1][2] + 0.35, d + GAP)
                caps.append((start, end, " ".join(w for w, _, _ in g), g))
        else:
            total = sum(len(c) for c in ch) or 1
            ct = t + a
            for j, c in enumerate(ch):
                dd = (b - a) * len(c) / total
                end = ct + dd if j < len(ch) - 1 else t + min(b + 0.3, d + GAP)
                caps.append((ct, end, c, None))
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

    # Musique de fond (facultative) : bouclée, baissée sous la voix, fondus d'entrée et de sortie
    if cfg.get("music"):
        mpath = os.path.join(folder, cfg["music"])
        if not os.path.exists(mpath):   # sinon, la bibliothèque histoires-oubliees/musiques/
            mpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "histoires-oubliees", "musiques", cfg["music"])
        mdb = cfg.get("music_db", MUSIC_DB)
        mixed = os.path.join(folder, "voix_musique.wav")
        fc = (f"[1:a]aresample=44100,aformat=channel_layouts=mono,volume={mdb}dB,"
              f"afade=t=in:d=1.0,afade=t=out:st={max(0.0, total_dur - 1.8):.2f}:d=1.8,atrim=0:{total_dur:.3f}[m];"
              f"[0:a]asplit=2[v][sc];"
              f"[m][sc]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=500[md];"
              f"[v][md]amix=inputs=2:duration=first:normalize=0[out]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-stream_loop", "-1", "-i", mpath,
                        "-filter_complex", fc, "-map", "[out]", "-c:a", "pcm_s16le", mixed], check=True)
        wav = mixed

    imgs = {}
    HFONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "polices", "oswald-latin-700-normal.woff")
    frames = {}
    for sc in timeline:
        if sc.get("frames"):
            fd = os.path.join(folder, sc["frames"])
            frames[sc["frames"]] = sorted(os.path.join(fd, f) for f in os.listdir(fd))
            continue
        if sc["image"] not in imgs:
            imgs[sc["image"]] = Image.open(os.path.join(folder, sc["image"])).convert("RGB")
    font_cap = ImageFont.truetype(FONT, CAP_SIZE)
    font_title = ImageFont.truetype(FONT, 72)
    font_sizes = {}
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
        cur = {}
        for i, sc in enumerate(timeline):
            last = i == n - 1
            if sc["start"] <= t < sc["end"] or (last and t >= sc["start"]):
                lt = t - sc["start"]
                if sc.get("frames"):
                    fl = frames[sc["frames"]]
                    im = Image.open(fl[min(int(lt * FPS), len(fl) - 1)]).convert("RGB")
                else:
                    im = frame_image(imgs[sc["image"]], *cam(sc, lt))
                fin = (total_dur - t) / 0.6 if last else (sc["end"] - t) / 0.12
                fade = min(1.0, (lt / 0.12) if i else 1.0, fin)
                arr = np.asarray(im).astype(np.float32) * vig * fade
                im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
                cur = sc
                if sc.get("headline"):
                    hd = ImageDraw.Draw(im)
                    y = 120
                    for k, ln in enumerate(sc["headline"]):
                        size = 118
                        f = font_sizes.setdefault(("h", size), ImageFont.truetype(HFONT, size))
                        while hd.textlength(ln, font=f) > W * 0.92:
                            size -= 4; f = font_sizes.setdefault(("h", size), ImageFont.truetype(HFONT, size))
                        wd = hd.textlength(ln, font=f)
                        hd.text(((W - wd) / 2, y), ln, font=f, fill=(240, 240, 240) if k == 0 else (225, 40, 45),
                                stroke_width=7, stroke_fill=(0, 0, 0))
                        y += int(size * 1.25)
                break
        if title and t < 4.2:
            draw_block(im, title, min(1, t / 0.25 if t > 0 else 1, (4.2 - t) / 0.35))
        if t >= total_dur - END_HOLD + 0.1:
            draw_block(im, ENDCARD, min(1, (t - (total_dur - END_HOLD + 0.1)) / 0.25), y0=1580)
        for (a, b, text, timed) in caps:
            if cur.get("nocap"):
                break
            if a <= t < b:
                dr = ImageDraw.Draw(im)
                words = text.split(" ")
                # Taille de base : CAP_SIZE, réduite si le groupe (avec la place du mot agrandi) dépasse l'écran
                base = CAP_SIZE
                while True:
                    fc = font_sizes.setdefault(base, ImageFont.truetype(FONT, base))
                    space = dr.textlength(" ", font=fc) * (1.6 if timed else 1.0)  # place pour le mot agrandi
                    widths = [dr.textlength(w, font=fc) for w in words]
                    tw = sum(widths) + space * (len(words) - 1)
                    if tw + (0.15 * max(widths) if timed else 0) <= 1010 or base <= 64:
                        break
                    base -= 2
                p = ease((t - a) / 0.12)
                x = (W - tw) / 2; y = CAP_Y - 18 * (1 - p) + (CAP_SIZE - base) * 0.5
                # Mot en cours de prononciation (sous-titres calés sur la voix)
                active = -1
                if timed:
                    for k, (_, ws, _) in enumerate(timed):
                        if t >= ws - 0.03:
                            active = k
                for k, (w, wd) in enumerate(zip(words, widths)):
                    if k == active:
                        ws = timed[k][1]
                        pop = 1 - ease((t - ws + 0.03) / 0.16)          # petit rebond quand le mot est dit
                        size = int(base * (1.0 + 0.10 * pop + 0.05))
                        f = font_sizes.setdefault(size, ImageFont.truetype(FONT, size))
                        wd2 = dr.textlength(w, font=f)
                        dr.text((x + (wd - wd2) / 2, y - (size - base) * 0.55), w, font=f, fill=ACTIVE,
                                stroke_width=9, stroke_fill=(0, 0, 0))
                    else:
                        col = (255, 214, 64) if is_hl(w) else (255, 255, 255)
                        dr.text((x, y), w, font=fc, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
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
