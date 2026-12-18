"""Builds the HyperFrames composition (hfproj/index.html) from shots.json + words.json,
and converts the Blender renders into assets/shots/*.jpg (x-ray shots get a circular window)."""
import json
import os
import subprocess

D = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(D, "hfproj")
SHOTS = json.load(open(os.path.join(D, "shots.json")))
WORDS = json.load(open(os.path.join(D, "words.json")))
TOTAL = 38.9
W, H = 1080, 1920
OVER = 0.2  # whip-pan overlap in seconds

# camera move per shot: (scale_from, scale_to, x_from, x_to, y_from, y_to) in % of frame
MOVE = {
    "s01_hof": (1.0, 1.12, 0, 0, 0, -1), "s02_kalender": (1.06, 1.06, 3, -3, 0, 0), "s03_halsende": (1.0, 1.1, 0, 0, 1, -1),
    "s04_luftbild": (1.15, 1.02, 0, 0, -2, 1), "s05_farmhaus": (1.04, 1.12, -2, 1, 0, 0), "s06_wandkalender": (1.0, 1.14, 0, 0, 0, -2),
    "s07_kochtopf": (1.02, 1.15, 0, 0, 0, 1), "s08_axt": (1.12, 1.0, 0, 0, 2, 0), "s09_schatten": (1.0, 1.08, 0, 0, 0, 0),
    "s10_federn": (1.05, 1.12, 2, -2, -1, 1), "s11_steht_auf": (1.0, 1.1, 0, 0, 0, -1), "s12_krallen": (1.04, 1.04, -3, 3, 0, 0),
    "s13_axt_boden": (1.0, 1.1, 0, 0, 0, 0), "s14_sonnenaufgang": (1.0, 1.06, 0, 0, 2, -2), "s15_huehner_picken": (1.04, 1.04, 3, -3, 0, 0),
    "s16_mike_pickt": (1.0, 1.12, 0, 0, 0, 0), "s17_kiste": (1.0, 1.12, 0, 0, 0, -1), "s18_milch_pipette": (1.02, 1.12, 0, 0, 0, 0),
    "s19_tropfen": (1.0, 1.15, 0, 0, 0, 2), "s20_pipette_hals": (1.0, 1.1, 0, 0, 0, 1), "s21_roentgen_tropfen": (1.0, 1.08, 0, 0, 0, 0),
    "s22_labor": (1.04, 1.04, -2, 2, 0, 0), "s23_roentgen_schnitt": (1.0, 1.1, 0, 0, 0, 0), "s24_roentgen_hirnstamm": (1.0, 1.18, 0, 0, 0, 0),
    "s25_impulse": (1.06, 1.0, 0, 0, 0, 0), "s26_mike_laeuft_roentgen": (1.04, 1.04, 3, -3, 0, 0), "s27_zelt": (1.0, 1.14, 0, 0, 0, -1),
    "s28_karte": (1.1, 1.1, -3, 3, 1, -1), "s29_motel": (1.0, 1.12, 0, 0, 0, 0), "s30_roentgen_block": (1.04, 1.04, 0, 0, 0, 0),
    "s31_leere_kiste": (1.0, 1.03, 0, 0, 0, 0), "s32_ortsschild": (1.0, 1.1, 0, 0, 0, 0), "s33_festival": (1.02, 1.12, 0, 0, 0, -1),
    "s34_banner": (1.0, 1.07, 2, 0, 0, 0),
}
HARD_CUT_IN = {"s08_axt", "s31_leere_kiste"}  # dramatic hard cuts, no whip
XRAY_CIRCLE = {"s21_roentgen_tropfen", "s23_roentgen_schnitt", "s30_roentgen_block"}


def convert():
    src = os.path.join(D, "shots")
    dst = os.path.join(P, "assets", "shots")
    os.makedirs(dst, exist_ok=True)
    for s in SHOTS:
        i = s["id"]
        out = os.path.join(dst, i + ".jpg")
        n = os.path.join(src, i + "_n.png")
        if not os.path.exists(n):
            continue
        if i in XRAY_CIRCLE:
            x = os.path.join(src, i + "_x.png")
            if not os.path.exists(x):
                continue
            SCALE = int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width", "-of", "csv=p=0", n],
                                       capture_output=True, text=True).stdout.strip()) / 900
            cx, cy, r = round(500 * SCALE), round(667 * SCALE), round(350 * SCALE)
            ring = f"between(hypot(X-{cx},Y-{cy}),{r - 2},{r + 9})"
            fc = (f"[1]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lt(hypot(X-{cx},Y-{cy}),{r}),255,0)'[m];"
                  f"[0]format=rgba[n];[n][m]overlay=format=auto,format=rgb24,"
                  f"geq=r='if({ring},235,r(X,Y))':g='if({ring},245,g(X,Y))':b='if({ring},255,b(X,Y))'")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", n, "-i", x, "-filter_complex", fc, "-q:v", "2", out], check=True)
        else:
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", n, "-q:v", "2", out], check=True)


