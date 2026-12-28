import sys,os,time,json
DIR=os.path.dirname(os.path.abspath(__file__)); exec(open(DIR+'/lib.py').read())
FPS=24
ST=dict(s01=0,s02=1.15,s03=2.45,s04=3.78,s05=4.9,s06=6.28,s07=7.55,s08=8.55,s09=10.05,s10=11.0,s11=11.8,s12=12.85,s13=14.0,s14=14.75,s15=16.2,s16=17.8,s17=18.9,s18=20.0,s19=21.15,s20=22.5,s21=23.45,s22=24.6,s23=25.6,s24=26.9,s25=28.2,s26=30.1,s27=32.05,s28=33.6,s29=34.5,s30=35.5,s31=37.1,s32=38.55,s33=39.7,s34=40.95,s35=42.65)
END=44.4; K=list(ST); RNG={k:(round(ST[k]*FPS),round((ST[K[i+1]] if i+1<len(K) else END)*FPS)) for i,k in enumerate(K)}
def S(): return bpy.context.scene
WARM=(1,.62,.3); COOL=(.6,.75,1)
def keyl(c=(1,.93,.82),e=900,loc=(-5,-8,5)): return light('AREA',loc,e,c,4,(0,0,1))
# ---- Oberfläche
def meadow():
    world((.75,.85,.95),(.12,.33,.75),1.0); light('SUN',(-6,-8,9),4.2,(1,.9,.74),tgt=(0,0,0))
    g=Sea(M('gras',(.05,.13,.02),(.13,.22,.05),.8,.9,bump=.6),size=160,n=130,amp=.0)
    def b(X,Y,t): r=np.hypot(X,Y); return np.clip((r-14)/60,0,1)**1.4*(9+7*np.sin(X*.06+1)*np.cos(Y*.05))
    g.bump=b; g.set(0); rd=random.Random(4); v=[];f=[]
    for i in range(26000):
        r=2.0+rd.random()**1.8*17; a=rd.uniform(0,6.283); x,y=r*math.cos(a),r*math.sin(a); h=rd.uniform(.14,.42); w=.022; d=rd.uniform(0,3.14); lx,ly=rd.uniform(-.14,.14),rd.uniform(-.14,.14); k=len(v)
        v+=[(x-w*math.cos(d),y-w*math.sin(d),0),(x+w*math.cos(d),y+w*math.sin(d),0),(x+lx,y+ly,h)]; f.append((k,k+1,k+2))
    mesh('halme',v,f,M('halm',(.08,.2,.025),(.24,.34,.07),.5,.7),False)
    lf=M('laub',(.03,.1,.02),(.09,.19,.04),3,.9,bump=1); tr=M('stamm',(.1,.06,.035),rough=.9)
    for i in range(34):
        a=rd.uniform(.25,2.9); r=rd.uniform(17,46); x,y=r*math.cos(a),r*math.sin(a); s=rd.uniform(1.3,2.4); z=float(b(np.array(x),np.array(y),0)); limb((x,y,z),(x,y,z+2.2*s),.16*s,tr)
        for j in range(4): rock(s*rd.uniform(.8,1.25),(x+rd.uniform(-.7,.7)*s,y+rd.uniform(-.7,.7)*s,z+s*(2.2+j*.55)),lf,i*4+j,sub=3,amp=.4)
    return g
def soil(): return M('erdreich',(.07,.035,.018),(.17,.09,.045),4,.95,bump=.8)
def debris(mat,n,seed,rmin=.05,rmax=.22,amp=.35): 
    rd=random.Random(seed); L=[]
    for i in range(n): L.append((rock(rd.uniform(rmin,rmax),(0,0,-50),mat,i,sub=1 if amp>.2 else 2,amp=amp),rd.uniform(0,6.283),rd.uniform(1.5,5),rd.uniform(3,8.5),rd.uniform(0,.55),rd.uniform(-6,6)))
    return L
def fly(L,t,o=(0,0,0),g=11,r0=.9):
    for ob,a,v,vz,d,sp in L:
        q=t-d
        if q<0: q=(q%.55)
        r=r0+v*q; ob.location=(o[0]+r*math.cos(a),o[1]+r*math.sin(a),o[2]+vz*q-g/2*q*q); ob.rotation_euler=(sp*q,sp*q*.7,0)
def s01():
    meadow(); R,D=vehicle()
    def u(x,t): R.location=(0,0,lerp(6.4,3.3,x**1.5)); D.rotation_euler[2]=-t*14; cam(vl((3.4,-12.5,1.3),(2.0,-9.2,1.5),ease(x)),(0,0,lerp(4.8,3.9,x)),30,shake=.05,t=t)
    return u
def s02():
    world((0,0,0),(0,0,0),0); stars(); E=earth(2); light('SUN',(-6,-5,8),4.5,(1,.96,.9),tgt=(0,0,0)); d=ball(.03,(0,0,2.01),M('dot',(1,.2,.02),em=(1,.12,.01),es=14)); ri=torus(1,.05,(0,0,2.03),M('ring',(1,.3,.1),em=(1,.2,.02),es=6))
    def u(x,t):
        e=x**1.6; q=(t*1.6)%1; ri.scale=[.04+.22*q]*2+[.12]; E.rotation_euler=(0,0,.25+t*.05); cam(vl((1.2,-7.8,5.2),(.35,-2.2,4.3),e),vl((0,0,.2),(0,0,1.85),e),34)
    return u
