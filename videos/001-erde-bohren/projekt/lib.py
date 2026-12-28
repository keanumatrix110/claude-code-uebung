import bpy,math,random,numpy as np
from mathutils import Vector,Matrix,Euler,noise
sc=bpy.context.scene
def reset():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    r=sc.render; r.engine='CYCLES'; r.use_persistent_data=True
    c=sc.cycles; c.samples=10; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=4; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=4; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.use_light_tree=False; c.denoising_quality='FAST'; c.denoising_prefilter='FAST'; c.samples=8
    r.resolution_x=540; r.resolution_y=960; r.image_settings.file_format='PNG'; r.image_settings.compression=15
    sc.view_settings.view_transform='Khronos PBR Neutral'
    cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('cam',cd); link(co); sc.camera=co; cd.clip_end=3000; cd.clip_start=.02
    sc.world=bpy.data.worlds.new('w'); world((.02,.02,.03),(.02,.02,.03),1)
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def world(low,high,s=1):
    w=bpy.context.scene.world; w.use_nodes=True; n=w.node_tree; n.nodes.clear()
    out=n.nodes.new('ShaderNodeOutputWorld'); bg=n.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value=s
    tc=n.nodes.new('ShaderNodeTexCoord'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); rp=n.nodes.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].color=(*low,1); rp.color_ramp.elements[1].color=(*high,1); rp.color_ramp.elements[0].position=.0; rp.color_ramp.elements[1].position=.55
    l=n.links.new; l(tc.outputs['Generated'],sp.inputs[0]); l(sp.outputs[2],rp.inputs[0]); l(rp.outputs[0],bg.inputs[0]); l(bg.outputs[0],out.inputs[0])
def cam(loc,tgt,lens=35,roll=0,shake=0,t=0):
    c=bpy.context.scene.camera; loc=Vector(loc); tgt=Vector(tgt)
    if shake: loc=loc+Vector([shake*noise.noise(Vector((t*9,k*7.3,1))) for k in range(3)])
    q=(tgt-loc).to_track_quat('-Z','Y'); c.location=loc; c.rotation_mode='QUATERNION'; c.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion(); c.data.lens=lens