def chunks():
    out, cur = [], []
    for k, w in enumerate(WORDS):
        if cur:
            prev = cur[-1]
            brk = (len(cur) >= 3 or prev["w"][-1] in ",.?!:" or w["s"] - prev["e"] > 0.25
                   or w["e"] - cur[0]["s"] > 0.95
                   or len(" ".join(x["w"] for x in cur + [w])) > 16)
            if brk:
                out.append(cur)
                cur = []
        cur.append(w)
    out.append(cur)
    res = []
    for k, c in enumerate(out):
        start = c[0]["s"]
        nxt = out[k + 1][0]["s"] if k + 1 < len(out) else TOTAL
        end = min(nxt, c[-1]["e"] + 0.3)
        res.append({"text": " ".join(w["w"] for w in c), "start": round(start, 3), "end": round(max(end, start + 0.25), 3)})
    return res


def build():
    clips, tweens = [], []
    for k, s in enumerate(SHOTS):
        i, st, en = s["id"], s["start"], s["end"]
        last = k == len(SHOTS) - 1
        nxt_cut = (not last) and SHOTS[k + 1]["id"] in HARD_CUT_IN
        dur = en - st + (0 if (last or nxt_cut) else OVER)
        z = 10 + k
        clips.append(
            f'      <div id="c{k}" class="clip shot" style="z-index:{z}" data-start="{st:.3f}" data-duration="{dur:.3f}" data-track-index="1">\n'
            f'        <img id="i{k}" src="assets/shots/{i}.jpg" alt="" />\n'
            f'      </div>')
        s0, s1, x0, x1, y0, y1 = MOVE.get(i, (1.0, 1.1, 0, 0, 0, 0))
        tweens.append(f'tl.fromTo("#i{k}", {{scale:{s0}, xPercent:{x0}, yPercent:{y0}}}, '
                      f'{{scale:{s1}, xPercent:{x1}, yPercent:{y1}, duration:{dur:.3f}, ease:"none"}}, {st:.3f});')
        if k > 0 and i not in HARD_CUT_IN:
            d = 1 if k % 2 else -1
            tweens.append(f'tl.fromTo("#c{k}", {{xPercent:{30 * d}, filter:"blur(26px)"}}, '
                          f'{{xPercent:0, filter:"blur(0px)", duration:{OVER}, ease:"power2.out"}}, {st:.3f});')
            tweens.append(f'tl.to("#c{k - 1}", {{xPercent:{-30 * d}, filter:"blur(26px)", duration:{OVER}, ease:"power2.in"}}, {st:.3f});')
    caps = []
    for k, c in enumerate(chunks()):
        caps.append(f'      <div class="clip cap" data-start="{c["start"]:.3f}" data-duration="{c["end"] - c["start"]:.3f}" data-track-index="2">'
                    f'<span>{c["text"]}</span></div>')
    html = f'''<!doctype html>
<html lang="de" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/lib/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Nunito"; src: url("assets/fonts/Nunito-ExtraBold.woff2") format("woff2"); font-weight: 800; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      .shot {{ position: absolute; inset: 0; overflow: hidden; background: #000; }}
      .shot img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transform-origin: 50% 45%; }}
      .cap {{ position: absolute; left: 120px; right: 200px; top: 1140px; height: 96px; z-index: 100;
              display: flex; align-items: center; justify-content: center; text-align: center; }}
      .cap span {{ font-family: "Nunito", sans-serif; font-weight: 800; font-size: 68px; line-height: 1; color: #fff;
                   white-space: nowrap; -webkit-text-stroke: 7px rgba(12, 12, 12, 0.85); paint-order: stroke fill;
                   text-shadow: 0 4px 14px rgba(0, 0, 0, 0.45); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(clips)}
{chr(10).join(caps)}
      <audio id="mix" class="clip" src="assets/mix.wav" data-start="0" data-duration="{TOTAL}" data-volume="1" data-track-index="3"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {(chr(10) + "      ").join(tweens)}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
    open(os.path.join(P, "index.html"), "w").write(html)
    print(len(clips), "shots,", len(caps), "caption chunks")


if __name__ == "__main__":
    convert()
    build()