def s03():
    meadow(); R,D=vehicle(); so=soil(); L=debris(so,90,2); rd=random.Random(1)
    for i in range(46): a=i*.62; r=rd.uniform(1.2,1.9); rock(rd.uniform(.25,.5),(r*math.cos(a),r*math.sin(a),.02),so,i,sub=2)
    def u(x,t): R.location=(.03*math.sin(t*70),0,lerp(1.75,.5,x)); D.rotation_euler[2]=-t*20; fly(L,t+.25); cam((2.2,-6.0,.8),(0,0,.95),30,shake=.3,t=t)
    return u
# ---- Tunnel im Schnitt
def tun(kind,kcol=(1,.9,.78),ke=1000,squeeze=None,up=False,hotd=0,bg=None):
    world((.012,.012,.016),(.02,.02,.03),1); T,m=section(kind,squeeze=squeeze); R,D=vehicle(hotd)
    if up: R.rotation_euler=(math.pi,0,math.pi)
    k=light('AREA',(-4,-8,4),ke,kcol,4,(0,0,0)); light('POINT',(0,-.6,-2.6 if not up else 2.6),120,WARM,.3); light('AREA',(5,-5,-5),ke*.35,(1,.45,.2) if kind!='granit' else COOL,3,(0,0,0))
    return T,R,D,m
def s04():
    T,R,D,m=tun('granit'); L=debris(m,40,3,.04,.14)
    def u(x,t): T.location=(0,0,t*13-14); D.rotation_euler[2]=-t*20; fly(L,t+.3,(0,-.3,-1.6),6,.5); cam(vl((3.8,-9,5.5),(-1.5,-8,1.5),ease(x)),(0,0,.6),28,shake=.14,t=t)
    return u
def s05():
    T,R,D,m=tun('granit'); st=M('rohr',(.5,.33,.2),(.25,.14,.08),5,.6,.7,bump=.4); P=empty(parent=T); limb((3.1,-.25,-4),(3.1,-.25,60),.17,st,P)
    for k in range(20): torus(.2,.05,(3.1,-.25,-3.6+k*3),st,P)
    ball(.24,(3.1,-.25,-4.1),M('ende',(1,.1,.02),em=(1,.08,.01),es=3),P,seg=16)
    def u(x,t): T.location=(0,0,lerp(-1.5,8.5,x)); D.rotation_euler[2]=-t*20; cam(vl((3.2,-12.5,1),(2,-11,-.5),ease(x)),(1.4,0,.3),30,shake=.08,t=t)
    return u
# ---- Anzeige
def gauge(col=(1,.3,.03)):
    world((.02,.025,.035),(.03,.035,.05),1); p=M('pult',(.05,.055,.065),(.075,.08,.09),6,.45,.5,bump=.1); st=M('st',(.5,.5,.52),rough=.25,metal=1); or_=M('or',(.8,.22,.02),rough=.35)
    box((6,.4,9),(0,.3,0),p,bev=.1); box((3.1,.25,1.35),(0,0,.45),st,bev=.12); box((2.85,.25,1.1),(0,-.05,.45),M('glas',(.004,.005,.007),rough=.12),bev=.05)
    for x in(-1,1):
        for z in(-1,1): cyl(.07,.1,(x*1.42,-.16,.45+z*.55),st,rot=(math.pi/2,0,0),n=6)
    tx=[]
    for s,z,sz in(('0',.3,.72),('KILOMETER',-.0,.17)):
        c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=sz; c.align_x='CENTER'; c.extrude=.01; o=bpy.data.objects.new('t',c); link(o); o.location=(0,-.2,z); o.rotation_euler=(math.pi/2,0,0); c.materials.append(M('dig',(1,.4,.1),em=col,es=5)); tx.append(c)
    # Rundinstrumente
    N=[]
    for x in(-.95,.95):
        cyl(.62,.15,(x,0,-1.25),st,rot=(math.pi/2,0,0)); cyl(.55,.18,(x,-.01,-1.25),M('zb',(.85,.82,.74),rough=.4),rot=(math.pi/2,0,0),bev=.02)
        for k in range(11): a=math.radians(-220+k*26-0); box((.02,.02,.1),(x+.45*math.cos(a),-.11,-1.25-.45*math.sin(a)),M('tk',(.02,.02,.02)),rot=(0,a+math.pi/2,0),bev=0)
        h=empty((x,-.13,-1.25)); box((.035,.02,.42),(0,0,.17),M('nd',(.8,.03,.01)),h,bev=0); N.append(h); cyl(.06,.06,(x,-.14,-1.25),st,rot=(math.pi/2,0,0))
    for k in range(4): x=-1.05+k*.7; cyl(.14,.12,(x,-.0,1.65),st,rot=(math.pi/2,0,0)); cyl(.11,.2,(x,-.02,1.65),M('kn%d'%k,(.8,.2,.03) if k%2 else (.05,.5,.15),em=(1,.2,.02) if k%2 else (.05,1,.25),es=1.6),rot=(math.pi/2,0,0))
    light('AREA',(-3,-4,4),160,(1,.85,.7),2,(0,0,0)); light('AREA',(3,-4,-2),110,(1,.4,.12),2,(0,0,0)); return tx[0],N
