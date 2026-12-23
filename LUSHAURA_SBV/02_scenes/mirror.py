"""손거울 SBV. 사용: python3 mirror.py --frames 0,40,100 --res 960x540 --samples 24 --out DIR [--hook B]"""
import sys, pathlib, argparse, numpy as np; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from lush import *
R=pathlib.Path(__file__).resolve().parents[1]; T=R/'01_textures/mirror'
# 정면 사진 실측: 바깥 지름 1020px = 60mm (17px/mm). 닫힌 상태로 문양이 위, 경첩이 +Y
AX=(30.35,4.75); PR=26.0; NS=160
def circ(r,z,n=NS,cy=0): return [(r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n),z) for i in range(n)]
def lathe(name,prof,mat,cap0=False,cap1=False,uv=None,smooth=40): return loft(name,[circ(r,z) for r,z in prof],mat,cap0=cap0,cap1=cap1,uv=uv,smooth=smooth)
def plate(name,P,z0,z1,mat,b=.18):
    """외곽선 P(CCW)로 만든 얇은 금속판. 모서리를 살짝 둥글린다"""
    c=(sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P)); s=lambda k:[(x+(c[0]-x)*k,y+(c[1]-y)*k) for x,y in P]
    q=b/9; L=[(q,z0),(0,z0+b),(0,z1-b),(q*.35,z1-b*.35),(q,z1)]
    return loft(name,[[(x,y,z) for x,y in s(k)] for k,z in L],mat,smooth=40)
def spline(P,n=8):
    """지나는 점들을 잇는 부드러운 곡선"""
    o=[]
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for k in range(n):
            t=k/n; o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)))
    return o+[P[-1]]
