import json,shutil
exec(open('shots.py').read().split('def S()')[0].split("exec(open(DIR+'/lib.py').read())")[1])
W=[w['start'] for w in json.load(open('audio/words.json'))['woerter']]; EN=[w['ende'] for w in json.load(open('audio/words.json'))['woerter']]
# (Text mit *Hervorhebung*, erstes Wort)
C=[('Was passiert,',0),('wenn du',2),('*10.000* Kilometer',4),('tief in die Erde',7),('bohrst?',11),('Nach gut',12),('*zwölf* Kilometern',14),('schlägst du',16),('das *tiefste Loch*',18),('der Welt.',21),('*180 Grad* heiß,',None),('und das Gestein',25),('gibt nach',28),('wie *Plastik.*',30),('Aber dein Bohrer',32),('ist *unzerstörbar.*',35),('Darunter wartet',37),('kein *Lavameer,*',39),('sondern fast',42),('*2.900* Kilometer',44),('Gestein.',47),('Dann brichst',48),('du *durch,*',50),('in einen Ozean',52),('aus *flüssigem Eisen.*',55),('Und darin schwebt',58),('eine *Kugel*',61),('aus Metall,',63),('fast so heiß',65),('wie die Oberfläche',68),('der *Sonne.*',71),('Bei Kilometer',73),('*6.371*',75),('bist du plötzlich',77),('*schwerelos.*',80),('Du bist im',81),('*Mittelpunkt*',84),('der Erde.',85),('Dein Bohrer',87),('läuft weiter,',89),('nur gibt es hier',91),('*kein Unten* mehr.',95),('Ab jetzt',98),('bohrst du',100),('*nach oben.*',102),('Und bei Kilometer',104),('*10.000*',107),('steckst du',109),('tief unter',111),('dem *Südpazifik.*',113),('Der schnellste Weg',115),('nach Hause?',118),('Einfach',120),('*weiterbohren.*',121)]
sents=json.load(open('audio/sents.json')); T0=[s['start'] for s in sents]; T1=[s['end'] for s in sents]
st=[(7.6 if i is None else W[i]) for _,i in C]
s180=[s for s in sents if s['text'].startswith('Hundert')][0]['start']; st[[c[1] for c in C].index(None)]=s180
cap=[];anim=[]
for k,(txt,i) in enumerate(C):
    a=st[k]; b=st[k+1] if k+1<len(C) else 44.0
    e=[y for x,y in zip(T0,T1) if x-.15<=a<y]; 
    if e: b=min(b,e[0]+.12)
    assert b-a>.12,(txt,a,b)
    h='';on=False
    for p in txt.split('*'): h+=f'<b>{p}</b>' if on else p; on=not on
    cap.append(f'<div class="clip cap" id="c{k}" data-start="{a:.3f}" data-duration="{b-a:.3f}" data-track-index="2"><span id="s{k}">{h}</span></div>')
    anim.append(f'tl.fromTo("#s{k}",{{scale:.82,y:14}},{{scale:1,y:0,duration:.13,ease:"back.out(2)"}},{a:.3f});')
vid=[]
for n in K:
    a,b=RNG[n]; vid.append(f'<video class="clip" id="{n}" src="assets/{n}.mp4" muted playsinline data-start="{a/FPS:.4f}" data-duration="{(b-a)/FPS:.4f}" data-track-index="0"></video>')
aud=''.join(f'<audio id="a{i}" src="assets/{f}_n.wav" data-start="0" data-duration="{END}" data-volume="1" data-track-index="{3+i}"></audio>' for i,f in enumerate(('v1','musik','sfx')))
for f in('v1','musik','sfx'): shutil.copy(f'audio/{f}_n.wav','hf/assets/')
nl='\n'
open('hf/index.html','w').write(f'''<!doctype html>
<html lang="de" data-resolution="portrait"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"Montserrat";font-weight:900;src:url("assets/montserrat-latin-900-normal.woff2") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden}}
video{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.cap{{position:absolute;left:90px;top:1270px;width:900px;height:170px;display:flex;align-items:center;justify-content:center;z-index:10}}
.cap span{{display:block;white-space:nowrap;font:900 80px/1.1 "Montserrat";color:#fff;letter-spacing:-.01em;-webkit-text-stroke:14px #000;paint-order:stroke fill;filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))}}
.cap b{{color:#ffc21a;font-weight:900}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
{nl.join(vid)}
{nl.join(cap)}
{aud}
</div>
<script>const tl=gsap.timeline({{paused:true}});
{nl.join(anim)}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;tl.seek(0);</script></body></html>''')
print(len(vid),len(cap))