def fmt(n): return f'{int(n):,}'.replace(',','.')
def s06():
    tx,N=gauge()
    def u(x,t): v=lerp(11.6,12.4,ease(x*1.3)); tx.body=f'{v:.1f}'.replace('.',','); N[0].rotation_euler[1]=-1+x*2; N[1].rotation_euler[1]=.6+.2*math.sin(t*22); cam(vl((.9,-6.2,.6),(.3,-4.9,.5),ease(x)),(0,0,.1),32,shake=.09,t=t,roll=.04)
    return u
def s07():
    T,R,D,m=tun('tief',(1,.6,.35),420,hotd=0); b=[k for k in bpy.data.materials if k.name.startswith('steel')][0].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.14,.01,1); L=debris(M('funk',(1,.5,.1),em=(1,.4,.06),es=9),60,5,.015,.04)
    def u(x,t): T.location=(0,0,t*4-6); D.rotation_euler[2]=-t*17; b.inputs['Emission Strength'].default_value=1.1*.5*ease(x*1.2)**1.3; fly(L,t+.4,(0,-.2,-2.2),7,.2); cam(vl((1.9,-5.0,-3.6),(1.1,-4.2,-3.1),ease(x)),(0,0,-1.3),32,shake=.12,t=t)
    return u
def s08():
    hold=[0]
    def sq(r,z): 
        q=math.exp(-((z-4.9)/1.5)**2)+math.exp(-((z-8.4)/1.4)**2); return r-q*1.25*hold[0]
    T,R,D,m=tun('tief',(1,.65,.4),620); hold[0]=1; T.location=(0,0,-500)
    states=[]
    for h in np.linspace(0,1,7): hold[0]=float(h); q=section('tief',squeeze=sq,z0=-14,z1=24)[0]; states.append(q)
    def u(x,t):
        i=min(6,int(ease(x*1.05)*6.99))
        for k,q in enumerate(states):
            for c in q.children: c.hide_render=(k!=i)
        D.rotation_euler[2]=-t*12; R.location=(0,0,-.5-x*.8); cam(vl((.5,-13,5),(.2,-10.5,4.6),ease(x)),(0,0,2.8),30,shake=.08,t=t)
    return u
# ---- Kabine
def cabin(mood='ok',glow=(1,.3,.06),ge=5,ke=70,helmet=True):
    world((.02,.022,.03),(.03,.03,.045),1); w=M('wand',(.3,.31,.32),(.24,.25,.27),5,.5,.4,bump=.1); d=M('wd',(.04,.045,.05),rough=.5,metal=.5); st=M('st',(.5,.5,.52),rough=.3,metal=1)
    v=[];f=[];n=24
    for i in range(2):
        for k in range(n+1): a=math.pi*k/n; v.append((3.0*math.cos(a),2.6*math.sin(a)-.4,-4+8*i))
    for k in range(n): f.append((k,k+1,n+1+k+1,n+1+k))
    C=empty(); mesh('wand',v,f,w,parent=C)
    for k in range(1,8): a=math.pi*k/8; limb((2.92*math.cos(a),2.52*math.sin(a)-.4,-4),(2.92*math.cos(a),2.52*math.sin(a)-.4,4),.06,d,C)
    for s in(-1,1):
        torus(.55,.1,(s*1.42,1.5,.55),st,C,(math.pi/2,0,-s*.55)); cyl(.55,.05,(s*1.42,1.5,.55),M('fen',(.02,.01,.005),em=glow,es=ge),C,(math.pi/2,0,-s*.55))
    for z in(-.6,1.75): limb((-2.6,.7,z),(2.6,.7+.0,z),.07,M('lt%s'%z,(1,.8,.6),em=(1,.75,.5),es=.0),C) if 0 else None
    box((1.5,.35,2.0),(0,.85,-1.0),d,C,bev=.15); box((.8,.3,.55),(0,.75,.3),d,C,bev=.12)
    for i in range(6): cyl(.05,.05,(-2.0+.0*i,.9,1.7-i*.22),M('k%d'%i,(1,.3,.05),em=(1,.3,.03) if i%2 else (.1,1,.3),es=4),C,(math.pi/2,0,.9))
    P=person(mood=mood,helmet=helmet)
    light('AREA',(-2.2,-3.4,2.2),ke,(1,.88,.74),1.6,(0,0,-.1)); light('AREA',(2.6,-1.6,-.6),ke*.9,glow,1.2,(0,0,0)); light('AREA',(1.4,1.8,2.4),ke*.8,COOL,1,(0,0,0)); light('POINT',(0,1.2,2),25,(1,.8,.6),.4)
    return P,C