def build_mirror(art='maehwa',inside=True):
    st=metal_material('steel',(.80,.79,.775),rough=.13); st2=metal_material('steel2',(.80,.79,.775),rough=.22,brush=.03)
    glass=metal_material('mirror',(.93,.94,.94),rough=.004); gap=metal_material('gap',(.10,.095,.09),rough=.35)
    root=empty('mirror'); hinge=empty('hinge',(0,*AX)); hinge.parent=root
    # --- 받침 쪽 (바닥에 닿는 무늬 없는 커버) ---
    low=[lathe('low',[(24.5,.25),(25.6,.02),(26.6,0),(27.3,.15),(27.9,.6),(28.6,1.7),(29.15,2.9),(29.45,3.5),(29.62,3.75),(29.66,4.0),(29.66,4.35),(29.6,4.52),(29.4,4.6),(28.1,4.6),(27.95,4.56),(27.88,4.45)],st),
         lathe('low_face',[(24.5,.25)],st2,cap0=True)]
    low+= [lathe('low_gap',[(27.88,4.45),(27.3,4.12)],gap),lathe('low_mirror',[(27.3,4.12),(27.12,4.3),(26.7,4.36)],glass,cap1=True)]
    # 경첩 쪽 어깨판과 걸쇠 옆 받침 장식 (사진에서 옮긴 윤곽)
    sh=[(-11.6,29.2),(-13.2,28.9),(-14.6,28.0),(-16.8,25.4),(-19.6,21.6)]; sh=spline(sh,6); P=sh+[(-10,20),(10,20)]+[(-x,y) for x,y in reversed(sh)]
    low.append(plate('shoulder',P,3.5,4.45,st))
    w=spline([(-19.4,-22.6),(-18.2,-24.8),(-15.9,-27.5),(-12.4,-30.6),(-10,-32.2),(-7.7,-32.75),(-6.0,-32.1),(-5.0,-30.7),(-4.1,-29.9),(-2.7,-29.6)],6)
    for s in (1,-1):
        q=[(s*x,y) for x,y in w]+[(s*-2.7,-26),(s*-16,-21)]; low.append(plate(f'wing{s}',q if s==1 else q[::-1],2.6,4.3,st,b=.42))
    parent(low,root)
    # --- 경첩 3마디 ---
    B=[]
    for k,(a,b) in enumerate(((-12.25,-6.1),(-5.95,5.95),(6.1,12.25))):
        L=[]
        for x,r in ((a,1.2),(a+.1,1.4),(a+.28,1.5),(b-.28,1.5),(b-.1,1.4),(b,1.2)): L.append([(x,AX[0]+r*math.cos(2*math.pi*i/40),AX[1]+r*math.sin(2*math.pi*i/40)) for i in range(40)])
        B.append(loft(f'barrel{k}',L,st,smooth=35))
    parent(B,root)
    # --- 문양 쪽 (경첩 축 기준). 2단 테두리 ---
    rel=lambda o:setattr(o,'location',(0,-AX[0]*MM,-AX[1]*MM))
    top=[lathe('up',[(27.88,5.05),(27.95,4.94),(28.1,4.9),(29.6,4.9),(29.86,4.98),(29.98,5.2),(30,5.5),(29.96,6.0),(29.75,6.5),(29.4,6.85),(28.95,7.02),(28.72,7.06),(28.6,7.16),(28.55,7.35),(28.52,7.75),(28.36,8.15),(28.0,8.45),(27.5,8.6),(27.0,8.62),(26.5,8.56),(26.2,8.42),(26.02,8.2),(25.98,7.9)],st)]
    top+=[lathe('up_gap',[(27.3,5.38),(27.88,5.05)],gap),lathe('up_mirror',[(26.7,5.14),(27.12,5.2),(27.3,5.38)],glass,cap0=True)]
    U=lambda c:((c.x+PR)/(2*PR),(c.y+PR)/(2*PR)); L=[]
    for i in (0,.05,.15,.3,.5,.75,1.05,1.4,1.9,2.6,3.6,5,7,9.5,12.5,16,20,24,25.9):
        t=min(i/2.2,1); L.append((PR-i,8.05+.55*math.sqrt(1-(1-t)**2)+.75*(1-((PR-i)/PR)**2)))
    top.append(lathe('panel',L,nacre_material('nacre_'+art,T/f'{art}_art.png',T/f'{art}_nacre.png',sat=1.15,gain=1.25),cap1=True,uv=U,smooth=70))
    # 경첩과 이어지는 짧은 판, 걸쇠
    top.append(plate('leaf',[(-5.8,27.6),(5.8,27.6),(5.8,30.2),(-5.8,30.2)],5.2,6.0,st,b=.15))
    k=empty('knob',(0,-29.6,6.2)); 
    kp=[loft('knob_a',[[(x*w,y,z) for x,y in ((-1,-28.9),(1,-28.9),(1,-31.0),(-1,-31.0))][::-1] for w,z in ((2.2,5.5),(2.35,5.65),(2.35,6.75),(2.2,6.9))],st),
        loft('knob_b',[[(x,y,z) for x,(y,z) in ((s*h,q) for q in ((-30.6,6.9),(-31.6,6.85),(-32.6,6.5),(-33.2,5.8),(-33.35,4.9),(-33.2,4.0),(-32.75,3.95),(-32.8,4.9),(-32.65,5.6),(-32.2,6.05),(-31.4,6.3),(-30.6,6.35)))] for s,h in ((-1,1.75),(-1,1.9),(1,1.9),(1,1.75))],st)]
    for o in kp: o.location=(0,29.6*MM,-6.2*MM); o.parent=k
    for o in top: rel(o)
    k.location=(0,(-29.6-AX[0])*MM,(6.2-AX[1])*MM); parent(top+[k],hinge)
    return root,hinge,k
def pose(hinge,knob,deg,k=0): hinge.rotation_euler=(-math.radians(deg),0,0); knob.rotation_euler=(math.radians(k),0,0)

# ---------- 공간: 아침 창가 ----------
LH=.24                                       # 잎이 떠 있는 거리: 그림자 가장자리의 부드러움
SUN=Vector((-.62,.50,.60)).normalized()      # 해가 있는 쪽 (왼쪽 뒤)
def flag(name,size,loc,target,v=.02):
    """금속에만 비치는 어두운 판: 은색에 명암을 준다"""
    o=emit_card(name,size,v,(1,.9,.8)); aim(o,loc,target); o.visible_diffuse=False; return o