def dof(d,f=2.0):
    c=bpy.context.scene.camera.data; c.dof.use_dof=True; c.dof.focus_distance=d; c.dof.aperture_fstop=f
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
def vl(a,b,t): return [lerp(p,q,t) for p,q in zip(a,b)]
# --- Material
def M(name,col,col2=None,scale=3,rough=.5,metal=0,bump=0,em=None,es=0,crack=None,stretch=(1,1,1),clear=0,detail=5,rng=(.35,.65)):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N=t.nodes; l=t.links.new; b=N['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=clear
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    if col2 or bump or crack:
        tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.name='map'; mp.inputs['Scale'].default_value=stretch; l(tc.outputs['Object'],mp.inputs[0])
        no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=detail; no.inputs['Roughness'].default_value=.6; l(mp.outputs[0],no.inputs['Vector'])
        if col2:
            r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*col,1); r.color_ramp.elements[1].color=(*col2,1); r.color_ramp.elements[0].position=rng[0]; r.color_ramp.elements[1].position=rng[1]; l(no.outputs[0],r.inputs[0]); l(r.outputs[0],b.inputs['Base Color'])
        if bump:
            bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=min(1,bump); bp.inputs['Distance'].default_value=.15; l(no.outputs[0],bp.inputs['Height']); l(bp.outputs[0],b.inputs['Normal'])
        if crack: # (farbe, staerke, breite, skala)
            v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=crack[3]
            mx=N.new('ShaderNodeVectorMath'); mx.operation='ADD'; sm=N.new('ShaderNodeVectorMath'); sm.operation='SCALE'; sm.inputs['Scale'].default_value=.5/crack[3]*1.6
            l(no.outputs['Color'],sm.inputs[0]); l(mp.outputs[0],mx.inputs[0]); l(sm.outputs[0],mx.inputs[1]); l(mx.outputs[0],v.inputs['Vector'])
            mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0; mr.inputs['From Max'].default_value=crack[2]; mr.inputs['To Min'].default_value=crack[1]; mr.inputs['To Max'].default_value=0; mr.name='crack'
            l(v.outputs['Distance'],mr.inputs['Value']); l(mr.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(*crack[0],1)
            m.cycles.emission_sampling='NONE'
    return m
def hot(name,cols,scale=1.5,s=3,stretch=(1,1,1),base=(.05,.02,.01),detail=5,metal=0):
    """glühende Fläche, cols=[(pos,farbe)]; helle Farben leuchten stark"""
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N=t.nodes; l=t.links.new; b=N['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=.35; b.inputs['Metallic'].default_value=metal
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.name='map'; mp.inputs['Scale'].default_value=stretch; l(tc.outputs['Object'],mp.inputs[0])
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=detail; no.inputs['Distortion'].default_value=1.2; l(mp.outputs[0],no.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(cols): e.new(.5)
    for k,(p,c) in enumerate(cols): e[k].position=p; e[k].color=(*c,1)
    l(no.outputs[0],r.inputs[0]); l(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=s
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.1; l(no.outputs[0],bp.inputs['Height']); l(bp.outputs[0],b.inputs['Normal'])
    return m
LAVA=[(.40,(.012,.002,.001)),(.50,(.45,.03,.002)),(.58,(1,.16,.008)),(.72,(1,.5,.06))]
IRON=[(.32,(.35,.03,.002)),(.46,(.9,.13,.008)),(.58,(1,.34,.03)),(.74,(1,.68,.2))]
CORE=[(.3,(.9,.35,.08)),(.5,(1,.6,.2)),(.7,(1,.85,.5))]
SUN=[(.3,(.8,.1,.004)),(.5,(1,.3,.015)),(.7,(1,.62,.12))]
def off(m,v): m.node_tree.nodes['map'].inputs['Location'].default_value=v
# --- Mesh
def mesh(name,v,f,mat=None,smooth=True,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],f); me.update()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); link(o,parent)
    if mat: me.materials.append(mat)
    return o
def lathe(name,prof,mat,n=48,parent=None,fn=None,smooth=True):
    v=[];f=[]
    for i,(r,z) in enumerate(prof):
        for k in range(n):
            a=2*math.pi*k/n; rr=r*(fn(a,i/(len(prof)-1)) if fn else 1); v.append((rr*math.cos(a),rr*math.sin(a),z))
    for i in range(len(prof)-1):
        for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    return mesh(name,v,f,mat,smooth,parent)
def ball(r,loc,mat,parent=None,scale=(1,1,1),seg=32,rot=(0,0,0)):
    prof=[(math.sin(math.pi*i/(seg//2))*r+1e-5,-math.cos(math.pi*i/(seg//2))*r) for i in range(seg//2+1)]
    o=lathe('ball',prof,mat,seg,parent); o.location=loc; o.scale=scale; o.rotation_euler=rot; return o
def cyl(r,h,loc,mat,parent=None,rot=(0,0,0),n=32,bev=.12):
    b=min(bev*r,h*.3); o=lathe('cyl',[(1e-4,-h/2),(r-b,-h/2),(r,-h/2+b),(r,h/2-b),(r-b,h/2),(1e-4,h/2)],mat,n,parent,smooth=False); o.location=loc; o.rotation_euler=rot
    return o
def limb(a,b,r,mat,parent=None):
    a=Vector(a);b=Vector(b);d=b-a;h=d.length
    prof=[(math.sin(x)*r+1e-5,-math.cos(x)*r) for x in np.linspace(0,math.pi/2,6)]+[(math.sin(x)*r+1e-5,h-math.cos(x)*r) for x in np.linspace(math.pi/2,math.pi,6)]
    o=lathe('limb',prof,mat,18,parent); o.location=a; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
def box(s,loc,mat,parent=None,rot=(0,0,0),bev=.05):
    x,y,z=[k/2 for k in s]; v=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    o=mesh('box',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,False,parent); o.location=loc; o.rotation_euler=rot
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2
    return o
def torus(R,r,loc,mat,parent=None,rot=(0,0,0),n=48,k=12):
    v=[];f=[]
    for i in range(n):
        a=2*math.pi*i/n
        for j in range(k):
            b=2*math.pi*j/k; v.append(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b)))
    for i in range(n):
        for j in range(k): f.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
    o=mesh('torus',v,f,mat,True,parent); o.location=loc; o.rotation_euler=rot; return o
def empty(loc=(0,0,0),parent=None):
    o=bpy.data.objects.new('e',None); link(o,parent); o.location=loc; return o
def light(kind,loc,e,col=(1,1,1),size=1,tgt=None,parent=None):
    d=bpy.data.lights.new('l',kind); d.energy=e; d.color=col
    if kind=='AREA': d.size=size
    elif kind=='SUN': d.angle=.03
    else: d.shadow_soft_size=size
    o=bpy.data.objects.new('l',d); link(o,parent); o.location=loc
    if tgt is not None: o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y')
    return o
def rock(r,loc,mat,seed=0,parent=None,sub=2,amp=.35):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r)
    for v in bm.verts: v.co*=1+amp*noise.noise(v.co/r*1.3+Vector((seed*3.7,seed,0)))*1.6
    me=bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); me.materials.append(mat); o=bpy.data.objects.new('rock',me); link(o,parent); o.location=loc; return o
# --- Bohrfahrzeug, Spitze zeigt nach -Z, Fenster nach -Y
def vehicle(hotdrill=0,window=True):
    R=empty(); paint=M('paint',(.85,.23,.02),(.7,.17,.015),4,.32,.15,clear=.6); dark=M('dark',(.03,.032,.038),rough=.45,metal=.7); steel=M('steel',(.55,.56,.58),(.36,.37,.4),7,.28,1,bump=.15)
    if hotdrill: 
        b=steel.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.16,.01,1); b.inputs['Emission Strength'].default_value=hotdrill
    white=M('white',(.8,.78,.72),rough=.35)
    lathe('body',[(.86,-.1),(1.0,0),(1.03,.1),(1.03,2.2),(1.0,2.45),(.86,2.8),(.6,3.05),(1e-4,3.12)],paint,64,R)
    for z in (.12,2.25): torus(1.03,.07,(0,0,z),dark,R)
    lathe('band',[(1.035,1.86),(1.05,1.88),(1.05,2.02),(1.035,2.04)],white,64,R)
    for z in (.12,2.25):
        for k in range(16): a=k*math.pi/8; ball(.035,(1.1*math.cos(a),1.1*math.sin(a),z),steel,R,seg=8)
    for k in range(4):
        a=math.pi/4+k*math.pi/2; g=empty((0,0,0),R); g.rotation_euler=(0,0,a)
        box((.3,.34,1.7),(1.16,0,1.15),dark,g,bev=.1)
        for j in range(8): box((.1,.4,.1),(1.34,0,.42+j*.21),steel,g,bev=.02)
    cyl(.34,.5,(0,0,3.2),dark,R); cyl(.26,.2,(0,0,3.5),steel,R)
    if window:
        torus(.5,.085,(0,-1.0,1.15),steel,R,(math.pi/2,0,0)); cyl(.5,.06,(0,-.985,1.15),M('gl',(.25,.13,.05),em=(1,.72,.38),es=1.1,rough=.1),R,(math.pi/2,0,0))
        # kleine Figur hinter dem Glas (als Relief)
        sk=M('sk2',(.75,.45,.3),rough=.5); h=empty((0,-1.0,1.05),R); h.scale=(.36,.12,.36); ball(.62,(0,0,.05),sk,h); ball(.66,(0,.1,.28),M('hel2',(.95,.62,.03),rough=.3),h,(1,1,.75)); ball(.75,(0,.1,-.85),M('ja2',(.05,.16,.3)),h,(1.2,1,.7))
        for s in(-1,1): ball(.1,(s*.22,-.6,.02),dark,h)
    for s in(-1,1):
        cyl(.13,.16,(s*.62,-.82,.42),dark,R,(math.pi/2,0,s*.6)); cyl(.1,.18,(s*.63,-.84,.42),M('lamp',(1,1,1),em=(1,.9,.7),es=9),R,(math.pi/2,0,s*.6))
    D=empty((0,0,-.1),R); n=70; prof=[(1.12*(1-i/n)**.85+.01,-2.3*i/n) for i in range(n+1)]
    def fl(a,h):
        x=((a/(2*math.pi)*2+h*3.6)%1); return 1+.2*(x**1.5)*(1-h*.4)-.06
    lathe('drill',prof,steel,72,D,fl)
    return R,D
# --- Figur (Brustbild), blickt nach -Y
def person(parent=None,mood='ok',helmet=True):
    R=empty((0,0,0),parent); sk=M('skin',(.72,.41,.27),(.66,.35,.22),2.5,.48); sk.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.15
    ja=M('jacke',(.04,.13,.26),(.03,.1,.2),14,.8,bump=.25); hair=M('haar',(.05,.025,.012),(.1,.05,.025),20,.6,bump=.6,stretch=(1,1,.15)); wh=M('aug',(.9,.9,.9),rough=.08); ir=M('iris',(.07,.2,.26),rough=.1); bl=M('pup',(.004,.004,.004),rough=.05); lip=M('lip',(.5,.2,.16),rough=.5); mo=M('mund',(.09,.015,.015)); ye=M('helm',(.95,.6,.02),(.88,.52,.015),5,.3,clear=.5); dk=M('dk',(.03,.03,.035),rough=.4)
    H=empty((0,0,0),R)
    import bmesh
    bm=bmesh.new()
    for rr,lo,sca in((.5,(0,0,0),(.9,.96,1.1)),(.36,(0,-.1,-.3),(.95,.95,.8)),(.075,(0,-.51,-.1),(.9,1.1,1.1)),(.05,(0,-.485,-.02),(.8,1,2)),(.11,(-.45,.02,-.04),(.45,.8,1.2)),(.11,(.45,.02,-.04),(.45,.8,1.2))):
        bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=rr,matrix=Matrix.Translation(lo)@Matrix.Diagonal((*sca,1)))
    me=bpy.data.meshes.new('kopf'); bm.to_mesh(me); bm.free(); me.materials.append(sk); ko=bpy.data.objects.new('kopf',me); link(ko,H)
    rm=ko.modifiers.new('r','REMESH'); rm.mode='VOXEL'; rm.voxel_size=.018; rm.use_smooth_shade=True; sm=ko.modifiers.new('s','SMOOTH'); sm.iterations=9; sm.factor=.6
    ball(.5,(0,.06,.09),hair,H,(.96,1.0,1.08),40)
    eyes=[]; brows=[]
    for s in(-1,1):
        e=empty((s*.175,-.41,.05),H); ball(.098,(0,0,0),wh,e,(1,.8,1.05 if mood!='scared' else 1.25)); p=empty((0,0,0),e); ball(.054,(0,-.052,0),ir,p,(1,.6,1),20); ball(.029,(0,-.079,0),bl,p,(1,.5,1),16); eyes.append(p)
        lid=.115 if mood!='scared' else .15; b=limb((s*.08,-.485,.2+(.015 if mood=='scared' else 0)),(s*.27,-.42,.2+(-.03 if mood=='scared' else .0)),.026,hair,H); brows.append(b)
    if mood=='scared': ball(.085,(0,-.43,-.31),mo,H,(1,.5,1.25)); torus(.085,.02,(0,-.455,-.31),lip,H,(math.pi/2,0,0))
    elif mood=='smile':
        for k in range(8):
            a0=math.pi*(1.18+.08*k);a1=math.pi*(1.18+.08*(k+1)); q=lambda a:(.19*math.cos(a),-.475+.12*abs(math.cos(a))**2,-.2+.12*math.sin(a)); limb(q(a0),q(a1),.017,mo,H)
    else: limb((-.09,-.455,-.3),(.09,-.455,-.3),.018,lip,H)
    if helmet:
        hz=empty((0,.03,.2),H); lathe('helm',[(.53*math.cos(x),.46*math.sin(x)) for x in np.linspace(0,math.pi/2-.001,14)],ye,48,hz); torus(.53,.03,(0,-.02,0),ye,hz); ball(.3,(0,-.46,.0),ye,hz,(1,.65,.1)); cyl(.1,.1,(0,-.51,.17),dk,hz,(math.pi/2,0,0)); cyl(.075,.12,(0,-.515,.17),M('sl',(1,1,1),em=(1,.95,.8),es=5),hz,(math.pi/2,0,0))
        R['hz']=1
    limb((0,.03,-.72),(0,.02,-.35),.17,sk,R); ball(.6,(0,.08,-1.15),ja,R,(1.1,.68,.85),40); torus(.2,.07,(0,.03,-.68),ja,R)
    ball(.62,(0,.08,-1.65),ja,R,(.92,.62,1),40); limb((0,-.36,-.8),(0,-.36,-1.9),.018,dk,R)
    for s in(-1,1): box((.13,.03,1.0),(s*.3,-.33,-1.3),M('gurt%d'%s,(.9,.5,.02),rough=.5),R,(0.04,0,s*.1),bev=.01)
    arms=[]
    for s in(-1,1):
        A=empty((s*.6,.08,-.98),R); limb((0,0,0),(s*.12,-.02,-.6),.17,ja,A); E=empty((s*.12,-.02,-.6),A); limb((0,0,0),(0,-.5,-.05),.14,ja,E); ball(.14,(0,-.66,-.05),sk,E,(.9,1.1,.7),20)
        for k in range(4): limb(((k-1.5)*.055,-.74,-.04),((k-1.5)*.06,-.88,-.08),.032,sk,E)
        limb((-s*.1,-.62,0),(-s*.15,-.76,.05),.034,sk,E); arms.append((A,E))
    return dict(root=R,head=H,eyes=eyes,arms=arms,brows=brows)