def look(P,x,z):
    for e in P['eyes']: e.rotation_euler=(-z,0,x)
def pose(P,l=(0,0),r=(0,0)):
    (a,e),(b,g)=P['arms']; a.rotation_euler=(l[0],l[1],0); b.rotation_euler=(r[0],-r[1],0)
def s09():
    P,C=cabin('scared'); pose(P,(-1.0,.1),(-1.0,.1))
    def u(x,t): P['head'].rotation_euler=(.05,0,.28*math.sin(t*7)); look(P,.35*math.sin(t*7+.5),.05); P['root'].location=(.02*math.sin(t*60),0,.02*math.sin(t*47)); cam(vl((.35,-4.1,.1),(.15,-3.2,.05),ease(x)),(0,0,-.12),38,shake=.12,t=t)
    return u
def s10():
    T,R,D,m=tun('tief',(1,.75,.5),900); L=debris(M('funk',(1,.5,.1),em=(1,.45,.08),es=10),80,8,.015,.05)
    def u(x,t): T.location=(0,0,t*7-6); D.rotation_euler[2]=-t*24; fly(L,t+.5,(0,-.4,-2.2),2,.2); cam(vl((-2.2,-4.2,-5.4),(-1.0,-4.0,-4.8),ease(x)),(0,0,-.2),26,shake=.2,t=t,roll=.12)
    return u
def wallbreak(kind,glow,after):
    world((.5,.27,.15),(.3,.17,.1),.8); m=rmat(kind); rd=random.Random(3); L=[]
    for i in range(210):
        a=rd.uniform(0,6.283); r=7.6*math.sqrt(rd.random()); L.append((rock(rd.uniform(.6,1.1),(0,0,0),m,i,sub=3,amp=.5),a,r,rd.uniform(-.5,.5)))
    R,D=vehicle(); R.rotation_euler=(-math.pi/2,0,0); return m,R,D,L
def brk(L,t,R,D,p):
    for o,a,r,j in L:
        q=max(0,t-.12-r*.05); w=(3.6-r*.45); w=max(.25,w); o.location=((r+q*w*1.7)*math.cos(a),j-q*w*3.8,(r+q*w*1.7)*math.sin(a)-q*q*2.2); o.rotation_euler=(q*w*1.5,q*j*7,a)
    D.rotation_euler[2]=-t*24; R.location=(0,p,0)
def s11():
    m,R,D,L=wallbreak('tief',None,None); mesh('g',[(-30,12,-30),(30,12,-30),(30,12,30),(-30,12,30)],[(0,1,2,3)],m,False); light('POINT',(0,6,3),5000,(1,.7,.4),2); light('AREA',(-4,-9,5),1500,(1,.86,.7),4,(0,0,0)); light('POINT',(0,5,0),1500,(1,.6,.3),1); light('AREA',(0,-9,-1),500,(1,.9,.8),3,(0,0,0)); light('AREA',(5,-5,-3),500,(1,.4,.15),3,(0,0,0))
    def u(x,t): brk(L,t,R,D,lerp(4.5,-4.2,ease(x*1.1))); cam(vl((1.6,-10.5,-1.2),(1.0,-9.6,-.8),x),(0,0,.1),30,shake=.35*(1-x),t=t)
    return u
def s12():
    world((.35,.05,.01),(.02,.006,.006),.7); q=Sea(hot('lava',LAVA,.55,2.2),50,130,.4,2); R,D=vehicle(); light('AREA',(-5,-7,8),700,(1,.7,.45),4,(0,0,4)); rk=rmat('tief'); rd=random.Random(2)
    for i in range(16): a=rd.uniform(.2,2.95); r=rd.uniform(13,32); rock(rd.uniform(2,5.5),(r*math.cos(a),r*math.sin(a),0),rk,i,sub=3,amp=.55)
    light('POINT',(0,-2,.8),500,(1,.3,.05),1.5); m=bpy.data.materials['lava']
    def u(x,t): q.set(t*1.3); off(m,(t*.1,t*.06,0)); R.location=(0,0,lerp(5.4,4.0,ease(x))); R.rotation_euler=(.06*math.sin(t*5),.05*math.sin(t*4),0); D.rotation_euler[2]=-t*9; cam(vl((3.2,-12.5,3.6),(1.8,-10,3.0),ease(x)),(0,0,3.6),28,t=t,shake=.06)
    return u
def s13():
    u0=s12(); m=bpy.data.materials['lava']; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.13,.08,.06,1); lp=[o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='POINT']; R=[o for o in bpy.data.objects if o.name.startswith('body')][0].parent; q=0
    light('AREA',(5,-6,7),600,(1,.85,.7),4,(0,0,0))
    def u(x,t):
        u0(1,1.15+t*(1-x)*.6); k=(1-ease(x*1.5))**2; b.inputs['Emission Strength'].default_value=2.2*k; b.inputs['Roughness'].default_value=lerp(.35,.9,1-k); lp[0].data.energy=500*k; cam(vl((-2.6,-7.5,3.2),(-2.2,-6.6,2.4),x),(0,0,1.9),26,t=t,shake=.06); S().world.node_tree.nodes['Background'].inputs[1].default_value=.7*k+.3
    return u
