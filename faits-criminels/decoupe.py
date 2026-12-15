"""Découpe la voix (une seule génération pour tout le script) en une piste par scène.

Usage : python3 decoupe.py <dossier>
Le dossier contient script.txt (une ligne = une scène), voice.mp3 et words.json (transcription ElevenLabs,
{"words": [...]} ou [...]). Produit v01.mp3, w01.json… (temps relatifs à chaque scène) et intro_dur.txt
(durée de la scène 1 + 0,25 s, à passer à intro.py).
"""
import json, os, re, subprocess, sys

folder = sys.argv[1]
os.chdir(folder)
lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
data = json.load(open("words.json", encoding="utf-8"))
ws = [w for w in (data["words"] if isinstance(data, dict) else data) if w.get("type", "word") == "word"]
# Retire les tags de jeu [ ... ] (en tête ou répétés au début de chaque ligne)
clean, intag = [], False
for w in ws:
    if w["text"].startswith("["):
        intag = True
    if not intag:
        clean.append(w)
    if intag and w["text"].endswith("]"):
        intag = False
ws = clean
out = subprocess.run(["ffmpeg", "-hide_banner", "-i", "voice.mp3", "-af", "silencedetect=noise=-38dB:d=0.15",
                      "-f", "null", "-"], capture_output=True, text=True).stderr
S = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
E = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
sil = [(a + b) / 2 for a, b in zip(S, E)]
i, spans = 0, []
for l in lines:
    n = len(l.split())
    spans.append((ws[i]["start"], ws[i + n - 1]["end"], ws[i:i + n]))
    i += n
if i != len(ws):
    sys.exit(f"ERREUR : {len(ws)} mots transcrits pour {i} mots dans script.txt — vérifier la transcription")
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", "voice.mp3"]))
cuts = [0.0]
for k in range(1, len(spans)):
    c = (spans[k - 1][1] + spans[k][0]) / 2
    near = min(sil, key=lambda m: abs(m - c)) if sil else c
    cuts.append(near if abs(near - c) < 0.7 else c)
cuts.append(total)
for k, (a, b, wl) in enumerate(spans):
    s, e = cuts[k], cuts[k + 1]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "voice.mp3", "-ss", f"{s:.3f}", "-to", f"{e:.3f}",
                    "-c:a", "libmp3lame", "-q:a", "2", f"v{k + 1:02d}.mp3"], check=True)
    json.dump([{"text": w["text"], "start": w["start"] - s, "end": w["end"] - s} for w in wl],
              open(f"w{k + 1:02d}.json", "w"), ensure_ascii=False)
open("intro_dur.txt", "w").write(f"{cuts[1] + 0.25:.3f}")
print(f"{len(spans)} scènes, voix {total:.1f} s, intro {cuts[1] + 0.25:.2f} s")
