"""볼펜 SBV. 사용: python3 pen.py --frames 0,40,100 --res 960x540 --samples 24 --out DIR [--hook B]"""
import sys, pathlib, argparse; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from lush import *
R=pathlib.Path(__file__).resolve().parents[1]; T=R/'01_textures/pen'; mm=lambda *a:Vector(a)*MM
# 펜 좌표: 축이 +X. x = s-67.5 (s: 꼭대기 돔 0 -> 촉 135mm). 문양 가운데가 +Z. 비율은 정면 사진 실측
LEN=135.; X=lambda s:s-LEN/2; S0,S1=56.4,115.7; NS=96
BR=[(S0,5.62),(63.5,5.60),(72,5.56),(81,5.50),(89.5,5.38),(98,5.12),(102.5,4.95),(107,4.70),(111,4.38),(S1,4.03)]
def rad(s):
    for (a,p),(b,q) in zip(BR,BR[1:]):
        if a<=s<=b: return lerp(p,q,(s-a)/(b-a))
def ring(s,r,n=NS): return [(X(s),r*math.sin(2*math.pi*i/n),r*math.cos(2*math.pi*i/n)) for i in range(n)]
def turn_(name,P,mat,**k): return loft(name,[ring(s,max(r,.01)) for s,r in P],mat,smooth=k.pop('smooth',40),**k)
def gold(): 
    m=metal_material('gold',(1.0,.70,.29),rough=.11); return m
def black(name='pblk'):
    return plain_material(name,(.0065,.0065,.007),rough=.16,spec=.5,coat=.6)
def build_pen(n='yong'):
    root=empty('pen'); spin=empty('spin'); spin.parent=root; g=gold(); k=black(); P=[]
    P.append(turn_('dome',[(6.1*(1-math.cos(math.pi/2*i/18)),4.28*math.sin(math.pi/2*i/18)) for i in range(19)]+[(6.3,4.2)],k,cap0=False,smooth=70))
    P.append(turn_('r0',[(6.2,4.2),(6.2,4.5),(6.35,4.64),(7.25,4.68),(7.4,4.55),(7.4,4.3)],g,cap0=False,cap1=False))
    P.append(turn_('upper',[(7.3,4.42)]+[(s,4.44+.62*((s-7.3)/40.3)**1.2) for s in range(8,48)]+[(47.7,5.06)],k,cap0=False,cap1=False,smooth=60))
    P.append(turn_('r1',[(47.6,5.0),(47.6,5.38),(47.75,5.52),(48.7,5.56),(48.85,5.42),(48.85,5.0)],g,cap0=False,cap1=False))
    P.append(turn_('gr1',[(48.8,5.05),(49.5,5.05)],k,cap0=False,cap1=False))
    P.append(turn_('bead',[(49.4,5.0),(49.4,5.45)]+[(49.5+3.6*i/16,5.52+.60*math.sin(math.pi*i/16)**.8) for i in range(17)]+[(53.2,5.45),(53.2,5.0)],g,cap0=False,cap1=False,smooth=60))
    P.append(turn_('gr2',[(53.1,5.1),(54.0,5.1)],k,cap0=False,cap1=False))
    P.append(turn_('r2',[(53.9,5.1),(53.9,5.72),(54.05,5.88),(55.95,5.92),(56.15,5.8),(56.25,5.5)],g,cap0=False,cap1=False))
    P.append(turn_('barrel',[(s,rad(s)) for s in [S0+(S1-S0)*i/60 for i in range(61)]],nacre_material('n_'+n,T/f'{n}_art.png',T/f'{n}_nacre.png',sat=1.12,gain=1.22,coat_rough=.035),cap0=False,cap1=False,smooth=70,
        uv=lambda c:(min(max((math.degrees(math.atan2(c.y,c.z))+90)/180,0),1),1-(c.x+LEN/2-S0)/(S1-S0))))
    P.append(turn_('cone',[(S1-.05,3.9),(S1-.05,4.12),(S1+.12,4.2),(S1+.6,4.18),(120,3.72),(126,2.78),(131,1.96),(134.3,1.42),(134.8,1.32),(135,1.1),(134.9,.82)],g,cap0=False,cap1=False))
    P.append(turn_('hole',[(134.9,.83),(133.2,.8)],metal_material('dk',(.05,.04,.03),rough=.4),cap0=False))
    # 클립: 위 링에서 나와 몸체 위에 떠서 내려온다. 가운데가 솟고 끝은 둥근 사각
    L=[]; q=[(-1,0),(1,0),(1,.42),(.90,.56),(.55,.62),(.42,.86),(.18,.98),(-.18,.98),(-.42,.86),(-.55,.62),(-.90,.56),(-1,.42)]
    for s,w,h,b in ((6.55,1.5,.3,4.45),(6.6,1.75,.75,4.5),(7.4,1.95,1.0,4.75),(9,2.0,1.05,5.25),(12,2.0,1.08,5.75),(20,2.0,1.08,5.95),(30,2.0,1.08,6.0),(37,2.05,1.08,5.95),(39.2,2.2,1.12,5.85),(40.6,2.25,1.12,5.75),(41.6,2.1,1.0,5.7),(42.15,1.6,.75,5.72),(42.3,1.2,.45,5.8)): L.append([(X(s),y*w,b+z*h) for y,z in q])
    P.append(loft('clip',L,g,smooth=38)); parent(P,spin); return root,spin
