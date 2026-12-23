"""명함케이스 SBV. 사용: python3 meishi.py --frames 36,200,330 --res 1920x1080 --samples 128 --out DIR [--neutral] [--save]"""
import sys, pathlib, argparse; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from lush import *
R=pathlib.Path(__file__).resolve().parents[1]; T=R/'01_textures/meishi'
# 정면 사진 실측 (12.88px/mm, 가로 92 기준)
W,D=92,57; YB,YF=28.5,-28.5; AX=(26.4,4.4); RA=2.1          # 경첩 축 (y,z), 뒤 말림 반지름
LID_F=-26.4; PAN=(88.2,50.3,.8,3.0)                         # 문양판 가로, 세로, 중심y, 모서리r
def build_case(art='unkaku',cards=True):
    steel=metal_material('steel',rough=.2,brush=.05,axis=0); inner=metal_material('inner',(.78,.78,.785),rough=.09); 
    paper=plain_material('paper',(.88,.87,.85),rough=.75,spec=.3,grain=.25,grain_scale=2500)
    root=empty('case'); hinge=empty('hinge',(0,*AX)); hinge.parent=root
    # --- 트레이 (바깥 벽 + 안쪽 바닥) ---
    def s01(x,a,b): return ease((x-a)/(b-a))
    def ht(y): return lerp(lerp(3.72,5.3,s01(y,-27.6,-25.2)),2.2,s01(y,22.5,24.2))
    def rr(y): return lerp(1.25,.18,s01(y,-28.2,-26.8))
    out=lambda i:rrect(W,D,2.2,inset=i,step=1.0)
    base=out(0)
    def ring(insf,zf): 
        ins=[insf(y) for _,y in base]; cache={}
        L=[]
        for k,(x,y) in enumerate(base):
            i=round(ins[k],3); 
            if i not in cache: cache[i]=out(i)
            L.append((*cache[i][k],zf(y)))
        return L
    loops=[ring(lambda y:.9,lambda y:0),ring(lambda y:.26,lambda y:.26),ring(lambda y:0,lambda y:.9)]
    for a in (0,22.5,45,67.5,90):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
        loops.append(ring(lambda y:rr(y)*(1-c),lambda y:ht(y)-rr(y)*(1-s)))
    th=lambda y:max(.45,rr(y)+.05)
    loops+=[ring(lambda y:th(y),lambda y:ht(y)-.12),ring(lambda y:th(y)+.02,lambda y:.62),ring(lambda y:th(y)+.12,lambda y:.5)]
    tray=loft('tray',loops,steel)
    # --- 앞 턱: 양쪽이 S 곡선으로 올라간다 (open.png) ---
    N=120; xs=[-45.2+90.4*i/N for i in range(N+1)]
    def ytop(x):
        a=abs(x); y=-20.5+6.2*ease((a-33.5)/8.5); e=45.2-a
        if e<1.8: y-=1.8-math.sqrt(max(0,1.8**2-(1.8-e)**2))
        return y
    top=[(x,ytop(x)) for x in xs]; botm=[(x,-27.3) for x in xs]
    def lipz(z,ins): return [(x*(1-ins/45.2),y,z) for x,y in botm]+[(x*(1-ins/45.2),y-ins,z) for x,y in reversed(top)]
    V=[];F=[];n=N+1
    for z,ins in ((3.40,.12),(3.48,0),(3.64,0),(3.72,.12)):
        V+=[tuple(c*MM for c in p) for p in lipz(z,ins)]
    m=2*n
    for k in range(3):
        for i in range(m): j=(i+1)%m; F.append((k*m+i,k*m+j,(k+1)*m+j,(k+1)*m+i))
    for i in range(N):
        a,b=i,i+1; c,d=m-1-i-1,m-1-i
        F.append((3*m+a,3*m+b,3*m+c,3*m+d)); F.append((a,d,c,b))
    lip=mesh('lip',V,F,metal_material('lipm',(.50,.505,.515),rough=.15),smooth=40)
    # --- 경첩 원통 3마디 ---
    parts=[tray,lip]
    for k,(a,b) in enumerate(((-45.3,-31.6),(-31.4,31.4),(31.6,45.3))):
        L=[]; 
        for x,r in ((a,1.25),(a+.12,1.44),(a+.3,1.5),(b-.3,1.5),(b-.12,1.44),(b,1.25)):
            L.append([(x,AX[0]+r*math.cos(2*math.pi*i/40),AX[1]+r*math.sin(2*math.pi*i/40)) for i in range(40)])
        parts.append(loft(f'barrel{k}',L,steel,smooth=35))
    parent(parts,root)
    # --- 뚜껑 (경첩 축 기준 좌표) ---
    lc=(AX[0]+LID_F)/2; lh=AX[0]-LID_F; ins=lambda i:rrect(91.4,lh,4.2,cy=lc,inset=i,step=1.0,rs=(4.2,.4))
    hole=lambda i:rrect(PAN[0],PAN[1],PAN[3],cy=PAN[2],inset=i,step=1.0)
    n0=len(ins(0)); 
    def match(P):  # 바깥 외곽과 구멍 외곽의 점 개수 맞추기
        Q=[]; per=[0]
        for i in range(len(P)): a,b=P[i],P[(i+1)%len(P)]; per.append(per[-1]+math.dist(a,b))
        return P,per
    # 점 개수가 다르므로 구멍도 같은 분할 수로 만든다
    def rr2(w,h,cy,i,rs): return rrect(91.4,lh,1,cy=cy,inset=0,step=1.0,rs=rs) 
    def outline(w,h,cy,rf,rb,i):
        W2,H2=w/2-i,h/2-i; seg=12; nx,ny=88,50; P=[]; arcs=[]
        for sx,sy,r,a0 in ((1,-1,rf,-90),(1,1,rb,0),(-1,1,rb,90),(-1,-1,rf,180)):
            q=min(max(r-i,.02),W2-1e-3,H2-1e-3)
            arcs.append([(sx*(W2-q)+q*math.cos(math.radians(a0+90*t/seg)),sy*(H2-q)+q*math.sin(math.radians(a0+90*t/seg))+cy) for t in range(seg+1)])
        for k in range(4):
            P+=arcs[k]; a,b=arcs[k][-1],arcs[(k+1)%4][0]; nn=ny if k%2==0 else nx
            P+=[(lerp(a[0],b[0],t/nn),lerp(a[1],b[1],t/nn)) for t in range(1,nn)]
        return P
    O=lambda i:outline(91.4,lh+i,lc+i/2,4.2,.4,i); H=lambda i:outline(PAN[0],PAN[1],PAN[2],PAN[3],PAN[3],i)
    rel=lambda P,z:[(x,y-AX[0],(z(y) if callable(z) else z)-AX[1]) for x,y in P]
    # 아래로 접힌 테두리: 앞은 4.45까지, 옆은 5.4, 뒤는 없음
    zb=lambda y:lerp(lerp(4.12,5.42,s01(y,-26.2,-22.5)),6.0,s01(y,19,22))
    frame=loft('lid_frame',[rel(H(.05),6.05),rel(H(-.02),6.33),rel(H(-.16),6.44),rel(H(-.42),6.5),rel(O(.62),6.5),rel(O(.3),6.44),rel(O(.09),6.28),rel(O(0),6.0),
        rel(O(0),lambda y:zb(y)+.1),rel(O(.1),zb),rel(O(.32),zb),rel(O(.42),lambda y:zb(y)+.1),rel(O(.45),5.97)],steel,cap0=False,cap1=False,smooth=50)
    lin=loft('lid_inner',[rel(O(.44),5.97)],inner,cap0=True,cap1=False)
    # 뒤쪽 말림
    pr=[]; 
    for a in [90,82,74,66,58,50,42,34,26,18,10]: pr.append((RA*math.cos(math.radians(a)),RA*math.sin(math.radians(a))))
    pi=[(y*(1-.42/RA),z*(1-.42/RA)) for y,z in reversed(pr)]; prof=pr+pi
    back=loft('lid_back',[[(x,y*s,z*s) for y,z in prof] for x,s in ((-45.7,.97),(-45.55,1),(45.55,1),(45.7,.97))],steel,smooth=35)
    # 손잡이: 사진처럼 S 곡선으로 좁아지고 아래로 말린다
    path=[(-26.0,6.25),(-26.8,6.25),(-27.6,6.17),(-28.4,5.92),(-29.1,5.45),(-29.6,4.85),(-29.95,4.1),(-30.15,3.3),(-30.3,2.7),(-30.55,2.35),(-30.85,2.25)]
    hw=[10.9,10.4,9.4,8.6,8.25,8.15,8.1,8.1,8.1,8.1,8.1]; NX=24; V=[];F=[]
    for (y,z),h in zip(path,hw):
        for i in range(NX+1): V.append((MM*h*(2*i/NX-1),MM*(y-AX[0]),MM*(z-AX[1])))
    for k in range(len(path)-1):
        for i in range(NX): a=k*(NX+1)+i; F.append((a,a+NX+1,a+NX+2,a+1))
    tab=mesh('tab',V,F,steel,smooth=60)
    sd=tab.modifiers.new('s','SOLIDIFY'); sd.thickness=.45*MM; sd.offset=-1
    bv=tab.modifiers.new('b','BEVEL'); bv.width=.14*MM; bv.segments=3; bv.limit_method='ANGLE'
    su=tab.modifiers.new('u','SUBSURF'); su.levels=su.render_levels=2
    # 문양판: 가장자리가 볼록하게 솟은 투명막
    U=lambda c:((c.x+PAN[0]/2)/PAN[0],(c.y+AX[0]-PAN[2]+PAN[1]/2)/PAN[1])
    L=[]
    for i in (.08,.12,.2,.32,.5,.75,1.05,1.4,1.8,2.4,3.2,5,8,12,16,20,23,24.8):
        t=min(i/1.9,1); z=6.28+.52*math.sqrt(1-(1-t)**2)+.10*(1-(1-min(i/25,1))**2); L.append(rel(H(i),z))
    panel=loft('panel',L,nacre_material('nacre_'+art,T/f'{art}_art.png',T/f'{art}_nacre.png',sat=1.4 if art=='sipjangsaeng' else 1.15),cap0=False,uv=U,smooth=60)
    parent([frame,lin,back,tab,panel],hinge)
    # --- 명함 10장: 전부 앞판(포켓) 아래에 들어 있다 (open.png). 맨 위 1장만 card_curve 로 움직인다 ---
    top=None
    if cards:
        for k in range(9):
            z=.52+k*.285; dx=[.05,-.08,.1,0,-.05,.07,-.1,.03,.06][k]
            P=lambda i:rrect(90.2,CD,.35,cy=CY0+CD/2,inset=i,step=20,seg=4)
            c=loft(f'card{k}',[[(x+dx,y,z+dz) for x,y in P(i)] for i,dz in ((.05,0),(0,.05),(0,.21),(.05,.26))],paper); c.parent=root
        n=72; V=[(x,0,0) for _ in range(n+1) for x in (-45.1,45.1)]*2; q=2*(n+1); F=[]
        for i in range(n): a=2*i; F+=[(a+q,a+1+q,a+3+q,a+2+q),(a,a+2,a+3,a+1),(a,a+q,a+2+q,a+2),(a+1,a+3,a+3+q,a+1+q)]
        F+=[(0,1,1+q,q),(q-2,2*q-2,2*q-1,q-1)]
        top=mesh('card9',[tuple(c*MM for c in v) for v in V],F,paper); top.parent=root; bend_card(top,0,0)
    return root,hinge,top