def s14():
    T,R,D,m=tun('mantel',(1,.7,.45),700); L=debris(m,30,6,.05,.16)
    def u(x,t): T.location=(0,0,t*16-20); D.rotation_euler[2]=-t*22; fly(L,t+.4,(0,-.3,-1.6),5,.5); cam(vl((-4.5,-9.5,-4),(2.5,-9.5,3.5),ease(x)),(0,0,.4),28,shake=.12,t=t)
    return u
CUT=(-math.pi/2-1.05,-math.pi/2+.75)
def globe(ty=0):
    world((0,0,0),(0,0,0),0); stars(); E=earth(2,CUT); light('SUN',(-3,-8,5),3.2,(1,.95,.88),tgt=(0,0,0)); light('AREA',(6,-3,-4),200,(.5,.65,1),4,(0,0,0))
    tr=M('spur',(1,.9,.7),em=(1,.85,.6),es=6); d=ball(.06,(0,0,0),M('dot',(1,1,1),em=(.35,.85,1),es=14)); ri=torus(1,.06,(0,0,0),M('ring',(1,1,1),em=(.3,.8,1),es=7),rot=(math.pi/2,0,0)); c=cyl(.017,1,(0,0,0),tr,n=12)
    def put(z,t): fy=-(max(0,.41**2-z*z)**.5); d.location=(0,-.06+fy,z); q=(t*1.5)%1; ri.location=(0,-.08+fy,z); ri.scale=[.07+.22*q]*2+[.08]; L=2.0-z; c.location=(0,-.03,2.0-L/2); c.scale=(1,1,max(L,.01)); 
    return E,put
def s15():
    E,put=globe()
    def u(x,t): put(lerp(1.9,1.2,ease(x)),t); cam(vl((.8,-6.6,3.2),(.3,-4.4,2.5),ease(x)),vl((0,0,.4),(0,0,1.15),ease(x)),36)
    return u
def s16():
    m,R,D,L=wallbreak('mantel',None,None); light('AREA',(-4,-9,4),900,(1,.75,.5),4,(0,0,0)); light('POINT',(0,5,0),6000,(1,.5,.12),1.5); g=mesh('g',[(-30,14,-30),(30,14,-30),(30,14,30),(-30,14,30)],[(0,1,2,3)],hot('hg',IRON,.15,1.7),False); light('AREA',(5,-5,-3),400,(1,.4,.1),3,(0,0,0))
    def u(x,t): brk(L,t+.05,R,D,lerp(4.6,-4,ease(x))); cam(vl((-1.8,-11.5,1.6),(-1.0,-10.2,.8),x),(0,0,0),28,shake=.4*(1-x),t=t)
    return u
def ironworld(): world((.95,.22,.02),(.16,.018,.003),1.0)
def s17():
    ironworld(); q=Sea(hot('iron',IRON,.35,1.4,metal=.3),70,150,.9,5); R,D=vehicle(); light('AREA',(-6,-8,9),700,(1,.75,.5),4,(0,0,4)); m=bpy.data.materials['iron']; L=debris(M('tr',(1,.5,.1),em=(1,.5,.1),es=5),70,4,.06,.22)
    def u(x,t):
        z=lerp(11,1.6,x**1.4); q.set(t*1.6); off(m,(t*.12,t*.1,0)); R.location=(0,0,z); R.rotation_euler=(.12,.18*x,0); D.rotation_euler[2]=-t*12; fly(L,max(0,t-.72) if t>.72 else 0,(0,0,0.2 if t>.72 else -30),12,.8); cam(vl((4,-16,5),(2.5,-12.5,3.4),ease(x)),(0,0,lerp(6.5,3,x)),26,t=t,shake=.08)
    return u
def s18():
    P,C=cabin('scared',(1,.4,.07),9,55); pose(P,(-.9,.25),(-.9,.25))
    def u(x,t): P['head'].rotation_euler=(-.08,0,lerp(.35,.1,ease(x))); look(P,lerp(.4,.1,ease(x)),.1); P['root'].rotation_euler=(0,.06*math.sin(t*3),0); cam(vl((-.7,-3.6,.0),(-.45,-2.9,.05),ease(x)),(0,0,-.02),40,t=t,shake=.03)
    return u
def coreball(r,loc,seg=128):
    m=M('kern',(.55,.36,.22),(.85,.62,.4),1.4,.3,1,bump=.7,crack=((1,.33,.04),1.6,.035,.5)); return ball(r,loc,m,seg=seg),m
def s19():
    ironworld(); q=Sea(hot('iron',IRON,.22,1.4,metal=.3),110,130,1.1,5); b,m=coreball(11,(0,42,-4)); R,D=vehicle(); R.scale=[.7]*3; light('SUN',(-6,-9,8),3.0,(1,.8,.6),tgt=(0,20,0)); mi=bpy.data.materials['iron']
    def u(x,t): q.set(t*1.2); off(mi,(t*.1,t*.08,0)); b.location=(0,42,lerp(-7,9.5,ease(x))); b.rotation_euler=(0,0,t*.12); R.location=(-2.4,9,6.5+.2*math.sin(t*3)); R.rotation_euler=(-1.15,0,0); D.rotation_euler[2]=-t*12; cam(vl((1.6,-9,6.5),(.8,-5,7.4),ease(x)),(0,30,8.2),30,t=t,shake=.05)
    return u
