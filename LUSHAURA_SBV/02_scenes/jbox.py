"""보석함 SBV. 사용: python3 jbox.py --frames 0,40,100 --res 960x540 --samples 24 --out DIR [--hook B]"""
import sys, pathlib, argparse, cv2, numpy as np; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from lush import *
R=pathlib.Path(__file__).resolve().parents[1]; T=R/'01_textures/jbox'; mm=lambda *a:Vector(a)*MM
# 닫힌 상자 140 x 70 x 70 (몸체 67 + 발 3). 앞이 -Y. 경첩 축은 뒤쪽 가운데: 펼치면 두 상자 사이가 3mm (정면 사진)
S,HB,FT=70.0,67.0,3.0; AY=36.5; SLOT=((5.3,30.8),(35.4,61.3)); SX=(5.7,64.4)     # 서랍 구멍: 위에서 잰 높이, 옆에서 잰 폭
def gloss(name): 
    p=T/'black.png'; q=T/'zero.png'
    if not q.exists(): cv2.imwrite(str(p),np.full((8,8,3),11,np.uint8)); cv2.imwrite(str(q),np.zeros((8,8),np.uint8))
    return nacre_material(name,p,q,sat=1.05,gain=1.25,coat_rough=.07)
def nac(n): return nacre_material('n_'+n,T/f'{n}_art.png',T/f'{n}_nacre.png',sat=1.12,gain=1.25,coat_rough=.07)
def box(name,x0,x1,y0,y1,z0,z1,mat,b=.6,seg=3):
    V=[(x*MM,y*MM,z*MM) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; me=bpy.data.meshes.new(name); me.from_pydata(V,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(mat)
    o=link(bpy.data.objects.new(name,me)); m=o.modifiers.new('b','BEVEL'); m.width=b*MM; m.segments=seg; m.limit_method='ANGLE'; o.modifiers.new('w','WEIGHTED_NORMAL').keep_sharp=True
    for p in me.polygons: p.use_smooth=True
    return o
def decal(name,P,mat):
    """면 바로 위 0.03mm 에 놓는 문양 면. P: 왼위, 오위, 오아래, 왼아래 (mm)"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(c*MM for c in P[k]) for k in (3,2,1,0)],[],[(0,1,2,3)]); u=me.uv_layers.new()
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
    me.materials.append(mat); return link(bpy.data.objects.new(name,me))
def cyl(name,p0,axis,prof,mat,n=32):
    """prof: (축 방향 위치, 반지름)"""
    a=Vector(axis).normalized(); u=a.orthogonal().normalized(); v=a.cross(u); p0=Vector(p0)
    return loft(name,[[tuple(p0+a*h+(u*math.cos(2*math.pi*i/n)+v*math.sin(2*math.pi*i/n))*r) for i in range(n)] for h,r in prof],mat,smooth=40)
def half(sg,blk,sv):
    """한쪽 상자. sg=-1 왼쪽, +1 오른쪽. 서랍이 있는 면은 가운데(x=0) 쪽"""
    n='l' if sg<0 else 'r'; g=.2; xa,xb=(-S,-g) if sg<0 else (g,S); z=lambda d:FT+HB-d; P=[]
    body=box('body_'+n,xa,xb,-S/2,S/2,FT,FT+HB,blk,b=.9)
    for a,b in SLOT:      # 서랍 구멍
        c=box('cut',*sorted((sg*(-1),sg*62)),-S/2+SX[0]-0,-S/2+SX[1],z(b),z(a),blk,b=.01,seg=1); c.modifiers.clear(); c.hide_render=True; c.display_type='WIRE'
        m=body.modifiers.new('c','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'; body.modifiers.move(len(body.modifiers)-1,1); P.append(c)
    P.append(body); e=.9; X0,X1=xa+e,xb-e; Y=S/2-e; Zt=FT+HB+.03
    P.append(decal('top_'+n,[(X0,Y,Zt),(X1,Y,Zt),(X1,-Y,Zt),(X0,-Y,Zt)],nac('nabi_top_'+n)))
    yf=-S/2-.03; P.append(decal('front_'+n,[(X0,yf,FT+HB-e),(X1,yf,FT+HB-e),(X1,yf,FT+e),(X0,yf,FT+e)],nac('nabi_front_'+n)))
    if sg>0: xs=S+.03; P.append(decal('side_r',[(xs,-Y,FT+HB-e),(xs,Y,FT+HB-e),(xs,Y,FT+e),(xs,-Y,FT+e)],nac('nabi_side_r')))
    for x in (12,58):
        for y in (-24,24): P.append(box('foot',*sorted((sg*(x-4),sg*(x+4))),y-4,y+4,0,FT+.3,blk,b=.4))
    # 서랍: 열린 자세에서 정면이 되는 면은 +-X 쪽. 서랍 좌표는 (폭 w, 안쪽 깊이 d, 높이 h)
    D=[]; to=lambda w,d,h:((-d if sg<0 else d)+(-g if sg<0 else g),(w if sg<0 else -w),h)      # 펼치면 w 가 화면 왼->오
    red=plain_material('felt',(.31,.004,.007),rough=.95,spec=.08,grain=.7,grain_scale=2600)
    for (a,b),lv in zip(SLOT,('up','lo')):
        W2=(SX[1]-SX[0])/2-.85; zc=z(b)+.7; H=(b-a)-1.45; ZT=zc+H; dr=empty(f'd_{n}_{lv}'); Q=[]
        r=8.6; nd=7.9; prof=[(-W2,0),(W2,0),(W2,H),(r+.02,H)]+[(r*math.cos(t),H-nd*math.sin(t)) for t in [math.pi*i/24 for i in range(1,24)]]+[(-r-.02,H),(-W2,H)]
        # 앞판: 반원 홈이 있는 판. 앞면은 상자 면보다 0.5mm 안쪽
        V=[]; m=len(prof)
        for d in (.5,4.5): V+=[tuple(c*MM for c in to(w,d,zc+h)) for w,h in prof]
        F=[tuple(range(m)),tuple(reversed(range(m,2*m)))]+[(i,i+m,(i+1)%m+m,(i+1)%m) for i in range(m)]
        me=bpy.data.meshes.new('fp'); me.from_pydata(V,[],F); me.materials.append(blk); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
        o=link(bpy.data.objects.new('fp',me)); bv=o.modifiers.new('b','BEVEL'); bv.width=.35*MM; bv.segments=2; bv.limit_method='ANGLE'; bv.angle_limit=math.radians(40); Q.append(o)
        # 나비 문양: 홈을 피해 좌우로 나눠 붙인다 (57 x 24.6mm 텍스처의 일부)
        mt=nac(f'drawer_{n}_{lv}'); mid=zc+H/2
        for w0,w1 in ((-27.6,-r-1.2),(r+1.2,27.6)):
            q=[to(w0,.47,mid+11),to(w1,.47,mid+11),to(w1,.47,mid-11),to(w0,.47,mid-11)]; c=decal('bf',q,mt); u=c.data.uv_layers[0]
            for i,(w,h) in enumerate(((w0,-11),(w1,-11),(w1,11),(w0,11))): u.data[i].uv=((w+28.5)/57,(h+12.3)/24.6)
            Q.append(c)
        def slab(w0,w1,d0,d1,h0,h1,mat,b=.25):
            p,q_=to(w0,d0,0),to(w1,d1,0); Q.append(box('s',*sorted((p[0],q_[0])),*sorted((p[1],q_[1])),h0,h1,mat,b=b,seg=2))
        slab(-W2,-W2+3.2,4.4,58,zc,ZT-1.2,blk); slab(W2-3.2,W2,4.4,58,zc,ZT-1.2,blk); slab(-W2+3.2,W2-3.2,55,58,zc,ZT-1.2,blk); slab(-W2+3.1,W2-3.1,4.4,55.1,zc+.2,zc+2.6,red,b=.1)
        parent(Q,dr); dr['floor']=zc+2.6; dr['w']=1; D.append(dr); P.append(dr)
    piv=empty('piv_'+n,(0,AY,0))
    for o in P: 
        if o.parent is None: o.location=o.location-mm(0,AY,0); o.parent=piv
    return piv,D
def latch(rp,lp,sv):
    """앞쪽 가운데 잠금쇠: 공 손잡이 두 개와 나비 장식. 장식은 오른쪽 손잡이에 매달려 있다"""
    z=FT+HB*.53; kn=[(0,2.6),(.5,3.4),(1.6,3.45),(1.8,2.6),(2.6,2.4),(2.9,3.3),(3.8,3.75),(5.0,3.7),(6.1,3.1),(6.8,2.1),(7.15,1.0),(7.2,.2)]
    for x,p in ((-9.6,lp),(9.6,rp)): o=cyl('knob',(x,-S/2,z),(0,-1,0),kn,sv); o.location-=mm(0,AY,0); o.parent=p
    im=cv2.imread(str(T/'latch.png')); g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),3); m=(g>58).astype(np.uint8); m[:, :40]=0; m[:,530:]=0; m[555:]=0; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((21,21),np.uint8)); c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0].astype(float); k=np.ones(9)/9; c=np.stack([np.convolve(np.r_[c[-4:,i],c[:,i],c[:4,i]],k,'valid') for i in (0,1)],1)[::5]
    P=[((x-285)/40,(300-y)/40) for x,y in c]; P=P if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]))>0 else P[::-1]
    mt=metal_material('latchm',(.8,.79,.77),rough=.2); nt=mt.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(str(T/'latch.png')); t.extension='EXTEND'; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=1.35; h.inputs['Saturation'].default_value=.5; nt.links.new(t.outputs[0],h.inputs['Color']); nt.links.new(h.outputs[0],b.inputs['Base Color'])
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=2e-4; nt.links.new(t.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal'])
    pv=empty('latch',(9.6,-S/2-AY,z)); pv.parent=rp; L=[]
    for s,y in ((.97,-2.2),(1,-2.4),(1,-3.3),(.96,-3.6)): L.append([(x*s-9.6,y,w*s) for x,w in P])
    o=loft('butterfly',L,mt,uv=lambda c:((c.x+9.6)*40/600+285/600,1-(300-c.z*40)/600),smooth=40); o.parent=pv
    a=cyl('arm',(-9.6,-1.9,0),(1,0,0),[(-9.2,.7),(9.6,.7)],sv,12); a.parent=pv; return pv
def build_nabi():
    root=empty('nabi'); blk=gloss('gloss'); sv=metal_material('silver',(.83,.82,.80),rough=.12); lp,ld=half(-1,blk,sv); rp,rd=half(1,blk,sv); lt=latch(rp,lp,sv); H=[]
    for z0 in (FT+HB-21.5,FT+7.5):      # 경첩 두 개, 3마디씩
        for k in range(3): a=z0+k*5.0; H.append(cyl('hg',(0,AY,a),(0,0,1),[(0,1.25),(.12,1.45),(.3,1.5),(4.6,1.5),(4.78,1.45),(4.9,1.25)],sv))
    parent([lp,rp]+H,root); return dict(root=root,lp=lp,rp=rp,d=dict(l_up=ld[0],l_lo=ld[1],r_up=rd[0],r_lo=rd[1]),latch=lt)
def pose(N,deg,la=0,dr={}):
    """deg: 각 상자가 도는 각도. 왼쪽 -Z, 오른쪽 +Z. 돌면서 묶음이 앞뒤로 쏠리지 않게 중심을 맞춘다"""
    N['lp'].rotation_euler=(0,0,-math.radians(deg)); N['rp'].rotation_euler=(0,0,math.radians(deg)); a=math.radians(deg); N['root'].location=mm(0,-(AY-AY*math.cos(a)+35*math.sin(a))*.9,0)
    N['latch'].rotation_euler=(0,-math.radians(la),0)
    for k,o in N['d'].items(): v=dr.get(k,0); s=1 if k[0]=='l' else -1; o.location=mm(s*v,0,0)+mm(0,-AY,0)
MINI=dict(hak=(100,100,60),songhak=(110,75,60),mokdan=(135,90,55))
def build_mini(n):
    w,d,h=MINI[n]; root=empty('m_'+n); blk=gloss('g_'+n); s=.215 if n!='mokdan' else .33; P=[box('mb',-w/2,w/2,-d/2,d/2,.6,h*(1-s)-.12,blk,b=.8),box('ml',-w/2,w/2,-d/2,d/2,h*(1-s)+.12,h,blk,b=1.),box('mc',-w/2+1,w/2-1,-d/2+1,d/2-1,h*(1-s)-1,h*(1-s)+1,blk,b=.1)]
    e=1.; z=h+.03; P.append(decal('mt',[(-w/2+e,d/2-e,z),(w/2-e,d/2-e,z),(w/2-e,-d/2+e,z),(-w/2+e,-d/2+e,z)],nac('mini_top_'+n)))
    y=-d/2-.03; P.append(decal('mf',[(-w/2+e,y,h-e),(w/2-e,y,h-e),(w/2-e,y,.6+e),(-w/2+e,y,.6+e)],nac('mini_front_'+n))); parent(P,root); return root
def jewels(N):
    sv=metal_material('ring',(.92,.915,.90),rough=.36); d=N['d']['l_lo']; z=d['floor']; r=[(-1.9,8.6),(-1.7,9.3),(-.9,9.9),(0,10.05),(.9,9.9),(1.7,9.3),(1.9,8.6),(1.4,8.35),(0,8.25),(-1.4,8.35),(-1.9,8.6)]
    c=Vector((-25,3,z+1.95)); o=loft('ring',[[(c.x+rr*math.cos(2*math.pi*i/96),c.y+rr*math.sin(2*math.pi*i/96),c.z+h) for i in range(96)] for h,rr in r],sv,cap0=False,cap1=False,smooth=60); o.parent=d
    pm=plain_material('pearl',(.74,.69,.63),rough=.16,spec=.6,coat=.8); b=next(n for n in pm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Subsurface Weight'].default_value=.25; b.inputs['Subsurface Scale'].default_value=.002; b.inputs['Sheen Weight'].default_value=.2
    d=N['d']['r_up']; z=d['floor']
    for x,y,a in ((22,8,30),(27,-8,-50)):
        s=loft('pearl',[[(x+4.1*math.cos(t)*math.cos(2*math.pi*i/48),y+4.1*math.cos(t)*math.sin(2*math.pi*i/48),z+4.1+4.1*math.sin(t)) for i in range(48)] for t in [math.pi*(-.499+.998*k/24) for k in range(25)]],pm,smooth=80); s.parent=d
        q=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),-.12)); p=cyl('post',Vector((x,y,z+3.6))+q*3.7,q,[(0,1.7),(.5,1.7),(.55,.5),(9.0,.48),(9.4,.2)],sv,16); p.parent=d

# ---------- 공간: 늦은 오후 창빛, 베이지 가죽 ----------
SUN=Vector((-.60,-.42,.80)).normalized()
def leather():
    m=plain_material('leather',(.74,.565,.430),rough=.52,spec=.32); nt=m.node_tree; N,L=nt.nodes,nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); co=N.new('ShaderNodeTexCoord').outputs['Object']
    v=N.new('ShaderNodeTexVoronoi'); v.feature='SMOOTH_F1'; v.inputs['Scale'].default_value=620; v.inputs['Smoothness'].default_value=.6; L.new(co,v.inputs['Vector']); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=95; n.inputs['Detail'].default_value=4; L.new(co,n.inputs['Vector'])
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; L.new(n.outputs[0],a.inputs[0]); a.inputs[1].default_value=.9; L.new(v.outputs['Distance'],a.inputs[2]); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.38; bu.inputs['Distance'].default_value=1.6e-4; L.new(a.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); return m
def scene_common():
    reset(); set_world((1,.86,.72),.30); mesh('floor',[(-4,-4,0),(4,-4,0),(4,4,0),(-4,4,0)],[(0,1,2,3)],leather()); D={}
    s=bpy.data.lights.new('sun','SUN'); s.angle=math.radians(1.6); s.energy=4.0; s.color=(1,.87,.72); o=link(bpy.data.objects.new('sun',s)); aim(o,SUN*2,(0,0,0)); o.visible_glossy=False; D['sun']=o
    # 창틀 그림자: 뒤쪽은 비스듬한 그늘, 그 안에 가는 창빛 한 줄기
    mat=plain_material('sh',(.02,.02,.02)); q=.75; sh=lambda x,y:tuple(Vector((x,y,0))+SUN*(q/SUN.z)); D['shade']=[]
    for k,(a,b) in enumerate(((.150,.245),(.335,3.0))):
        o=mesh(f'shade{k}',[sh(x,y+x*.42) for x,y in ((-3,a),(3,a),(3,b),(-3,b))],[(0,1,2,3)],mat); D['shade'].append(o)
        for v in ('visible_camera','visible_glossy','visible_diffuse'): setattr(o,v,False)
    for n,sz,c in (('front',(.9,.45),(1,.93,.84)),('top',(.9,.7),(1,.95,.88)),('strip',(.016,.45),(1,.96,.90)),('strip2',(.016,.45),(1,.96,.90)),('glow',(.17,.5),(1,.96,.90)),('fc2',(.60,.17),(1,.97,.93)),('fcard',(1.5,.80),(1,.97,.93)),('fstrip',(.014,.40),(1,.97,.92)),('fglow',(.12,.42),(1,.97,.92))): D[n]=emit_card(n,sz,1,c); D[n].visible_diffuse=False; set_str(D[n],0)
    l=bpy.data.lights.new('fill','AREA'); l.size=.34; l.color=(1,.95,.88); l.energy=0; D['fill']=link(bpy.data.objects.new('fill',l)); D['fill'].visible_glossy=False
    return D
def set_str(o,v):
    o.hide_render=v<=0; e=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='EMISSION'); e.inputs[1].links[0].from_node.inputs[1].default_value=v
def refl(cam,p,n): d=(p-cam).normalized(); return d-2*d.dot(n)*n
def lit(o,cam,p,n,dist,v,roll=0,sc=None):
    if sc: o.scale=(1,1,1)
    aim(o,p+refl(cam,p,n)*dist,p,math.radians(roll)); set_str(o,v)
    if sc: o.scale=sc
def floor_card(D,y,v):
    """앞면은 위에서 내려다보면 바닥을 비춘다. 바닥 바로 위에 반사 전용 밝은 판을 눕혀 자개가 제 색으로 보이게 한다"""
    o=D['fcard']; o.location=mm(0,y-402,1); o.rotation_euler=(0,0,0); set_str(o,v)
def floor_line(D,cam,px,y,v,g):
    """앞면 위에서 x=px 인 세로 빛줄기로 보이는 바닥 위 띠"""
    m=Vector((cam.x,2*y*MM-cam.y,0)); p=mm(px,y,0); d=(p-m).normalized()
    for k,q,z in (('fstrip',v,2),('fglow',g,1.5)): o=D[k]; o.location=p+d*.205+mm(0,0,z); o.rotation_euler=(0,0,math.atan2(d.y,d.x)-math.pi/2); set_str(o,q)
UP=Vector((0,0,1)); FR=Vector((0,-1,0)); EXPO=.05
FL=.9   # 반사판과 빛줄기를 이 밝기(바닥과 비슷한 밝기) 아래로는 낮추지 않는다. 0까지 낮췄다가 끄면 반사가 바닥으로 바뀌는 순간 화면이 튄다
SHOTS=[(0,72),(72,156),(156,228),(228,288),(288,360)]; CUTB=24; _c={}
def setup(shot):
    if _c.get('shot')==shot: return
    global SUN; SUN=Vector((-.36,-.62,.80) if shot==4 else (-.60,-.42,.80)).normalized()   # 엔드카드만 해를 앞쪽으로 돌려 그림자가 글자 자리로 가지 않게 한다
    _c.clear(); _c['shot']=shot; _c['D']=scene_common(); N=_c['N']=build_nabi()
    if shot in (2,3,'B'): jewels(N)
    if shot==4:
        N['root'].location=mm(-130,-118,0)
        for n,x,y,r in (('hak',-168,86,12),('songhak',-26,100,2),('mokdan',134,92,-11)): m=build_mini(n); m.location=mm(x,y,0); m.rotation_euler=(0,0,math.radians(r))
        N['root'].rotation_euler=(0,0,math.radians(8))
    _c['cam']=make_camera()
def turn(u): return 90*ease(u)                      # 전체 여닫힘
def anim(f,fn):
    N=_c['N']; O=[N['lp'],N['rp'],N['latch'],N['root']]+list(N['d'].values())
    for g in (f-1,f+1,f):
        fn(g)
        for o in O: o.keyframe_insert('rotation_euler',frame=g); o.keyframe_insert('location',frame=g)
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
def fpos(N): return Vector((0,N['root'].location.y/MM+AY,0))    # 펼친 뒤 서랍 면의 y
def apply(f,hook='A'):
    i=next(k for k,(a,b) in enumerate(SHOTS) if a<=f<b); a,b=SHOTS[i]; t=(f-a)/(b-a-1); i='B' if i==0 and hook=='B' else i; setup(i)
    s=bpy.context.scene; s.cycles.seed=f; s.render.use_motion_blur=i in (0,1,2,3,'B') and not (i=='B' and f<CUTB); s.render.motion_blur_shutter=.5; D,N,cam=_c['D'],_c['N'],_c['cam']
    op=lambda g:turn((g-28)/92)
    if i==0 or (i=='B' and f<CUTB):
        if i==0: anim(f,lambda g:pose(N,op(g),90*ease((g-18)/13)))
        else: pose(N,0,0)
        c=set_camera(cam,(0,-10,33),lerp(520,500,ease(f/71)),0,24,70,shift=(0,-.050),fstop=32)
        dg=math.radians(op(f)) if i==0 else 0; x=lerp(-85,95,ease((f+4)/46)); p=mm(x,-35,38)
        k=1-ease((op(f) if i==0 else 0)/14); floor_card(D,-36,lerp(FL,1.15,k)); floor_line(D,c,x,-36,lerp(FL,6,k),lerp(FL,1.1,k)); lit(D['top'],c,mm(0,0,70),UP,.7,.42)
    elif i==1:
        anim(f,lambda g:pose(N,op(g),90)); y=fpos(N).y
        c=set_camera(cam,(0,-20,33),lerp(500,470,ease(t)),0,22,70,shift=(0,-.050),fstop=32)
        k=ease((op(f)-74)/16); floor_card(D,y-1,lerp(FL,1.15,k)); lit(D['top'],c,mm(0,0,70),UP,.7,.42); u=ease((f-106)/44); floor_line(D,c,lerp(-100,100,u),y-1,lerp(FL,6,k),lerp(FL,1.1,k))
    elif i==2 or i=='B':
        if i==2: q=lambda g:dict(l_lo=47*ease((g-162)/30),r_up=44*ease((g-184)/30)); e=ease((f-156)/60)
        else: q=lambda g:dict(l_lo=0,r_up=42*ease((g-CUTB-1)/20)); e=1
        anim(f,lambda g:pose(N,90,90,q(g))); y=fpos(N).y
        if i==2: c=set_camera(cam,(0,y+lerp(8,-6,e),lerp(36,34,e)),lerp(590,500,e),lerp(0,2,e),lerp(30,53,e),85,shift=(0,-.066),fstop=26,focus=(0,y-22,30))
        else: c=set_camera(cam,(0,-20,33),lerp(520,505,ease((f-CUTB)/36)),0,30,70,shift=(0,-.050),fstop=32)
        floor_card(D,y-1,1.15); lit(D['top'],c,mm(0,y+30,70),UP,.7,.42); D['fill'].data.energy=1.1; aim(D['fill'],mm(60,y-160,330),mm(0,y-20,20))
        if i=='B': floor_line(D,c,lerp(-90,90,ease((f-CUTB)/40)),y-1,6,1.1)
    elif i==3:
        q=lambda g:dict(l_lo=47*(1-ease((g-229)/16)),r_up=44*(1-ease((g-229)/16)))
        anim(f,lambda g:pose(N,90*(1-ease((g-240)/34)),90*(1-ease((g-270)/10)),q(g)))
        c=set_camera(cam,(0,-10,33),lerp(520,505,ease(t)),0,26,70,shift=(0,-.050),fstop=32); d=90*(1-ease((f-240)/34))
        k=max(1-ease((90-d)/14),1-ease(d/14)); floor_card(D,lerp(-36,fpos(N).y-1,d/90),lerp(FL,1.15,k)); lit(D['top'],c,mm(0,0,70),UP,.7,.42); k=1-ease(d/14); floor_line(D,c,lerp(-80,70,ease((f-264)/24)),-36,lerp(FL,6,k),lerp(FL,1.1,k)); D['fill'].data.energy=1.1*(1-ease((f-229)/17)); aim(D['fill'],mm(60,-230,330),mm(0,-60,20))
    elif i==4:
        pose_root=N['root'].location.copy(); pose(N,0,0); N['root'].location=pose_root
        c=set_camera(cam,(0,-10,34),lerp(1040,1022,ease(t)),0,35,70,shift=(0,-.028),fstop=36)
        floor_card(D,-160,1.0); D['fcard'].location=mm(-100,-562,1); lit(D['top'],c,mm(0,60,60),UP,.8,.6,sc=(1.7,1.3,1)); D['fc2'].location=mm(0,-62,1); set_str(D['fc2'],1.0); p=mm(lerp(-210,215,ease(.03+.85*t)),60,60); lit(D['strip'],c,p,UP,.5,5,8); lit(D['glow'],c,p,UP,.52,.9,8)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--frames',default='36'); ap.add_argument('--res',default='960x540'); ap.add_argument('--samples',type=int,default=48)
    ap.add_argument('--out',default=str(R/'03_frames/jbox')); ap.add_argument('--save'); ap.add_argument('--threads',type=int,default=0); ap.add_argument('--hook',default='A'); ap.add_argument('--every',default='0/1'); ap.add_argument('--expo',type=float,default=EXPO); ap.add_argument('--border'); ap.add_argument('--force',action='store_true')
    a=ap.parse_args(); res=tuple(map(int,a.res.split('x'))); out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True); fr=[]
    for p in a.frames.split(','): x=p.split('-'); fr+=range(int(x[0]),int(x[-1])+1)
    k,n=map(int,a.every.split('/')); fr=fr[k::n]
    for f in fr:
        p=out/f'{f:04d}.png'
        if p.exists() and not a.force: continue
        apply(f,a.hook); setup_render(res,a.samples,exposure=a.expo,threads=a.threads)
        if a.border: q=bpy.context.scene.render; q.use_border=q.use_crop_to_border=True; q.border_min_x,q.border_min_y,q.border_max_x,q.border_max_y=map(float,a.border.split(','))
        render(p)
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
