"""Transkript mit Wort-Zeitstempeln und Sprechtempo.
Aufruf: python transkript.py TONDATEI AUSGABE.json [sprache]
Braucht: pip install faster-whisper, Zugriff auf huggingface.co und us.aws.cdn.hf.co"""
import json, os, subprocess, sys
import numpy as np
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # sonst weiterer, gesperrter Host
from faster_whisper import WhisperModel
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
lang = sys.argv[3] if len(sys.argv) > 3 else None  # None = automatisch erkennen
seg, info = WhisperModel("small", device="cpu", compute_type="int8").transcribe(
    audio, language=lang, word_timestamps=True)
words = [{"wort": w.word.strip(), "start": round(float(w.start), 2), "ende": round(float(w.end), 2)} for s in seg for w in s.words]
if not words:
    sys.exit("Keine Sprache erkannt")
text = " ".join(w["wort"] for w in words)
d = words[-1]["ende"] - words[0]["start"]
out = {"sprache": info.language, "dauer": round(d, 2), "woerter_pro_s": round(len(words) / d, 2),
       "zeichen_pro_s": round(len(text) / d, 2), "text": text, "woerter": words}
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print({k: v for k, v in out.items() if k != "woerter"})
