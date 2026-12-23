"""카드케이스 SBV. 사용: python3 card.py --frames 0,40,100 --res 960x540 --samples 24 --out DIR [--hook B]
승인된 명함케이스의 어두운 공간과 조명을 그대로 쓰고 제품, 바닥 재질, 움직임만 바꾼다."""
import sys, pathlib, argparse; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from lush import *
import meishi as B
R=pathlib.Path(__file__).resolve().parents[1]; T=R/'01_textures/card'
W,H,Z=95,60,8.0; PW,PH=88.8,52.0; mm=lambda *a:Vector(a)*MM      # 케이스 가로, 세로, 두께 / 문양판. 레버 +X 변, 카드는 -X 변으로 나온다
CARDS=((.60,.565,.50),(.55,.42,.29),(.42,.27,.10),(.018,.085,.060),(.045,.045,.050))   # 뒤(가장 많이 나옴) -> 앞: 아이보리, 베이지, 골드, 딥그린, 차콜
REST=-3.7; EXT=(23.,19.2,15.4,11.6,7.8); PIV=(46.6,-9.5)
def grain_metal(name):
    """고운 입자의 무광 은색 (사진의 잔주름 결)"""
    m=metal_material(name,(.77,.765,.755),rough=.33); nt=m.node_tree; N,L=nt.nodes,nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2100; no.inputs['Detail'].default_value=2; no.inputs['Distortion'].default_value=1.2; L.new(N.new('ShaderNodeTexCoord').outputs['Object'],no.inputs['Vector'])
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.22; bu.inputs['Distance'].default_value=4e-5; L.new(no.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); return m
def build_card(art='yong',cards=True):
    root=empty('cc'); st=grain_metal('alu'); blk=plain_material('blk',(.013,.013,.014),rough=.42,spec=.45,grain=.10,grain_scale=2600); P=[]
    sec=lambda x,i:[(x,y,z+Z/2) for y,z in rrect(H,Z,2.3,inset=i,step=1.5)]
    P.append(loft('shell',[sec(-46.6,.95),sec(-47.32,.95),sec(-47.45,.88),sec(-47.5,.72),sec(-47.5,.25),sec(-47.43,.07),sec(-47.25,0),sec(47.25,0),sec(47.43,.07),sec(47.5,.25),sec(47.5,.72),sec(47.45,.88),sec(47.32,.95),sec(46.4,.95)],st,cap0=False,cap1=False,smooth=50))
    P.append(loft('liner',[sec(46.8,.96),sec(-47.0,.96),sec(-47.0,1.25),sec(44.6,1.25)],blk,cap0=False))
    P.append(loft('endcap',[sec(46.2,.97),sec(47.05,.97),sec(47.15,1.1)],blk,cap0=False))
    # 볼록한 문양판
    o=lambda i:rrect(PW,PH,3.3,inset=i,step=1.0); L=[]
    for i in (0,.04,.12,.25,.45,.7,1.0,1.4,1.9,2.6,3.6,5,8,12,16,20,23,25.6):
        t=min(i/2.0,1); L.append([(x,y,Z-.02+.62*math.sqrt(1-(1-t)**2)+.38*(1-(1-min(i/26,1))**2)) for x,y in o(i)])
    P.append(loft('panel',L,nacre_material('nacre_'+art,T/f'{art}_art.png',T/f'{art}_nacre.png',sat=1.15,gain=1.3),cap0=False,uv=lambda c:((c.x+PW/2)/PW,(c.y+PH/2)/PH),smooth=60)); parent(P,root)
    # 레버: 끝 변 가운데 아래에 축이 있고, 당기면 아래 끝이 바깥으로 벌어진다
    lev=empty('lever',(PIV[0],PIV[1],Z/2)); lev.parent=root
    q=[(-.2,1.6),(1.0,1.5),(1.55,.4),(1.75,-4.5),(2.35,-15.5),(2.45,-18.9),(1.9,-19.9),(.5,-20.0),(-.1,-19.2),(-.25,-12)][::-1]; c=(1,-9)
    s=lambda k,z:[(c[0]+(x-c[0])*k,c[1]+(y-c[1])*k,z) for x,y in q]
    lv=loft('lev',[s(.80,-2.45),s(.94,-2.3),s(1,-2.0),s(1,2.0),s(.94,2.3),s(.80,2.45)],blk,smooth=35); lv.parent=lev
    C=[]
    if cards:
        for k,col in enumerate(CARDS):
            m=plain_material(f'pc{k}',col,rough=.40 if k!=2 else .30,spec=.45,grain=.06,grain_scale=1800); 
            if k==2: next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Metallic'].default_value=.65
            z=1.32+k*1.09; r=lambda i:rrect(85.6,54,3.18,inset=i,step=6)
            o=loft(f'pc{k}',[[(x,y,z+d) for x,y in r(i)] for i,d in ((.12,0),(0,.1),(0,.66),(.12,.76))],m); o.parent=root; C.append(o)
    pose(lev,C,0,[0]*5); return root,lev,C
