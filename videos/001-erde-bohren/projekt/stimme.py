import torch,time,sys,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
m=Qwen3TTSModel.from_pretrained('qm',device_map='cpu',dtype=torch.bfloat16)
T="Was passiert, wenn du zehntausend Kilometer tief in die Erde bohrst? Nach gut zwölf Kilometern schlägst du das tiefste Loch der Welt. Hundertachtzig Grad heiß, und das Gestein gibt nach wie Plastik."
V={'A_tief_ruhig':"Männlicher deutscher Muttersprachler, etwa 45 Jahre, tiefe warme Baritonstimme. Ruhiger, souveräner Dokumentarfilm-Erzähler, akzentfreies Hochdeutsch, langsames gleichmäßiges Tempo, klare Pausen zwischen den Sätzen, nah am Mikrofon, natürlich und leicht geheimnisvoll.",
'B_jung_natuerlich':"Männlicher deutscher Muttersprachler, etwa 30 Jahre, angenehme mittlere Stimmlage. Erzählt ruhig und neugierig wie ein guter Geschichtenerzähler auf YouTube, akzentfreies Hochdeutsch, entspanntes Tempo, natürliche Betonung, Spannung in der Stimme, nicht werblich.",
'C_frau_ruhig':"Weibliche deutsche Muttersprachlerin, etwa 35 Jahre, warme, klare, etwas tiefere Stimme. Ruhige Dokumentarfilm-Erzählerin, akzentfreies Hochdeutsch, langsames Tempo, natürliche Pausen, leise Spannung, nah am Mikrofon."}
for k,d in V.items():
    t=time.time(); torch.manual_seed(7); w,sr=m.generate_voice_design(text=T,language='German',instruct=d,max_new_tokens=400); sf.write(f'../stimme/{k}.wav',w[0],sr); print(k,round(len(w[0])/sr,1),'s Ton',round(time.time()-t),'s',flush=True)