# --- Tunnel
ROCKS={'granit':dict(col=(.16,.14,.13),col2=(.42,.36,.32),scale=1.6,rough=.85,bump=1),
 'tief':dict(col=(.07,.045,.04),col2=(.24,.14,.1),scale=1.3,rough=.85,bump=1),
 'mantel':dict(col=(.09,.04,.03),col2=(.24,.1,.05),scale=1.1,rough=.8,bump=1,crack=((1,.13,.008),1.6,.022,.38)),
 'metall':dict(col=(.45,.3,.2),col2=(.72,.52,.36),scale=2.2,rough=.32,metal=1,bump=.5,crack=((1,.36,.05),1.3,.02,.5))}
def rmat(k): return M(k,**ROCKS[k])
def tube(mat,r=1.75,z0=-30,z1=60,nz=240,n=72,half=False,seed=0,amp=.25,squeeze=None):
    v=[];f=[]; m=n if not half else n+1
    for i in range(nz+1):
        z=lerp(z0,z1,i/nz)
        for k in range(m):
            a=(2*math.pi*k/n) if not half else math.pi*k/n
            p=Vector((math.cos(a),math.sin(a),z*.55)); d=noise.noise(p*1.7+Vector((seed,0,0)))*amp+noise.noise(p*5)*amp*.35; rr=r+d
            if squeeze: rr=squeeze(rr,z)
            v.append((rr*math.cos(a),rr*math.sin(a),z))
    for i in range(nz):
        for k in range(n):
            k2=(k+1)%m; f.append((i*m+k,(i+1)*m+k,(i+1)*m+k2,i*m+k2))
    return mesh('tube',v,f,mat)
