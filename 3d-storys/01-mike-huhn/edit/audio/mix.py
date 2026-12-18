"""Mix voice + music + sfx with measured levels. Writes mix_raw.wav."""
import numpy as np, wave, json, os
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
def rd(n):
    with wave.open(os.path.join(D, n)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
v, m, s = rd("voice_proc.wav"), rd("music.wav"), rd("sfx.wav")
N = len(m)
v = np.pad(v, (0, max(0, N - len(v))))[:N]
words = json.load(open(os.path.join(D, "..", "words.json")))
inw = np.zeros(N, bool)
for x in words:
    inw[int(x["s"] * SR):int(x["e"] * SR)] = True
gaps = [(words[i]["e"] + 0.08, words[i + 1]["s"] - 0.03) for i in range(len(words) - 1) if words[i + 1]["s"] - words[i]["e"] > 0.3]
pm = np.zeros(N, bool)
for a, b in gaps:
    if not (33.6 < a < 35.0):  # skip the deliberate silence
        pm[int(a * SR):int(b * SR)] = True
rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
db = lambda x: 20 * np.log10(x)
v_rms = rms(v[inw])
# duck envelope: -5 dB under words, 50 ms attack, 250 ms release
target = np.where(inw, 10 ** (-5 / 20), 1.0)
duck = np.empty(N)
acc = 1.0
att, rel = np.exp(-1 / (0.05 * SR)), np.exp(-1 / (0.25 * SR))
for i in range(N):
    c = att if target[i] < acc else rel
    acc = c * acc + (1 - c) * target[i]
    duck[i] = acc
m_d = m * duck
g = (v_rms * 10 ** (-5.5 / 20)) / rms(m_d[pm])
mix = v + g * m_d + s * 1.0
print(f"voice RMS {db(v_rms):.1f} dBFS, music gain {db(g):+.1f} dB")
pause_rms = rms(mix[pm]); speech_rms = rms(mix[inw])
print(f"check: speech {db(speech_rms):.1f} dBFS vs pauses {db(pause_rms):.1f} dBFS -> {db(speech_rms) - db(pause_rms):.1f} dB (target 4-7)")
mix = mix / max(1e-9, np.abs(mix).max()) * 0.8
with wave.open(os.path.join(D, "mix_raw.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