def s20():
    ironworld(); b,m=coreball(30,(0,18,-27),192); R,D=vehicle(); light('SUN',(-6,-9,7),3.4,(1,.82,.62),tgt=(0,0,0)); light('POINT',(0,-1,1.6),500,(1,.5,.15),.7); L=debris(M('fk',(1,.5,.1),em=(1,.5,.1),es=9),60,9,.02,.06)
    def u(x,t): b.rotation_euler=(t*.05,0,0); R.location=(0,0,lerp(6.2,3.6,ease(x))); R.rotation_euler=(-.3,0,0); D.rotation_euler[2]=-t*20; cam(vl((3.4,-10,5.2),(2.4,-8.4,4),ease(x)),(0,0,3.0),28,t=t,shake=.06)
    return u
def twob():
    world((0,0,0),(.004,.004,.008),1); stars(300,300,3); m=M('kern',(.6,.38,.22),(.9,.62,.38),2.2,.32,1,bump=.7,crack=((1,.33,.04),1.7,.045,1.0)); m.node_tree.nodes['Principled BSDF']
    a=ball(1.5,(0,0,1.75),m,seg=96); s=ball(1.5,(0,0,-1.75),hot('sun',SUN,2.6,1.7,detail=8),seg=96); light('POINT',(0,-1.2,-1.75),500,(1,.6,.2),1.2); light('AREA',(-4,-6,5),500,(1,.8,.6),3,(0,0,1.5)); light('AREA',(5,-3,3),250,(1,.5,.2),3,(0,0,1.5)); return a,s
def s21():
    a,s=twob()
    def u(x,t): a.rotation_euler=(0,.1,t*.5); s.rotation_euler=(0,-.1,-t*.35); e=ease(x*1.5); s.location=(lerp(5,0,e),0,-1.75); cam(vl((0,-12,.2),(0,-10.6,0),x),(0,0,0),36,t=t,shake=.03)
    return u
def s22():
    a,s=twob(); s.location=(2.2,7,-1); s.scale=[2.6]*3; a.location=(-.55,0,.35); m=bpy.data.materials['sun']
    def u(x,t): a.rotation_euler=(0,.1,t*.5); s.rotation_euler=(0,0,-t*.2); off(m,(0,0,t*.06)); cam(vl((.8,-6.2,.6),(-.5,-5.4,.5),ease(x)),(.1,0,.2),30,t=t,shake=.03)
    return u
def s23():
    tx,N=gauge()
    def u(x,t): e=1-(1-min(1,x*1.18))**2.2; v=lerp(5150,6371,e); tx.body=fmt(v); N[0].rotation_euler[1]=-1.6+e*3; N[1].rotation_euler[1]=1-e*2+.15*math.sin(t*30)*(1-e); cam(vl((-1.1,-6.2,.2),(-.2,-4.7,.42),ease(x)),(0,0,.2),32,shake=.12*(1-e),t=t,roll=-.04)
    return u
def s24():
    T,R,D,m=tun('metall',(1,.8,.55),900); L=debris(M('fk',(1,.5,.1),em=(1,.55,.15),es=10),80,9,.015,.05)
    def u(x,t): e=1-(1-x)**2; T.location=(0,0,e*11-14); D.rotation_euler[2]=-e*18; fly(L,t+.4,(0,-.3,-2),5*(1-x),.3); cam(vl((2.8,-8,4.8),(1.2,-7.2,-.5),ease(x)),(0,0,.4),28,shake=.14*(1-x),t=t)
    return u
def floaters():
    st=M('stahl',(.6,.6,.62),rough=.25,metal=1); W=empty(); limb((0,0,-.35),(0,0,.35),.045,st,W); torus(.11,.045,(0,0,.44),st,W,(math.pi/2,0,0),24); torus(.09,.04,(0,0,-.42),st,W,(math.pi/2,0,0),24)
    B=empty(); cyl(.13,.1,(0,0,.18),st,B,n=6); cyl(.065,.36,(0,0,0),st,B); C=empty(); wm=M('tasse',(.8,.15,.05),rough=.25,clear=.6); cyl(.17,.36,(0,0,0),wm,C,bev=.08); torus(.1,.03,(.2,0,0),wm,C,(math.pi/2,0,0),24); K=[ball(r,(0,0,0),M('kaf',(.07,.025,.01),rough=.06)) for r in(.075,.05,.035,.06)]
    return W,B,C,K