CD=52.3; CY0=-27.9; CZ=.52+9*.285; CT=.26          # 명함 깊이, 앞 끝 y, 맨 위 장의 바닥 z, 두께
LIPB=-14.0                                         # 앞판 양쪽 모서리가 끝나는 y: 여기까지는 앞판에 눌려 평평하다
def profile(yf,th,n=72):
    """명함 옆모습. 앞판 아래는 평평하고 그 뒤부터 th(rad)까지 휘어 올라간다"""
    s0=max(0,LIPB-yf); Lb=max(.6,38*math.sqrt(s0/(LIPB-CY0))); y,z=yf,CZ; P=[(y,z,0)]; h=CD/n
    for i in range(n):
        a=th*ease(((i+.5)*h-s0)/Lb); y+=h*math.cos(a); z+=h*math.sin(a); P.append((y,z,a))
    return P
def lid_gap(y,z,deg):
    """점에서 열린 뚜껑 안쪽 면까지의 거리(mm). 음수면 뚫은 것"""
    a=math.radians(deg); dy,dz=y-AX[0],z-AX[1]; return 1.57-(dy*math.sin(a)+dz*math.cos(a))
def card_state(e,deg):
    """e 0~1: 뒤가 먼저 들려 경첩을 넘고, 뒤로 빠지며 뚜껑에 기댄다"""
    yf=lerp(CY0,LIPB+.1,ease((e-.14)/.86)); lift=math.radians(10)*ease(e/.34)
    g=lambda th:(lambda q:lid_gap(q[0]-CT*math.sin(q[2]),q[1]+CT*math.cos(q[2]),deg))(profile(yf,th)[-1])-.25
    lo=lift
    if g(lift)<0:
        lo,hi=lift,math.radians(60)
        for _ in range(30):
            m=(lo+hi)/2; lo,hi=(m,hi) if g(m)<0 else (lo,m)
    return yf,lo
