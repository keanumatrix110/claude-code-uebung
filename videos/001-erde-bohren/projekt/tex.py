import json,numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,H=4096,2048
im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
for f in json.load(open('land.json'))['features']:
    g=f['geometry']; ps=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    for p in ps:
        for k,r in enumerate(p): d.polygon([((x+180)/360*W,(90-y)/180*H) for x,y in r],fill=255 if k==0 else 0)
land=np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)))/255.; coast=np.asarray(im.filter(ImageFilter.GaussianBlur(14)))/255.
rng=np.random.default_rng(3)
def fbm(o=6,b=4):
    a=np.zeros((H,W))
    for k in range(o):
        n=b*2**k; s=rng.random((n,2*n)); s=np.concatenate([s,s[:,:1]],1)
        a+=np.asarray(Image.fromarray((s*255).astype('uint8')).resize((W,H),Image.BICUBIC))/255./2**k
    a-=a.min(); return a/a.max()
n=fbm(); n2=fbm(7,6); cl=fbm(7,5)
lat=np.abs(np.linspace(90,-90,H))[:,None]+(n-.5)*22
def mix(a,b,t): return a+(b-a)*t[...,None]
c=lambda *x:np.array(x)/255.
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
L=np.ones((H,W,3))*c(46,84,34); L=mix(L,c(188,150,96),ss(10,17,lat)*(1-ss(30,38,lat))*.9); L=mix(L,c(84,96,52),ss(.45,.7,n2)*.6); L=mix(L,c(74,84,62),ss(52,64,lat)); L=mix(L,c(236,240,245),ss(64,74,lat)); L*=(.75+.5*n2)[...,None]
O=np.ones((H,W,3))*c(8,32,78); O=mix(O,c(26,96,130),ss(0.02,.5,coast)); O=mix(O,c(225,235,245),ss(76,82,lat))
E=mix(O,L,land); E=mix(E,np.ones(3),ss(.56,.8,cl)*.85)
# drehen: Kassel nach +Z
la,lo=np.radians(51.3),np.radians(9.5)
th=np.linspace(np.pi/2,-np.pi/2,H)[:,None]; ph=np.linspace(-np.pi,np.pi,W)[None]
x=np.cos(th)*np.cos(ph);y=np.cos(th)*np.sin(ph);z=np.sin(th)*np.ones_like(ph)
up=np.array([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]); no=np.array([-np.sin(la)*np.cos(lo),-np.sin(la)*np.sin(lo),np.cos(la)]); ea=np.cross(no,up)
v=x[...,None]*ea+y[...,None]*no+z[...,None]*up
u2=((np.arctan2(v[...,1],v[...,0])+np.pi)/(2*np.pi)*(W-1)).astype(int); v2=((np.pi/2-np.arcsin(np.clip(v[...,2],-1,1)))/np.pi*(H-1)).astype(int)
Image.fromarray((np.clip(E[v2,u2],0,1)*255).astype('uint8')).save('../film/earth.png')
Image.fromarray((np.clip(E,0,1)*255).astype('uint8')).resize((1000,500)).save('../film/earth_prev.png')