def s25():
    P,C=cabin('scared',(1,.62,.25),6,75); h=[o for o in bpy.data.objects if o.name.startswith('helm')][0].parent; mw=h.location.copy(); W,B,Cu,K=floaters()
    def u(x,t):
        e=ease(t/1.9); P['root'].location=(0,0,.02+.2*e); P['root'].rotation_euler=(.12*e,.2*e,.1*math.sin(t)); P['head'].rotation_euler=(-.1,0,.25*math.sin(t*1.8)); look(P,.35*math.sin(t*2),.3); pose(P,(-.7-.3*e,.35+1.0*e),(-.6-.3*e,.35+1.1*e)); h.location=mw+Vector((.1*e,0,.75*e**1.3)); h.rotation_euler=(.3*e,-.5*e,0)
        W.location=(-.78+.05*t,-.5,-.75+.62*e+.08*t); W.rotation_euler=(t*1.1,t*.8,.4); B.location=(.72,-.7,-.75+.6*e+.08*t); B.rotation_euler=(t*2,.6,t*1.4); Cu.location=(.72,-.55,.4+.4*e); Cu.rotation_euler=(.5+t*.5,1.0+t*.6,0)
        for i,k in enumerate(K): k.location=(.45-.12*i+.05*math.sin(t*2+i),-.6-.05*i,.75+.13*i*e+.35*e-.1*(i%2)); k.scale=(1+.15*math.sin(t*6+i),1,1-.15*math.sin(t*6+i))
        cam(vl((-.2,-4.1,.25),(.25,-3.5,.4),ease(x)),(0,0,.3),34,t=t,shake=.03,roll=lerp(-.06,.12,ease(x)))
    return u
def s26():
    E,put=globe()
    def u(x,t): put(0,t); e=ease(x); cam(vl((.05,-2.1,.35),(1.1,-9.2,2.9),e**1.2),(0,0,0),34)
    return u
def s27():
    T,R,D,m=tun('metall',(1,.8,.55),900); L=debris(M('fk',(1,.5,.1),em=(1,.55,.15),es=10),90,11,.015,.05)
    def u(x,t): e=max(0,t-.35); a=e*e*9; T.location=(0,0,-14+e*e*3.2); D.rotation_euler[2]=-a; fly(L,t+.4,(0,-.3,-2.0) if e>.15 else (0,0,-60),4,.3); cam(vl((-1.7,-4.9,-3.4),(-2.2,-6.4,-2.2),ease(x)),(0,0,-.8),30,shake=.04+.1*min(1,e),t=t)
    return u
def s28():
    world((.02,.02,.03),(.03,.03,.045),1); p=M('pult',(.05,.055,.065),(.075,.08,.09),6,.45,.5,bump=.1); st=M('messing',(.75,.5,.2),(.6,.38,.14),6,.25,1); box((6,8,.4),(0,0,-.3),p,bev=.1); cyl(1.45,.4,(0,0,0),st,bev=.15,n=64); cyl(1.27,.44,(0,0,.0),M('zb',(.9,.86,.74),(.84,.78,.64),2,.5),n=64,bev=.02); dk=M('dk',(.02,.02,.025))
    for k in range(36): a=k*math.pi/18; q=.2 if k%9==0 else .1; box((q,.025 if k%9 else .05,.01),((1.18-q/2)*math.cos(a),(1.18-q/2)*math.sin(a),.225),dk,rot=(0,0,a),bev=0)
    N=empty((0,0,.3)); mesh('n1',[(0,.95,0),(-.14,0,0),(.14,0,0),(0,0,.06)],[(0,1,3),(0,3,2),(0,2,1)],M('rot',(.75,.03,.01),rough=.3),False,N); mesh('n2',[(0,-.95,0),(-.14,0,0),(.14,0,0),(0,0,.06)],[(0,3,1),(0,2,3),(0,1,2)],M('wei',(.35,.36,.4),rough=.3),False,N); cyl(.1,.12,(0,0,.02),st,N)
    light('AREA',(-3,-3,5),260,(1,.88,.72),2,(0,0,0)); light('AREA',(4,1,2),160,(1,.4,.1),2,(0,0,0))
    def u(x,t): N.rotation_euler=(.05*math.sin(t*20),.05*math.cos(t*17),t*4+t*t*15); cam(vl((.6,-3.4,4.4),(.2,-2.2,4.4),ease(x)),(0,0,0),34,t=t,shake=.06,roll=lerp(0,.3,x))
    return u
def s29():
    P,C=cabin('scared',(1,.55,.2),6,75,True); pose(P,(-.8,.7),(-.8,.7))
    def u(x,t): P['head'].rotation_euler=(.15,0,.2*math.sin(t*6)); look(P,.2*math.sin(t*6),-.35+.6*x); cam((0,-4.1,.1),(0,0,-.1),32,t=t,shake=.05,roll=math.pi*ease(x*1.15))
    return u
def s30():
    T,R,D,m=tun('mantel',(1,.75,.5),950,up=True); L=debris(m,40,12,.05,.16)
    def u(x,t): T.location=(0,0,-20-t*15); D.rotation_euler[2]=-t*22; fly(L,t+.4,(0,-.4,1.2),16,.6); cam(vl((2.4,-7.5,-6.5),(-1.2,-9,-3.5),ease(x)),(0,0,.4),26,shake=.14,t=t)
    return u