def scene_common():
    reset(); w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; N,L=nt.nodes,nt.links; b=next(n for n in N if n.type=='BACKGROUND')
    g=N.new('ShaderNodeTexCoord').outputs['Generated']; sp=N.new('ShaderNodeSeparateXYZ'); L.new(g,sp.inputs[0]); r=N.new('ShaderNodeValToRGB'); L.new(sp.outputs[2],r.inputs[0])
    e=r.color_ramp.elements; e[0].position=0; e[0].color=(.20,.145,.11,1); e[1].position=1; e[1].color=(1,.93,.86,1)
    for p,c in ((.16,(.24,.175,.14,1)),(.36,(.62,.52,.45,1)),(.55,(.95,.87,.80,1))): q=e.new(p); q.color=c
    L.new(r.outputs[0],b.inputs[0]); b.inputs[1].default_value=.40
    fl=plain_material('floor',(.86,.68,.555),rough=.62,spec=.25,grain=.30,grain_scale=520)
    mesh('floor',[(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[(0,1,2,3)],fl); D={}
    s=bpy.data.lights.new('sun','SUN'); s.angle=math.radians(1.5); s.energy=4.2; s.color=(1,.90,.78); o=link(bpy.data.objects.new('sun',s)); aim(o,SUN*2,(0,0,0)); o.visible_glossy=False; D['sun']=o
    # 나뭇잎: 카메라와 반사에는 안 보이고 그림자만 떨어진다
    rng=np.random.default_rng(5); lv=empty('leaves'); mat=plain_material('leaf',(.02,.03,.02)); V=[];F=[]
    def put(pts): i0=len(V); V.extend(tuple(Vector((x,y,0))+SUN*LH) for x,y in pts); F.append(tuple(range(i0,i0+len(pts))))
    for x0,y0,deg,ln0,n in ((-.165,-.034,29,.118,11),(-.150,.060,6,.080,7),(.170,.052,166,.100,8)):
        a=math.radians(deg); X=lambda t:(x0+math.cos(a)*t*ln0-math.sin(a)*.018*math.sin(t*2.4),y0+math.sin(a)*t*ln0+math.cos(a)*.018*math.sin(t*2.4))
        for k in range(12):   # 줄기
            (xa,ya),(xb,yb)=X(k/12),X((k+1)/12); w=.0011*(1-.6*k/12); nx,ny=-(yb-ya),(xb-xa); q=math.hypot(nx,ny); nx,ny=nx/q*w,ny/q*w; put([(xa+nx,ya+ny),(xa-nx,ya-ny),(xb-nx,yb-ny),(xb+nx,yb+ny)])
        for k in range(n):    # 어긋나기 잎
            t=.10+.90*k/(n-1); cx,cy=X(t); la=a+((.95 if k%2 else -.95)+rng.normal()*.14)*(1-.75*(k==n-1)); ln=.025*(1-.30*t)*(1+rng.normal()*.10); wd=ln*.21
            f=[(ln*(j/9),wd*math.sin(math.pi*(j/9)**.75)) for j in range(10)]; pts=f+[(x,-y) for x,y in f[-2:0:-1]]
            put([(cx+x*math.cos(la)-y*math.sin(la),cy+x*math.sin(la)+y*math.cos(la)) for x,y in pts])
    me=bpy.data.meshes.new('leaves'); me.from_pydata(V,[],F); me.materials.append(mat); lo=link(bpy.data.objects.new('leafmesh',me)); lo.parent=lv; lv.location=(0,0,0)
    for k in ('visible_camera','visible_glossy','visible_diffuse'): setattr(lo,k,False)
    D['leaves']=lv
    sh=lambda x,y:tuple(Vector((x,y,0))+SUN*(.62/SUN.z*.75)); q=mesh('shade',[tuple(c for c in sh(x,y)) for x,y in ((-1.2,-.200),(1.2,.520),(1.2,2),(-1.2,2))],[(0,1,2,3)],mat)
    for k in ('visible_camera','visible_glossy','visible_diffuse'): setattr(q,k,False)
    D['top']=emit_card('top',(.7,.5),1.,(1,.97,.93),grad=(1.25,.55)); D['strip']=emit_card('strip',(.012,.34),8,(1,.98,.95)); D['glow']=emit_card('glow',(.13,.45),1.,(1,.98,.95)); D['disc']=emit_card('disc',(.3,.3),1.,(1,.98,.95))
    # 창: 거울 속에 비치는 네 칸 유리창과 잎 (거울이 거울로 읽히게). 가장자리까지 밝은 한 장의 그림이라 검은 빈틈이 없다
    for j in (1,2): D[f'win{j}']=win_card(f'win{j}')
    for k in ('top','strip','glow','disc'): D[k].visible_diffuse=False; set_str(D[k],0)
    D['f1']=flag('f1',(.35,.30),(.55,.10,.16),(0,0,0)); D['f2']=flag('f2',(.5,.22),(-.05,-.75,.10),(0,0,0)); D['w1']=emit_card('w1',(.30,.40),3.2,(1,.96,.90)); aim(D['w1'],(-.52,.18,.34),(0,0,0)); D['w1'].visible_diffuse=False
    return D
def set_str(o,v):
    o.hide_render=v<=0
    e=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='EMISSION'); e.inputs[1].links[0].from_node.inputs[1].default_value=v
def win_card(name,n=512):
    import cv2
    y,x=np.mgrid[0:n,0:n]/(n-1)*2-1; pane=np.ones((n,n)); 
    for c,w in ((x,.055),(y,.055)): pane*=np.clip((np.abs(c)-w)/.03,0,1)
    pane*=np.clip((.93-np.maximum(np.abs(x),np.abs(y)))/.03,0,1); lum=.62+pane*(.58+.26*(y*.6-x*.4))
    lf=np.zeros((n,n),np.uint8); g=np.random.default_rng(3)
    for k in range(26):
        t=k/25; cx,cy=int(n*(.02+.55*t)),int(n*(.98-.42*t+.10*math.sin(t*5))); cv2.ellipse(lf,(cx+int(g.normal()*12),cy+int(g.normal()*12)),(30,10),float(g.uniform(0,180)),0,360,255,-1,cv2.LINE_AA)
    lf=cv2.GaussianBlur(lf,(0,0),5)/255.; lum*=1-.38*lf; col=lum[...,None]*np.array((1,.935,.86)); col[...,1]+=.02*lf; lum=cv2.GaussianBlur(col.astype(np.float32),(0,0),3)
    im=bpy.data.images.new(name,n,n,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.dstack([lum,np.ones((n,n),np.float32)]).astype(np.float32).ravel())
    o=emit_card(name,(.66,.66),1); nt=o.data.materials[0].node_tree; e=next(q for q in nt.nodes if q.type=='EMISSION'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.links.new(t.outputs[0],e.inputs[0]); nt.links.remove(e.inputs[1].links[0]); e.inputs[1].default_value=1.
    o.visible_diffuse=False; o.hide_render=True; return o
def pane(d,c):
    x=Vector((0,0,1)).cross(c).normalized(); y=c.cross(x); u,v=d.dot(x),d.dot(y)
    if d.dot(c)<.8: return 0.
    q=.5+.5*math.sin(38*(u*.86+v*.5)+.5); q=q*q*(3-2*q); return (.62*q-.20)*math.exp(-((u*u+v*v)/.075)**2)
def dome(dirs):
    """열리는 컷 전용: 반사에만 보이는 고정된 밝은 돔. 뚜껑이 돌아도 거울 속 빛이 튀지 않는다. 다 열렸을 때 두 거울이 비추는 방향(dirs)에만 부드러운 창빛 무늬를 둔다"""
    m=bpy.data.materials.new('dome'); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); L.new(e.outputs[0],o.inputs[0]); a=N.new('ShaderNodeAttribute'); a.attribute_name='lum'; L.new(a.outputs['Color'],e.inputs[0])
    V=[];F=[];C=[];nu,nv=480,120
    for j in range(nv+1):
        for i in range(nu):
            q=2*math.pi*i/nu; h=math.pi/2*j/nv; d=Vector((math.cos(q)*math.cos(h),math.sin(q)*math.cos(h),math.sin(h))); V.append(tuple(d*2.2+Vector((0,0,-.02)))); l=.60+.07*math.sin(3.1*d.x+1.7*d.y+.6)+sum(pane(d,q0) for q0 in dirs); C.append((l,l*.955,l*.90,1))
    for j in range(nv):
        for i in range(nu): F.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
    o=mesh('dome',V,F,m); c=o.data.color_attributes.new('lum','FLOAT_COLOR','POINT')
    for k,x in enumerate(C): c.data[k].color=x
    for k in ('visible_camera','visible_diffuse','visible_shadow'): setattr(o,k,False)
    return o
def show(e,on): e.hide_render=not on
def window(e,cam,p,n,dist,roll=0): aim(e,p+refl(cam,p,n)*dist,p,math.radians(roll)); show(e,True)
def refl(cam,p,n):
    d=(p-cam).normalized(); return d-2*d.dot(n)*n
def lit(o,cam,p,n,dist,v,roll=0):
    """점 p(법선 n)에서 카메라로 거울 반사되는 자리에 판을 놓는다"""
    aim(o,p+refl(cam,p,n)*dist,p,math.radians(roll)); set_str(o,v)
UP=Vector((0,0,1)); mm=lambda *a:Vector(a)*MM
def drift(D,f):
    """바람: 15초 동안 아주 천천히 한 번만 흔들린다. 컷이 바뀌어도 이어진다"""
    s=math.sin(2*math.pi*f/360); D['leaves'].location=(.004*s+LV.get(_c['shot'],(0,0))[0],.0025*s+LV.get(_c['shot'],(0,0))[1],0); D['leaves'].rotation_euler=(0,0,math.radians(1.1*s))
EXPO=.0
LV={0:(.045,.035),'B':(.045,.035),1:(.030,.045),2:(0,.055),3:(-.040,.004),4:(-.030,.110)}   # 컷마다 잎 그림자를 자막 밖, 화면 안으로 옮긴 양 (m)
SHOTS=[(0,60),(60,132),(132,216),(216,276),(276,360)]; _c={}
FAN=[('mokdan',-98,-30,12),('kkotnabi',-70,30,8),('maehwa',0,33,0),('nabi',70,30,-8),('chochungdo',98,-30,-12)]   # x, y, 기울기. 아래 두 개 사이에 글자가 들어간다
def setup(shot):
    if _c.get('shot')==shot: return
    _c.clear(); _c['shot']=shot; D=scene_common(); _c['D']=D
    if shot==4:
        _c['m']=None
        for n,x,y,a in FAN:
            r=build_mirror(n)[0]; r.location=mm(x,y,0); r.rotation_euler=(0,0,math.radians(a))
    else: _c['m']=build_mirror('maehwa')
    if shot==3:
        c=plain_material('card',(.86,.83,.78),rough=.6,spec=.35,grain=.12,grain_scale=1800); P=lambda i:rrect(85.6,54,3.2,inset=i,step=4)
        o=loft('card',[[(x,y,z) for x,y in P(i)] for i,z in ((.12,0),(0,.1),(0,.66),(.12,.76))],c); o.location=mm(47,-6,0); o.rotation_euler=(0,0,math.radians(-7)); _c['m'][0].location=mm(-42,0,0)
    if shot==2:
        m=_c['m']; pose(m[1],m[2],open_c(1),0); bpy.context.view_layer.update(); c=mm(0,10,14)+Vector((math.sin(math.radians(-38))*math.cos(math.radians(36)),-math.cos(math.radians(-38))*math.cos(math.radians(36)),math.sin(math.radians(36))))*.5; n=(m[1].matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
        D['dome']=dome([(p+refl(c,p,q)*2.2).normalized() for p,q in ((mm(0,0,4.4),UP),(m[1].matrix_world@mm(0,-AX[0],0),n))]); D['f1'].hide_render=D['f2'].hide_render=D['w1'].hide_render=True
    _c['cam']=make_camera()
def open_c(t): return 4*ease((t-.10)/.07)+146*ease((t-.17)/.50)-2.5*math.sin(math.pi*min(max((t-.62)/.16,0),1))
def apply(f,hook='A'):
    i=next(k for k,(a,b) in enumerate(SHOTS) if a<=f<b); a,b=SHOTS[i]; t=(f-a)/(b-a-1); i='B' if i==0 and hook=='B' else i; setup(i)
    s=bpy.context.scene; s.cycles.seed=f; s.render.use_motion_blur=i==2; s.render.motion_blur_shutter=.5
    D,m,cam=_c['D'],_c['m'],_c['cam']; drift(D,f); top=mm(0,0,8.9)
    if i==0:      # 그림처럼 가득 찬 매화 -> 뒤로 빠지며 손거울
        e=1-(1-min(t/.62,1))**3; d=lerp(252,402,e)+6*t
        c=set_camera(cam,(lerp(4,0,e),lerp(0,-1,e),6),d,lerp(-6,-10,e),66,100,shift=(lerp(-.02,-.0,e),lerp(-.236,-.066,e)),fstop=40)
        lit(D['top'],c,top,UP,.55,1.5); x=lerp(-34,36,ease(.1+.8*t)); p=mm(x,0,8.9); lit(D['strip'],c,p,UP,.33,3.2,14); lit(D['glow'],c,p,UP,.35,.5,14)
    elif i==1:    # 옆으로 흐르며 빛 한 줄기
        e=ease(.05+.9*t); m[0].rotation_euler=(0,0,math.radians(lerp(9,-9,e)))
        c=set_camera(cam,(lerp(-4,4,e),-1,6),372,lerp(-26,-14,e),50,100,shift=(0,-.060),fstop=34)
        lit(D['top'],c,top,UP,.55,1.35); p=mm(lerp(-32,32,ease(.04+.9*t)),0,8.9); lit(D['strip'],c,p,UP,.33,6,16); lit(D['glow'],c,p,UP,.35,1.0,16)
    elif i==2:    # 걸쇠 -> 150도
        def P(g): u=(g-a)/(b-a-1); pose(m[1],m[2],open_c(u),-16*ease(u/.09)*(1-ease((u-.3)/.2)))
        for g in (f-1,f+1,f):
            P(g)
            for o in m[1:]: o.keyframe_insert('rotation_euler',frame=g)
        s.frame_set(f); bpy.context.view_layer.update()
        c=set_camera(cam,(0,10,14),lerp(512,494,ease(t)),-38,36,85,shift=(0,-.030),fstop=30,focus=(0,0,8))
        lit(D['top'],c,top,UP,.55,.55*(1-ease((t-.12)/.16)))
    elif i==3:    # 카드 옆, 위에서
        c=set_camera(cam,(3,-2,3),lerp(436,426,ease(t)),0,76,70,shift=(0,-.066),fstop=40)
        lit(D['top'],c,mm(-42,0,8.9),UP,.55,1.4); p=mm(lerp(-78,-6,ease(.05+.85*t)),0,8.9); lit(D['strip'],c,p,UP,.33,4,14); lit(D['glow'],c,p,UP,.35,.7,14)
    elif i==4:    # 5종 부채꼴, 빛이 차례로
        c=set_camera(cam,(0,0,5),lerp(684,674,ease(t)),0,66,85,shift=(0,-.048),fstop=40)
        D['top'].scale=(1.6,1.3,1); lit(D['top'],c,mm(0,8,8.9),UP,.6,1.4); D['top'].scale=(1.7,1.3,1); p=mm(lerp(-170,170,ease(.03+.80*t)),8,8.9); lit(D['strip'],c,p,UP,.33,5,8); lit(D['glow'],c,p,UP,.35,.8,8)
    elif i=='B':  # 가운데부터 바깥으로 켜진다
        c=set_camera(cam,(0,-1,6),lerp(426,418,ease(t)),0,72,100,shift=(0,-.062),fstop=40)
        lit(D['top'],c,top,UP,.55,.22); k=ease((f-3)/42); lit(D['disc'],c,top,UP,.40,lerp(.35,1.05,ease(f/22))); q=lerp(.10,2.4,k); D['disc'].scale=(q,q,1); D['top'].scale=(1.2,1.2,1)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--frames',default='36'); ap.add_argument('--res',default='960x540'); ap.add_argument('--samples',type=int,default=48)
    ap.add_argument('--out',default=str(R/'03_frames/mirror')); ap.add_argument('--save'); ap.add_argument('--threads',type=int,default=0); ap.add_argument('--hook',default='A'); ap.add_argument('--every',default='0/1'); ap.add_argument('--expo',type=float,default=EXPO); ap.add_argument('--border'); ap.add_argument('--force',action='store_true')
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
