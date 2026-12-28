import subprocess,sys,wave,json,numpy as np
T=['Was passiert, wenn du zehntausend Kilometer tief in die Erde bohrst?','Nach gut zwölf Kilometern schlägst du das tiefste Loch der Welt.','Hundertachtzig Grad heiß, und das Gestein gibt nach wie Plastik.','Aber dein Bohrer ist unzerstörbar.','Darunter wartet kein Lavameer, sondern fast zweitausendneunhundert Kilometer Gestein.','Dann brichst du durch, in einen Ozean aus flüssigem Eisen.','Und darin schwebt eine Kugel aus Metall, fast so heiß wie die Oberfläche der Sonne.','Bei Kilometer sechstausenddreihunderteinundsiebzig bist du plötzlich schwerelos.','Du bist im Mittelpunkt der Erde.','Dein Bohrer läuft weiter, nur gibt es hier kein Unten mehr.','Ab jetzt bohrst du nach oben.','Und bei Kilometer zehntausend steckst du tief unter dem Südpazifik.','Der schnellste Weg nach Hause?','Einfach weiterbohren.']
from piper import PiperVoice, SynthesisConfig
v=PiperVoice.load('voice/de_DE-thorsten-high.onnx'); sr=v.config.sample_rate
gap=[.22]*14; gap[0]=.3; gap[7]=.35; gap[8]=.4; gap[10]=.35; gap[12]=.3; gap[13]=.6
out=[];pos=0;sents=[]
for t,g in zip(T,gap):
    a=np.concatenate([c.audio_int16_array for c in v.synthesize(t,SynthesisConfig(length_scale=float(sys.argv[2]),noise_scale=.6,noise_w_scale=.7))]).astype(np.float32)/32768
    i=np.where(abs(a)>.01)[0]; a=a[max(0,i[0]-300):i[-1]+900]
    sents.append(dict(text=t,start=round(pos/sr,3),end=round((pos+len(a))/sr,3)))
    out+=[a,np.zeros(int(g*sr),np.float32)]; pos+=len(a)+int(g*sr)
x=np.concatenate(out)
w=wave.open(sys.argv[1]+'/voice.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767*.9).astype(np.int16).tobytes()); w.close()
json.dump(sents,open(sys.argv[1]+'/sents.json','w'),ensure_ascii=False,indent=1); print(len(x)/sr)
for s in sents: print(s)