def s31():
    tx,N=gauge((.2,.75,1))
    def u(x,t): e=1-(1-min(1,x*1.35))**2.5; tx.body=fmt(lerp(9240,10000,e)); N[0].rotation_euler[1]=1.4-e; N[1].rotation_euler[1]=-1+e*2; k=1+.0*x; cam(vl((1.2,-6,.9),(0,-4.5,.42),ease(x)),(0,0,.25),32,shake=.12*(1-e),t=t,roll=.04*(1-x))
    return u
def s32():
    E,put=globe()
    def u(x,t): put(lerp(-.95,-1.139,ease(x*1.6)),t); cam(vl((1.4,-7.2,.4),(.5,-4.6,-1.5),ease(x)),vl((0,0,-.2),(0,0,-1.25),ease(x)),36)
    return u
def ocean(sun=(1,.72,.45)):
    world((1,.55,.28),(.12,.25,.55),1.0); w=M('wasser',(.004,.045,.075),rough=.12,bump=.9,scale=1.6,detail=8); q=Sea(w,170,220,.32,7); light('SUN',(-14,22,5),4.5,sun,tgt=(0,0,0)); light('AREA',(-6,-9,7),900,(1,.85,.7),5,(0,0,2)); return q,w
def s33():
    q,w=ocean(); im=M('fels',(.09,.08,.07),(.2,.17,.13),2,.9,bump=.8); gr=M('gruen',(.03,.1,.02),(.08,.16,.04),2,.9,bump=.6)
    for i,(x,y,r) in enumerate([(-9,48,7),(1,54,5),(-18,52,4.5)]): rock(r,(x,y,-.6),im,i,sub=4,amp=.6).scale=(1.3,1,.75)
    def u(x,t): q.set(t*1.5+3); off(w,(t*.4,t*.3,0)); cam(vl((0,-16,1.3),(1,-6,3.0),ease(x)),vl((-3,30,1.6),(-4,30,2.4),x),28,t=t,shake=.05)
    return u
def s34():
    P,C=cabin('smile',(.95,.4,.1),5,85); pose(P,(-1.0,.1),(-1.0,.1))
    def u(x,t):
        e=ease((x-.42)*3.4); a=lerp(.75,0,e); P['head'].rotation_euler=(lerp(0,-.05,e),0,a); look(P,lerp(.35,0,e),0); [setattr(b,'location',(b.location[0],b.location[1],b.location[2])) for b in P['brows']]; cam(vl((.1,-3.7,.05),(0,-2.9,.0),ease(x)),(0,0,-.05),40,t=t,shake=.03)
    return u
def s35():
    q,w=ocean(); R,D=vehicle(); R.rotation_euler=(math.pi,0,math.pi); fo=M('gischt',(.8,.9,.96),rough=.15); L=debris(fo,420,14,.03,.15,.08)
    def b(X,Y,t): r=np.hypot(X,Y); k=max(0,t-.25); return 1.6*np.exp(-r*r/5)*math.exp(-k*1.5)+.7*np.sin(r*2.2-k*9)*np.exp(-((r-k*6)/2.5)**2)*(k>0)
    def u(x,t):
        q.bump=lambda X,Y,_:b(X,Y,t); q.set(t*1.5); off(w,(t*.4,t*.3,0)); z=lerp(-4.2,9.5,1-(1-x)**1.9); R.location=(0,0,z); R.rotation_euler=(math.pi+.06*x,.1*x,math.pi); D.rotation_euler[2]=-t*22
        for o,a,v,vz,d,sp in L:
            k=t-.2-d*.7
            if k<0: o.location=(0,0,-60)
            else: r=.9+v*.75*k; o.location=(r*math.cos(a),r*math.sin(a),vz*1.35*k-6*k*k)
        cam(vl((2.6,-15,1.8),(1.6,-13,2.4),ease(x)),(0,0,lerp(1.8,5.6,ease(x))),26,t=t,shake=.1)
    return u
def render(name,frames,outdir,scale=100,samples=None):
    reset(); s=S(); s.render.resolution_percentage=scale
    if samples: s.cycles.samples=samples
    a,b=RNG[name]; u=globals()[name](); T=(b-a)/FPS
    for f in frames:
        i=f if isinstance(f,int) else round(f*(b-a-1)); p=f'{outdir}/{a+i:05d}.png'
        if os.path.exists(p) and os.path.getsize(p)>5000: continue
        u(i/max(1,b-a-1),i/FPS); s.cycles.seed=a+i; s.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p)
if __name__=='__main__':
    mode=sys.argv[1]; out=sys.argv[2]; os.makedirs(out,exist_ok=True); names=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3]!='all' else K
    for n in names:
        t=time.time()
        try:
            if mode=='test': fr=[float(q) for q in (sys.argv[4].split(',') if len(sys.argv)>4 else ['.6'])]; render(n,fr,out,60,8)
            else: render(n,list(range(RNG[n][1]-RNG[n][0])),out)
            print('OK',n,round(time.time()-t,1),flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print('FEHLER',n,e,flush=True)