def section(kind,r=1.6,z0=-30,z1=60,squeeze=None,w=14):
    """aufgeschnittener Tunnel: halbe Röhre plus Schnittflächen links/rechts"""
    m=rmat(kind); T=empty(); a=tube(m,r,z0,z1,half=True,n=40,squeeze=squeeze,amp=.18); a.parent=T
    for s in(-1,1):
        v=[];f=[];nz=240;nx=14
        for i in range(nz+1):
            z=lerp(z0,z1,i/nz); p=Vector((s,0,z*.55)); e=r+noise.noise(p*1.7)*.18+noise.noise(p*5)*.063
            if squeeze: e=squeeze(e,z)
            for k in range(nx+1):
                x=e+(w-e)*(k/nx)**1.6; v.append((s*x,-.02+(noise.noise(Vector((x*.8,z*.8,3)))*.12 if k else 0),z))
        for i in range(nz):
            for k in range(nx):
                q=(i*(nx+1)+k,i*(nx+1)+k+1,(i+1)*(nx+1)+k+1,(i+1)*(nx+1)+k); f.append(q if s>0 else q[::-1])
        mesh('face',v,f,m,parent=T)
    return T,m
# --- Erde
def surfmat():
    m=bpy.data.materials.new('erde'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.55
    i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(DIR+'/earth.png'); t.links.new(i.outputs[0],b.inputs['Base Color']); return m
def earth(R=2,cut=None):
    """+Z ist Deutschland, -Z der Südpazifik. cut=(a0,a1) entfernt den Keil um -Y"""
    nlat,nlon=96,192; a0,a1=(cut if cut else (0,0)); v=[];uv=[];f=[]; span=2*math.pi-(a1-a0)
    for i in range(nlat+1):
        th=math.pi/2-math.pi*i/nlat
        for k in range(nlon+1):
            a=a1+span*k/nlon; v.append((R*math.cos(th)*math.cos(a),R*math.cos(th)*math.sin(a),R*math.sin(th))); uv.append((a/(2*math.pi)+.5,1-i/nlat))
    for i in range(nlat):
        for k in range(nlon): q=i*(nlon+1)+k; f.append((q,q+nlon+1,q+nlon+2,q+1))
    E=empty(); o=mesh('erde',v,f,surfmat(),parent=E); l=o.data.uv_layers.new()
    for lp in o.data.loops: l.data[lp.index].uv=uv[lp.vertex_index]
    if cut:
        m=bpy.data.materials.new('schnitt'); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links.new; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.7
        tc=N.new('ShaderNodeTexCoord'); ln=N.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(tc.outputs['Object'],ln.inputs[0]); dv=N.new('ShaderNodeMath'); dv.operation='DIVIDE'; dv.inputs[1].default_value=R; L(ln.outputs['Value'],dv.inputs[0])
        no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=5; no.inputs['Detail'].default_value=6; L(tc.outputs['Object'],no.inputs['Vector'])
        ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.03; L(no.outputs[0],ad.inputs[0]); sb=N.new('ShaderNodeMath'); sb.operation='SUBTRACT'; sb.inputs[1].default_value=.015; L(dv.outputs[0],sb.inputs[0]); L(sb.outputs[0],ad.inputs[2])
        def ramp(els):
            r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
            while len(e)<len(els): e.new(.5)
            for k,(p,c) in enumerate(els): e[k].position=p; e[k].color=(*c,1)
            L(ad.outputs[0],r.inputs[0]); return r
        c=ramp([(0,(.95,.8,.55)),(.188,(.95,.7,.4)),(.196,(.9,.3,.03)),(.538,(.8,.17,.01)),(.55,(.26,.06,.025)),(.8,(.3,.09,.035)),(.96,(.22,.1,.06)),(.985,(.3,.22,.16))])
        g=ramp([(0,(1,.75,.4)),(.188,(1,.6,.25)),(.196,(1,.26,.02)),(.538,(.75,.12,.005)),(.55,(.05,.006,.001)),(.8,(.008,.001,0)),(.96,(0,0,0)),(1,(0,0,0))])
        L(c.outputs[0],b.inputs['Base Color']); L(g.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.7
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.05; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
        for a in(a0,a1):
            n=96; vs=[(0,0,0)]+[(R*math.sin(math.pi*k/n)*math.cos(a),R*math.sin(math.pi*k/n)*math.sin(a),R*math.cos(math.pi*k/n)) for k in range(n+1)]
            mesh('schnitt',vs,[(0,k+1,k+2) for k in range(n)],m,False,E)
        # Kernkugel und Aussenkern plastisch
        ball(R*.1915,(0,0,0),hot('ik',CORE,3,1.6),E,seg=64)
    return E
def stars(n=500,R=400,seed=1):
    rd=random.Random(seed); v=[];f=[]
    for i in range(n):
        d=Vector((rd.gauss(0,1),rd.gauss(0,1),rd.gauss(0,1))).normalized(); s=rd.uniform(.2,.75); a=d.orthogonal().normalized(); b=d.cross(a); p=d*R; k=len(v); v+=[p+a*s,p+b*s,p-a*s,p-b*s]; f.append((k,k+1,k+2,k+3))
    return mesh('stars',v,f,M('st',(1,1,1),em=(1,1,1),es=2.5),False)
# --- Fläche mit Wellen
class Sea:
    def __init__(s,mat,size=60,n=150,amp=.35,seed=0,hole=None):
        s.n=n; g=np.linspace(-1,1,n+1); g=np.sign(g)*np.abs(g)**1.7*size; s.X,s.Y=np.meshgrid(g,g); s.amp=amp; r=np.random.default_rng(seed)
        s.w=[(r.uniform(.25,1.9),r.uniform(0,6.28),r.uniform(0,6.28),r.uniform(.8,2)) for _ in range(14)]
        v=np.stack([s.X.ravel(),s.Y.ravel(),0*s.X.ravel()],1); f=[(i*(n+1)+k,i*(n+1)+k+1,(i+1)*(n+1)+k+1,(i+1)*(n+1)+k) for i in range(n) for k in range(n)]
        s.o=mesh('sea',v,f,mat); s.bump=None
    def set(s,t):
        z=sum(s.amp/(k**.9)*.35*np.sin(k*(s.X*math.cos(a)+s.Y*math.sin(a))+p+t*w) for k,a,p,w in s.w)
        if s.bump: z=z+s.bump(s.X,s.Y,t)
        co=np.stack([s.X.ravel(),s.Y.ravel(),z.ravel()],1).astype(np.float32); s.o.data.vertices.foreach_set('co',co.ravel()); s.o.data.update()