def bend_card(o,e,deg):
    P=profile(*(card_state(e,deg) if e>0 else (CY0,0))); co=[]
    for up in (0,CT):
        for y,z,a in P: co+=[(x*MM,(y-up*math.sin(a))*MM,(z+up*math.cos(a))*MM) for x in (-45.1,45.1)]
    for v,c in zip(o.data.vertices,co): v.co=c
    o.data.update(); return P
def pose(hinge,top,open_deg,e=0):
    hinge.rotation_euler=(-math.radians(open_deg),0,0)
    if top: bend_card(top,e,open_deg)

# ---------- 장면 ----------
def scene_common():
    s=reset(); set_world((.35,.45,.75),.01)
    fl=plain_material('floor',(.040,.043,.051),rough=.42,spec=.32,tint=(.72,.83,1),grain=.35,grain_scale=420)
    f=mesh('floor',[(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[(0,1,2,3)],fl)
    L={}
    L['top']=emit_card('top',(.9,.55),1.0,(.86,.92,1.0),grad=(1.25,.45))     # 금속과 문양판에 비치는 큰 확산면
    L['left']=emit_card('left',(.35,.6),7,(.80,.89,1.0))
    L['right']=emit_card('right',(.30,.6),3.2,(1.0,.93,.84))
    L['front']=emit_card('front',(1.4,.5),.6,(.9,.95,1.0),grad=(1.3,.4))
    L['strip']=emit_card('strip',(.013,.34),8,(1,.97,.92))                 # 문양 위를 지나가는 얇은 띠 (폭 방향으로 부드럽게 사라짐)
    L['glow']=emit_card('glow',(.15,.45),.9,(1,.98,.95))                    # 띠와 함께 움직이는 넓고 약한 빛: 자개만 깨어나고 검정은 유지
    ky=bpy.data.lights.new('key','AREA'); ky.shape='DISK'; ky.size=.10; ky.color=(1,.96,.90); ky.energy=0; L['key']=link(bpy.data.objects.new('key',ky)); aim(L['key'],(-.44,-.42,.21),(0,-.01,0))
    pl=bpy.data.lights.new('pool','AREA'); pl.shape='DISK'; pl.size=.16; pl.color=(.80,.89,1); pl.energy=.72; L['pool']=link(bpy.data.objects.new('pool',pl))
    L['pool'].visible_glossy=False; aim(L['pool'],(-.04,.09,.225),(.005,.01,0))
    aim(L['left'],(-.62,.05,.32),(0,0,0)); aim(L['right'],(.62,.18,.30),(0,0,0)); aim(L['front'],(0,-1.05,.12),(0,0,.06))
    return L
def place_top(L,cam,strength,h=.55,off=(0,0)):
    """문양판(수평)에서 카메라로 거울 반사되는 위치에 확산면을 둔다"""
    k=h/cam.z; aim(L['top'],(-cam.x*k+off[0],-cam.y*k+off[1],h),(0,0,0)); set_str(L['top'],strength)
def set_str(o,v):
    o.hide_render=v<=0
    nt=o.data.materials[0].node_tree; e=next(n for n in nt.nodes if n.type=='EMISSION'); e.inputs[1].links[0].from_node.inputs[1].default_value=v
def sweep(L,cam,px,power,h=.30,py=0,roll=14,glow=.17):
    """띠 조명의 거울상이 문양판의 x=px(mm) 를 지나게 한다"""
    k=h/cam.z; o=L['strip']; x,y=px*MM,py*MM
    loc=Vector((x+(x-cam.x)*k,y+(y-cam.y)*k,h)); aim(o,loc,(x,y,.0065),math.radians(roll)); set_str(o,power); aim(L['glow'],loc+Vector((0,0,.02)),(x,y,.0065),math.radians(roll)); set_str(L['glow'],power*glow)
EXPO=.2
HB=tuple(map(float,os.environ.get('HB','-54,50,26').split(',')))   # 훅 B: 카메라 방위, 고도, 뚜껑 각도
def reflect_at(cam,M,px,py=0):
    """문양판(행렬 M, 뚜껑 좌표) 위 점과, 카메라에서 봤을 때의 거울 반사 방향"""
    p=M@Vector((px*MM,(py-AX[0])*MM,(6.9-AX[1])*MM)); n=(M.to_3x3()@Vector((0,0,1))).normalized(); d=(p-cam).normalized()
    return p,(d-2*d.dot(n)*n)
def set_col(o,c):
    next(n for n in o.data.materials[0].node_tree.nodes if n.type=='EMISSION').inputs[0].default_value=(*c,1)
def mix(a,b,t): return tuple(lerp(x,y,t) for x,y in zip(a,b))
def key_pose(f,fn):
    """가동부만 180도 셔터 모션 블러: 앞뒤 프레임까지 키를 넣는다"""
    h,tp=_c['case'][1:]
    for g in (f-1,f+1,f):
        fn(g)
        for o in (h,):
            if o: o.keyframe_insert('location',frame=g); o.keyframe_insert('rotation_euler',frame=g)
    bpy.context.scene.frame_set(f)
SHOTS=[(0,60),(60,132),(132,228),(228,288),(288,360)]
_c={}
def setup(shot):
    if _c.get('shot')==shot: return
    _c.clear(); _c['shot']=shot; L=scene_common(); _c['L']=L; 
    if shot==3:
        _c['case']=(None,None,None)
        for k,n in enumerate(('songhak','unkaku','sipjangsaeng')): build_case(n,cards=False)[0].location=((k-1)*103*MM,0,0)
    else: _c['case']=build_case('unkaku',cards=shot in (2,'B'))
    if shot in (2,'B'): L['top2']=emit_card('top2',(.62,.5),1.2,(.92,.96,1.0),grad=(1.2,.6))
    _c['cam']=make_camera()
def lid_c(t): return 105*ease(t/.55)-2.0*math.sin(math.pi*min(max((t-.5)/.14,0),1))
def apply(f,hook='A'):
    i=next(k for k,(a,b) in enumerate(SHOTS) if a<=f<b); a,b=SHOTS[i]; t=(f-a)/(b-a-1); i='B' if i==0 and hook=='B' else i; setup(i)
    bpy.context.scene.cycles.seed=f; bpy.context.scene.render.use_motion_blur=i in (2,'B'); bpy.context.scene.render.motion_blur_shutter=.5
    L,(root,hinge,top),cam=_c['L'],_c['case'],_c['cam']
    if i==0:
        d=lerp(352,400,ease(.15+.85*t)); pose(hinge,top,0,0)
        c=set_camera(cam,(0,.5,6.5),d,-4,56,100,shift=(0,-.069),fstop=40)
        place_top(L,c,.60); sweep(L,c,lerp(-62,66,ease(.08+.86*t)),5)
    elif i==2:
        def P(g): u=(g-a)/(b-a-1); pose(hinge,top,lid_c(u),min(max((u-.58)/.32,0),1))
        key_pose(f,P)
        c=set_camera(cam,(0,-4,18),lerp(690,665,ease(t)),-30,33,85,shift=(.245,-.005),fstop=32,focus=(0,-18,6))
        k=.55/c.z; aim(L['top2'],(-c.x*k,-c.y*k,.55),(0,0,0)); set_str(L['top2'],.62)   # 닫혀 있는 첫 순간에도 문양이 살아 있게
        aim(L['top'],(-.55,.45,.62),(0,0,.02)); set_str(L['top'],1.0); set_str(L['right'],0); set_str(L['strip'],0); set_str(L['glow'],0); set_str(L['front'],.8); L['key'].data.energy=5.6; L['pool'].data.energy=.40
    elif i==1:   # 3/4. 바닥에 놓인 채 20도 돌며 빛의 색이 분홍에서 청록으로 (떠 보이지 않게 들어 올리지 않는다)
        e=ease(.06+.88*t); root.rotation_euler=(0,0,math.radians(lerp(11,-9,e)))
        c=set_camera(cam,(lerp(-5,5,e),.5,6.5),412,-24,50,85,shift=(0,-.066),fstop=40)
        col=mix((1,.74,.86),(.66,1,.96),e); set_col(L['top'],col); set_col(L['glow'],col)
        place_top(L,c,.62); sweep(L,c,lerp(46,-46,e),1.0,glow=.75); set_str(L['strip'],0)
    elif i==3:   # 3종. 빛 한 줄기가 셋을 이어 지나간다
        L['pool'].data.energy=1.5; L['pool'].location.z=.42
        c=set_camera(cam,(0,0,6),lerp(660,628,ease(t)),0,60,70,shift=(0,-.025),fstop=40)
        L['top'].scale=(1.5,1.2,1); place_top(L,c,.66); L['top'].scale=(1.5,1.2,1); sweep(L,c,lerp(-185,185,ease(.04+.92*t)),5)
    elif i=='B':   # 훅 B: 첫 1초 안에 열리고, 기운 뚜껑 바깥 문양이 빛을 받는다
        def P(g): pose(hinge,top,HB[2]*ease((g-1)/23))
        key_pose(f,P); bpy.context.view_layer.update()
        c=set_camera(cam,(0,2,14),lerp(490,508,ease(t)),HB[0],HB[1],85,shift=(0,-.085),fstop=36,focus=(0,0,14))
        place_top(L,c,.60); L['key'].data.energy=2.6*ease(f/20)
        M=Matrix.Translation(Vector((0,AX[0],AX[1]))*MM)@Matrix.Rotation(-math.radians(HB[2]),4,'X')
        p,r=reflect_at(c,M,0); aim(L['top2'],p+r*.55,p); set_str(L['top2'],.95)
        u=ease((f-18)/40); p,r=reflect_at(c,M,lerp(-60,60,u)); w=5*min(max((f-16)/8,0),1)
        for k,v in (('strip',w),('glow',w*.17)): aim(L[k],p+r*(.36 if k=='strip' else .38),p,math.radians(20)); set_str(L[k],v)
    elif i==4:
        pose(hinge,top,0,0)
        c=set_camera(cam,(0,0,6),lerp(452,447,ease(t)),-18,52,85,shift=(.203,.0),fstop=36)
        place_top(L,c,.72); sweep(L,c,lerp(-30,-8,t),3.5)
def neutral(art='unkaku'):
    """문양 검사용: 정면, 중립 조명"""
    L=scene_common(); build_case(art,cards=False); cam=make_camera(); set_world((1,1,1),1.0)
    for k in ('left','right','front'): set_str(L[k],0)
    set_str(L['strip'],0); set_str(L['glow'],0); c=set_camera(cam,(0,0,6),1623,0,89.9,600,fstop=64); bpy.data.objects['floor'].hide_render=True
    aim(L['top'],(0,0,3.2),(0,0,0)); L['top'].scale=(3,3,3); set_str(L['top'],0)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--frames',default='36'); ap.add_argument('--res',default='960x540'); ap.add_argument('--samples',type=int,default=48)
    ap.add_argument('--out',default=str(R/'03_frames/meishi')); ap.add_argument('--neutral'); ap.add_argument('--save'); ap.add_argument('--threads',type=int,default=0); ap.add_argument('--hook',default='A'); ap.add_argument('--every',default='0/1'); ap.add_argument('--border'); ap.add_argument('--expo',type=float); ap.add_argument('--force',action='store_true')
    a=ap.parse_args(); res=tuple(map(int,a.res.split('x'))); out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True)
    if a.neutral: neutral(a.neutral); setup_render(res if a.res!='960x540' else (1254,1254),a.samples,exposure=EXPO if a.expo is None else a.expo,threads=a.threads); render(out/f'neutral_{a.neutral}.png'); sys.exit()
    fr=[]; 
    for p in a.frames.split(','): x=p.split('-'); fr+=range(int(x[0]),int(x[-1])+1)
    k,n=map(int,a.every.split('/')); fr=fr[k::n]
    for f in fr:
        p=out/f'{f:04d}.png'
        if p.exists() and not a.force: continue
        apply(f,a.hook); setup_render(res,a.samples,exposure=EXPO,threads=a.threads)
        if a.border:
            q=bpy.context.scene.render; q.use_border=q.use_crop_to_border=True; q.border_min_x,q.border_min_y,q.border_max_x,q.border_max_y=map(float,a.border.split(','))
        render(p)
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