def pose(lev,C,pull,e):
    lev.rotation_euler=(0,0,math.radians(lerp(3,24,pull)))
    for o,x,k in zip(C,EXT,e): o.location=((REST-x*k)*MM,0,0)
def spring(t):
    """빠르게 나와 끝에서 부드럽게 멈춘다"""
    t=min(max(t,0),1); return 1-(1-t)**3*(1+1.2*t) if t<1 else 1
def out_c(u): return [spring((u-2-3*k)/18) for k in range(5)]          # u: 레버를 당긴 뒤 지난 프레임. 뒤쪽 카드부터 3프레임 간격
def stone():
    m=plain_material('stone',(.036,.038,.042),rough=.50,spec=.34,tint=(.80,.88,1),grain=.75,grain_scale=520); nt=m.node_tree; N,L=nt.nodes,nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    co=N.new('ShaderNodeTexCoord').outputs['Object']; no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=170; no.inputs['Detail'].default_value=10; no.inputs['Roughness'].default_value=.80; L.new(co,no.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.36; e[0].color=(.022,.023,.026,1); e[1].position=.66; e[1].color=(.060,.062,.067,1); L.new(no.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    q=N.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value=.40; q.inputs['To Max'].default_value=.62; L.new(no.outputs[0],q.inputs[0]); L.new(q.outputs[0],b.inputs['Roughness']); return m
EXPO=.2; SHOTS=[(0,60),(60,144),(144,228),(228,288),(288,360)]; _c={}
PATH=((-6.5,-.5),(5,8),(16,3),(27,-9),(8,-3),(-14,8),(-24,19))         # 여의주 -> 얼굴 -> 비늘 -> 몸통 뒤 -> 꼬리 (문양판 mm)
def on_path(t):
    x=min(max(t,0),1)*(len(PATH)-1); i=min(int(x),len(PATH)-2); u=x-i; p=[PATH[min(max(i+k,0),len(PATH)-1)] for k in (-1,0,1,2)]
    return tuple(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3) for a,b,c,d in zip(*p))
def setup(shot):
    if _c.get('shot')==shot: return
    _c.clear(); _c['shot']=shot; L=B.scene_common(); _c['L']=L; f=bpy.data.objects['floor']; f.data.materials.clear(); f.data.materials.append(stone())
    L['spot']=emit_card('spot',(.15,.15),1,(1,.98,.95)); L['line']=emit_card('line',(.010,.12),1,(1,.97,.92)); L['back']=emit_card('back',(.5,.25),1,(.85,.92,1))
    for k in ('spot','line','back'): B.set_str(L[k],0)
    _c['c']=build_card('yong',cards=shot not in (3,4))
    if shot==3:
        mesh('wall',[(-3,.75,-.01),(3,.75,-.01),(3,.75,2),(-3,.75,2)],[(0,1,2,3)],stone())
        for k,z in (('rim',.14),('wall',.45)): l=bpy.data.lights.new(k,'AREA'); l.size=z; l.color=(.88,.93,1); L[k]=link(bpy.data.objects.new('l_'+k,l))
        a=_c['c'][0]; a.rotation_euler=(math.radians(90),0,math.radians(-7)); a.location=mm(-20,0,30)
        b=build_card('songhak',cards=False)[0]; b.rotation_euler=(math.radians(90),0,math.radians(-7)); b.location=mm(42,92,30)
    _c['cam']=make_camera()
def refl(cam,p,n): d=(p-cam).normalized(); return d-2*d.dot(n)*n
def lit(o,cam,p,n,dist,v,roll=0): aim(o,p+refl(cam,p,n)*dist,p,math.radians(roll)); B.set_str(o,v)
UP=Vector((0,0,1)); TOP=8.9
def key_pose(f,fn):
    _,lev,C=_c['c']
    for g in (f-1,f+1,f):
        fn(g)
        lev.keyframe_insert('rotation_euler',frame=g)
        for o in C: o.keyframe_insert('location',frame=g)
    bpy.context.scene.frame_set(f)
def apply(f,hook='A'):
    i=next(k for k,(a,b) in enumerate(SHOTS) if a<=f<b); a,b=SHOTS[i]; t=(f-a)/(b-a-1); i='B' if i==0 and hook=='B' else i; setup(i)
    s=bpy.context.scene; s.cycles.seed=f; s.render.use_motion_blur=i in (0,2,'B'); s.render.motion_blur_shutter=.5
    L,(root,lev,C),cam=_c['L'],_c['c'],_c['cam']
    if i==0:      # 레버 -> 카드 5장이 계단처럼
        key_pose(f,lambda g:pose(lev,C,ease((g-8)/8),out_c(g-8)))
        c=set_camera(cam,(lerp(0,-9,ease((f-6)/40)),-1,5),lerp(436,424,ease(t)),-22,47,85,shift=(0,-.070),fstop=40)
        B.place_top(L,c,.62); lit(L['strip'],c,mm(lerp(-58,60,ease(.10+.80*t)),0,TOP),UP,.33,4,14); lit(L['glow'],c,mm(lerp(-58,60,ease(.10+.80*t)),0,TOP),UP,.35,.8,14); L['key'].data.energy=1.6
    elif i==1:    # 여의주에서 시작한 빛이 용의 몸을 따라
        pose(lev,C,1,[1]*5); e=ease(.03+.94*t); x,y=on_path(e)
        c=set_camera(cam,(lerp(-4,-8,e),lerp(0,1,e),6),lerp(438,446,e),lerp(-6,-15,e),58,100,shift=(0,-.086),fstop=36)
        B.place_top(L,c,.42); k=ease(t/.12); p=mm(x,y,TOP); lit(L['spot'],c,p,UP,.30,2.6*lerp(.5,1,k)); lit(L['line'],c,p,UP,.29,5*k,lerp(10,60,e)); B.set_str(L['strip'],0); B.set_str(L['glow'],0)
    elif i==2:    # 다시 들어간다. 낮은 옆모습
        def P(g): u=g-a; pose(lev,C,1-ease((u-34)/12),[1-ease((u-8-2.5*(4-k))/24) for k in range(5)])
        key_pose(f,P)
        c=set_camera(cam,(-6,-4,8),lerp(440,428,ease(t)),-41,26,85,shift=(0,-.058),fstop=36,focus=(-20,-20,6))
        lit(L['top'],c,mm(0,0,TOP),UP,.70,.34); lit(L['strip'],c,mm(lerp(40,-40,ease(.05+.9*t)),0,TOP),UP,.45,3.5,20); B.set_str(L['glow'],0); L['key'].data.energy=2.4; B.set_str(L['front'],1.0); B.set_str(L['right'],0)
    elif i==3:    # 정면으로 선 용, 뒤에 흐린 송학
        c=set_camera(cam,(6,0,29),lerp(470,440,ease(t)),2,7,85,shift=(0,-.066),fstop=7,focus=(-20,-4,30))
        M=root.matrix_world if False else Matrix.Translation(mm(-20,0,30))@Matrix.Rotation(math.radians(-7),4,'Z')@Matrix.Rotation(math.radians(90),4,'X'); n=(M.to_3x3()@UP).normalized(); p=M@mm(0,0,TOP)
        lit(L['top'],c,p,n,.80,.95); q=M@mm(lerp(-50,50,ease(.05+.9*t)),0,TOP); lit(L['strip'],c,q,n,.50,4,12); lit(L['glow'],c,q,n,.52,.9,12)
        M2=Matrix.Translation(mm(62,92,0))@M; lit(L['back'],c,M2@mm(10,0,TOP),n,.70,1.5); L['pool'].data.energy=.95; L['pool'].location.z=.40; q=M@mm(62,0,0); aim(L['rim'],(.30,-.34,.30),mm(42,92,30)); L['rim'].data.energy=1.5; aim(L['wall'],(0,.35,.75),(0,.75,.10)); L['wall'].data.energy=7
    elif i==4:    # 엔드카드: 명함케이스와 같은 자리
        c=set_camera(cam,(0,0,6),lerp(540,534,ease(t)),-18,52,85,shift=(.221,.0),fstop=36)
        B.place_top(L,c,.72); x=lerp(-30,-8,t); lit(L['strip'],c,mm(x,0,TOP),UP,.33,3.2,14); lit(L['glow'],c,mm(x,0,TOP),UP,.35,.6,14)
    elif i=='B':  # 용의 얼굴 -> 뒤로 빠지며 1.5초에 카드가 나온다
        key_pose(f,lambda g:pose(lev,C,ease((g-32)/7),[spring((g-36-2*k)/14) for k in range(5)]))
        e=ease((f-10)/38); c=set_camera(cam,(lerp(2,-9,e),lerp(2.5,-1,e),6),lerp(318,428,e),lerp(-8,-22,e),lerp(58,48,e),85*lerp(1.12,1,e),shift=(0,lerp(-.146,-.072,e)),fstop=40)
        B.place_top(L,c,lerp(.40,.62,e)); k=ease(f/66); x,y=lerp(-6.5,3,k),lerp(-.5,2,k); q=lerp(.7,3.4,k); L['spot'].scale=(q,q,1); lit(L['spot'],c,mm(x,y,TOP),UP,.30,lerp(2.2,.95,k)); L['spot'].scale=(q,q,1); B.set_str(L['strip'],0); B.set_str(L['glow'],0); L['key'].data.energy=lerp(.5,1.6,ease(f/50))
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--frames',default='36'); ap.add_argument('--res',default='960x540'); ap.add_argument('--samples',type=int,default=48)
    ap.add_argument('--out',default=str(R/'03_frames/card')); ap.add_argument('--save'); ap.add_argument('--threads',type=int,default=0); ap.add_argument('--hook',default='A'); ap.add_argument('--every',default='0/1'); ap.add_argument('--expo',type=float,default=EXPO); ap.add_argument('--border'); ap.add_argument('--force',action='store_true')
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