def rest(root,x=0,y=0,yaw=0,z=0):
    """책상에 놓인 자세: 굵은 링과 촉 끝이 닿는다"""
    t=math.atan((6.12-1.32)/(134.6-51.3)); m=Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(t,4,'Y'); h=6.12/math.cos(t)-(LEN/2-51.3)*math.sin(t); root.matrix_world=Matrix.Translation(mm(x,y,z+h))@m
# ---------- 공간: 짙은 월넛 책상, 좁고 따뜻한 스탠드 빛 ----------
def walnut():
    m,nt,b=__import__('lush')._bsdf('walnut'); N,L=nt.nodes,nt.links; co=N.new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale,det,rgh,sc,dist=0):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; mp.inputs['Rotation'].default_value=(0,0,math.radians(4)); L.new(co,mp.inputs['Vector']); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rgh; n.inputs['Distortion'].default_value=dist; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    a=noise(26,7,.62,(.13,1,1),.9); f=noise(520,5,.75,(.045,1,1)); po=noise(1300,3,.6,(.07,1,1))
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.30; e[0].color=(.030,.0155,.0085,1); e[1].position=.72; e[1].color=(.105,.054,.029,1); L.new(a,r.inputs[0])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=.75; L.new(r.outputs[0],mx.inputs['A']); r2=N.new('ShaderNodeValToRGB'); q=r2.color_ramp.elements; q[0].position=.36; q[0].color=(.38,.34,.31,1); q[1].position=.56; q[1].color=(1,1,1,1); L.new(f,r2.inputs[0]); L.new(r2.outputs[0],mx.inputs['B']); L.new(mx.outputs['Result'],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.46; b.inputs['Specular IOR Level'].default_value=.38; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.22; bu.inputs['Distance'].default_value=1.2e-4; L.new(po,bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); return m
def set_str(o,v): o.hide_render=v<=0; e=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='EMISSION'); e.inputs[1].links[0].from_node.inputs[1].default_value=v
def scene_common():
    reset(); set_world((.55,.62,.80),.022); mesh('desk',[(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[(0,1,2,3)],walnut()); D={}
    l=bpy.data.lights.new('lamp','SPOT'); l.energy=9.; l.color=(1,.80,.56); l.spot_size=math.radians(34); l.spot_blend=1.; l.shadow_soft_size=.035; o=link(bpy.data.objects.new('lamp',l)); D['lamp']=o; aim(o,(-.30,.42,.72),(0,0,0)); o.visible_glossy=False
    for n,s,c in (('back',(1.1,.22),(1,.93,.84)),('front',(1.1,.30),(.90,.94,1.0)),('over',(1.1,.34),(1,.96,.91)),('band',(.10,.9),(1,.96,.90))): D[n]=emit_card(n,s,1,c); D[n].visible_diffuse=False; set_str(D[n],0)
    return D
def base_light(D,k=1.,yaw=0):
    """원통을 살리는 세 면: 뒤 위(긴 하이라이트), 머리 위(자개), 앞 아래(어두운 쪽을 채움)"""
    M=Matrix.Rotation(math.radians(yaw),4,'Z')
    for n,p,v in (('back',(0,.42,.34),2.4),('over',(0,.02,.62),.95),('front',(0,-.46,.20),.55)): aim(D[n],M@Vector(p),(0,0,.005)); D[n].matrix_world=Matrix.Translation(M@Vector(p))@((Vector((0,0,.005))-M@Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()); fix(D[n],yaw); set_str(D[n],v*k)
    D['lamp'].data.energy=9.*k
def pool(D,at,deg,e,soft=.035):
    """스탠드 불빛이 책상에 만드는 둥근 자리"""
    l=D['lamp']; aim(l,Vector((-.30,.42,.72))+mm(*at),mm(*at)); l.data.spot_size=math.radians(deg); l.data.energy=e; l.data.shadow_soft_size=soft
def fix(o,yaw):
    """판의 긴 쪽을 펜 축과 나란히"""
    z=(o.matrix_world.to_3x3()@Vector((0,0,1))).normalized(); x=Vector((math.cos(math.radians(yaw)),math.sin(math.radians(yaw)),0)); x=(x-z*x.dot(z)).normalized(); y=z.cross(x); p=o.matrix_world.translation.copy(); o.matrix_world=Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4()
def band(D,cam,p,axis,v,h=.42):
    """펜 축을 따라 움직이는 빛의 띠. 축에 직각으로 놓여 원통 전체에 가로 띠로 비친다"""
    n=Vector((0,0,1)); d=(p-cam).normalized(); r=d-2*d.dot(n)*n; q=p+r*(h/max(r.z,.2)); z=(q-p).normalized(); x=axis.normalized(); x=(x-z*x.dot(z)).normalized(); y=z.cross(x); D['band'].matrix_world=Matrix.Translation(q)@Matrix((x,y,z)).transposed().to_4x4(); set_str(D['band'],v)
def pt(root,s): return root.matrix_world@mm(X(s),0,5.5)
EXPO=.38; SHOTS=[(0,60),(60,144),(144,216),(216,288),(288,360)]; _c={}; SET=('yong','kkothak','maehwa_white','maehwa_red')
BX,BY,BZ=178.,52.,24.
def build_case():
    """검은 케이스 (실물 확인 사진: 짧은 변에 경첩이 있는 뚜껑, 안쪽은 밝은 회색, 펜을 잡는 남색 새틴 띠)"""
    out=plain_material('casek',(.013,.013,.017),rough=.55,spec=.35,grain=.35,grain_scale=1500); vel=plain_material('velvet',(.0075,.0075,.012),rough=.95,spec=.1,grain=.5,grain_scale=2400); wh=plain_material('inner',(.50,.50,.51),rough=.8,spec=.2); rt=empty('case')
    def tray(nm,h,t,fl,mi):
        P=lambda w,d,r,z:[(x,y,z) for x,y in rrect(w,d,r,step=1e4,seg=6)]
        a=loft(nm+'o',[P(BX-1.6,BY-1.6,.6,0),P(BX-.4,BY-.4,1.1,.4),P(BX,BY,1.3,1.4),P(BX,BY,1.3,h-.5),P(BX-.35,BY-.35,1.1,h-.1),P(BX-1.0,BY-1.0,.9,h),P(BX-2*t+.5,BY-2*t+.5,.6,h),P(BX-2*t,BY-2*t,.5,h-.4)],out,cap1=False,smooth=40)
        b=loft(nm+'i',[P(BX-2*t,BY-2*t,.5,h-.4),P(BX-2*t,BY-2*t,.5,fl)],mi,cap0=False,smooth=40); return [a,b]
    parent(tray('b',BZ,2.2,BZ-10.5,vel),rt); hg=empty('chinge',(BX/2,0,BZ+.2)); hg.parent=rt; L=tray('l',13.,2.0,2.0,wh)
    for o in L: o.rotation_euler=(math.pi,0,0); o.location=mm(-BX/2,0,13.); o.parent=hg
    # 새틴 띠: 펜 위를 넘어 양옆 벨벳 속으로 들어간다
    sat=plain_material('satin',(.030,.036,.070),rough=.32,spec=.7); return rt,hg,sat
def strap(sat,x,r,zc,zf,w=8.):
    P=[(-23.6,zf+.15),(-15,zf+.6)]+[((r+.25)*math.cos(math.radians(a)),zc+(r+.25)*math.sin(math.radians(a))) for a in range(158,21,-6)]+[(15,zf+.6),(23.6,zf+.15)]; V=[];F=[]; n=len(P)
    for y,z in P: V+=[((x-w/2)*MM,y*MM,z*MM),((x+w/2)*MM,y*MM,z*MM)]
    for i in range(n-1): F.append((2*i,2*i+2,2*i+3,2*i+1))
    o=mesh('strap',V,F,sat,smooth=60); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.35*MM; s.offset=1; return o
def setup(shot):
    if _c.get('shot')==shot: return
    _c.clear(); _c['shot']=shot; D=_c['D']=scene_common()
    if shot==4:
        _c['p']=[]
        for k,n in enumerate(SET): r,s=build_pen(n); rest(r,(k-1.5)*29,0,-90); s.rotation_euler=(math.radians(0),0,0); _c['p'].append(r)
    else:
        r,s=_c['p']=build_pen('yong'); rest(r)
    if shot==2:
        pp=plain_material('paper',(.80,.76,.68),rough=.8,spec=.2,grain=.2,grain_scale=2200); cv=plain_material('cover',(.30,.215,.135),rough=.7,spec=.3,grain=.4,grain_scale=1400)
        for nm,w,d,z0,z1,m in (('cov0',150,100,0,1.6,cv),('pg',147,97,1.6,8.6,pp),('cov1',150,100,8.6,10.2,cv)):
            o=loft(nm,[[(x,y,z) for x,y in rrect(w,d,3,inset=i,step=1e4)] for i,z in ((.3,z0*.6),(0,z0*.6+.3),(0,z1*.6-.3),(.3,z1*.6))],m); o.location=mm(66,71,0); o.rotation_euler=(0,0,math.radians(-9))
    if shot==3:
        rt,hg,sat=build_case(); _c['case']=(rt,hg); r.matrix_world=Matrix.Translation(mm(14,0,BZ-10.5+5.3)); r.parent=rt; s.rotation_euler=(math.radians(34),0,0); o=strap(sat,X(45.)+14,5.05,BZ-10.5+5.3,BZ-10.5); o.parent=rt; rt.rotation_euler=(0,0,math.radians(9))
    _c['cam']=make_camera()
def apply(f,hook='A'):
    i=next(k for k,(a,b) in enumerate(SHOTS) if a<=f<b); a,b=SHOTS[i]; t=(f-a)/(b-a-1); i='B' if i==0 and hook=='B' else i; setup(i)
    s=bpy.context.scene; s.cycles.seed=f; D,cam=_c['D'],_c['cam']; s.render.use_motion_blur=i==3; s.render.motion_blur_shutter=.5
    if i==0:      # 용이 화면을 채운다. 빛은 꼬리에서 머리로, 카메라도 머리 쪽으로
        r,sp=_c['p']; yaw=-27; rest(r,0,0,yaw); sp.rotation_euler=(math.radians(24),0,0); bpy.context.view_layer.update(); e=ease(t); p=r.matrix_world@mm(X(lerp(86,80,e)),0,0)/1; q=p/MM
        c=set_camera(cam,(q.x,q.y,6),lerp(196,206,e),0,64,100,shift=(0,-.060),fstop=36)
        base_light(D,.72,yaw); o=r.matrix_world@mm(X(83),0,0)/MM; pool(D,(o.x+4,o.y-4,0),4.2,46,.012); ax=r.matrix_world.to_3x3()@Vector((1,0,0)); band(D,c,pt(r,lerp(142,64,ease(.06+.90*t))),ax,7.5)
    elif i==1:    # 펜 전체, 축을 따라 30도
        r,sp=_c['p']; yaw=-15; rest(r,0,0,yaw); e=ease(.03+.94*t); sp.rotation_euler=(math.radians(lerp(47,17,e)),0,0); bpy.context.view_layer.update()
        c=set_camera(cam,(2,-2,5),lerp(372,396,ease(t)),0,58,85,shift=(0,-.070),fstop=40)
        base_light(D,1.,yaw); pool(D,(4,0,0),19,17); ax=r.matrix_world.to_3x3()@Vector((1,0,0)); band(D,c,pt(r,lerp(10,128,ease(.04+.92*t))),ax,4.5)
    elif i==2:    # 클립 -> 링 -> 촉
        r,sp=_c['p']; yaw=-9; rest(r,0,0,yaw); sp.rotation_euler=(math.radians(36),0,0); bpy.context.view_layer.update(); e=ease(t)
        c=set_camera(cam,(lerp(-20,17,e),lerp(2,-4,e),5),342,lerp(-6,5,e),50,100,shift=(0,-.046),fstop=30)
        base_light(D,1.,yaw); pool(D,(12,8,0),19,17); D['front'].visible_diffuse=True; ax=r.matrix_world.to_3x3()@Vector((1,0,0)); band(D,c,pt(r,lerp(8,132,ease(.05+.90*t))),ax,5.)
    elif i==3:    # 케이스 뚜껑이 들린다
        rt,hg=_c['case']; g=lambda x:math.radians(102*ease((x-a+4)/50))
        for h in (f-1,f+1,f): hg.rotation_euler=(0,g(h),0); hg.keyframe_insert('rotation_euler',frame=h)
        s.frame_set(f); bpy.context.view_layer.update()
        c=set_camera(cam,(10,-4,18),lerp(592,566,ease(t)),-14,50,85,shift=(0,-.066),fstop=34)
        k=ease((f-a-6)/36); base_light(D,1.,9); pool(D,(10,0,0),26,38); set_str(D['front'],1.1); set_str(D['over'],1.5); r=_c['p'][0]; ax=r.matrix_world.to_3x3()@Vector((1,0,0)); band(D,c,pt(r,lerp(30,120,ease((f-a-30)/40))),ax,2.2*k+.01)
    elif i==4:    # 4종
        c=set_camera(cam,(0,0,5),lerp(604,596,ease(t)),0,64,85,shift=(.200,-.004),fstop=40)
        base_light(D,1.,-90); pool(D,(4,0,0),18,42); band(D,c,mm(0,lerp(66,-62,ease(.05+.85*t)),11),Vector((0,1,0)),1.8)
    elif i=='B':  # 누운 펜. 스탠드 빛이 1.5초 동안 한 번 밝아진다
        r,sp=_c['p']; yaw=-4; rest(r,0,0,yaw); sp.rotation_euler=(math.radians(38),0,0); bpy.context.view_layer.update(); k=lerp(.5,1.,ease(f/36))
        c=set_camera(cam,(3,-1,5),lerp(352,340,ease(t)),-5,50,85,shift=(0,-.060),fstop=36)
        base_light(D,k,yaw); pool(D,(4,0,0),13.5,34*lerp(.55,1.,ease(f/36))); ax=r.matrix_world.to_3x3()@Vector((1,0,0)); band(D,c,pt(r,lerp(118,70,ease(f/50))),ax,2.0*k)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--frames',default='36'); ap.add_argument('--res',default='960x540'); ap.add_argument('--samples',type=int,default=48)
    ap.add_argument('--out',default=str(R/'03_frames/pen')); ap.add_argument('--save'); ap.add_argument('--threads',type=int,default=0); ap.add_argument('--hook',default='A'); ap.add_argument('--every',default='0/1'); ap.add_argument('--expo',type=float,default=EXPO); ap.add_argument('--border'); ap.add_argument('--force',action='store_true')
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
