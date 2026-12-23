"""LUSHAURA SBV 공용: 재질, 메시, 카메라, 조명, 렌더 설정. 길이 입력은 mm, 씬은 미터."""
import bpy, math, sys, os, time
from mathutils import Vector, Matrix
MM=.001
def ease(t): t=min(max(t,0),1); return t*t*t*(t*(6*t-15)+10)
def lerp(a,b,t): return a+(b-a)*t
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene
def link(o): bpy.context.scene.collection.objects.link(o); return o

# ---------- 재질 ----------
def _bsdf(name):
    m=bpy.data.materials.new(name); m.use_nodes=True
    return m,m.node_tree,next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def nacre_material(name,art_png,mask_png,film=(280,520),tilt=.13,metal=.85,rough=.28,coat_rough=.03,film_ior=1.33,cell=560,sat=1.4,gain=1.3):
    import json; P=json.loads(os.environ.get('NACRE','{}')); film=P.get('film',film); tilt=P.get('tilt',tilt); metal=P.get('metal',metal); rough=P.get('rough',rough); film_ior=P.get('ior',film_ior); cell=P.get('cell',cell); sat=P.get('sat',sat); gain=P.get('gain',gain)
    m,nt,b=_bsdf(name); N,L=nt.nodes,nt.links
    def tex(p,data=False):
        n=N.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(str(p)); n.interpolation='Cubic'; n.extension='EXTEND'
        if data: n.image.colorspace_settings.name='Non-Color'
        return n
    def mul(s,k):
        n=N.new('ShaderNodeMath'); n.operation='MULTIPLY'; L.new(s,n.inputs[0])
        if isinstance(k,(int,float)): n.inputs[1].default_value=k
        else: L.new(k,n.inputs[1])
        return n.outputs[0]
    M=tex(mask_png,True).outputs['Color']; ac=tex(art_png).outputs['Color']
    if (sat,gain)!=(1.0,1.0):   # AgX 가 낮추는 채도와 밝기를 되돌리는 보정. 결과가 원본 사진을 넘지 않게 color_check.py 로 맞춘다
        hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=gain; L.new(ac,hs.inputs['Color']); ac=hs.outputs[0]
    L.new(ac,b.inputs['Base Color'])
    L.new(mul(M,metal),b.inputs['Metallic']); b.inputs['Roughness'].default_value=rough; L.new(M,b.inputs['Specular IOR Level'])
    co=N.new('ShaderNodeTexCoord').outputs['Object']
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=160; L.new(co,no.inputs['Vector'])
    r=N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value,r.inputs['To Max'].default_value=film; L.new(no.outputs[0],r.inputs[0])
    L.new(mul(r.outputs[0],M),b.inputs['Thin Film Thickness']); b.inputs['Thin Film IOR'].default_value=film_ior
    v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=cell; L.new(co,v.inputs['Vector'])
    s=N.new('ShaderNodeVectorMath'); s.operation='SUBTRACT'; s.inputs[1].default_value=(.5,.5,.5); L.new(v.outputs['Color'],s.inputs[0])
    c=N.new('ShaderNodeVectorMath'); c.operation='SCALE'; L.new(s.outputs[0],c.inputs[0]); L.new(mul(M,tilt),c.inputs['Scale'])
    a=N.new('ShaderNodeVectorMath'); L.new(N.new('ShaderNodeNewGeometry').outputs['Normal'],a.inputs[0]); L.new(c.outputs[0],a.inputs[1])
    n=N.new('ShaderNodeVectorMath'); n.operation='NORMALIZE'; L.new(a.outputs[0],n.inputs[0]); L.new(n.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=coat_rough; b.inputs['Coat IOR'].default_value=1.38
    return m
def metal_material(name,col=(.74,.735,.725),rough=.2,brush=.0,axis=0,aniso=0.):
    m,nt,b=_bsdf(name); N,L=nt.nodes,nt.links
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=rough
    b.inputs['Anisotropic'].default_value=aniso
    if brush:
        co=N.new('ShaderNodeTexCoord').outputs['Object']; mp=N.new('ShaderNodeMapping'); sc=[9000,9000,9000]; sc[axis]=130
        mp.inputs['Scale'].default_value=sc; L.new(co,mp.inputs['Vector'])
        no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1; no.inputs['Detail'].default_value=2; L.new(mp.outputs[0],no.inputs['Vector'])
        r=N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough-brush; r.inputs['To Max'].default_value=rough+brush
        L.new(no.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
        bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.05; bu.inputs['Distance'].default_value=2e-5
        L.new(no.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    return m
def plain_material(name,col,rough=.6,spec=.5,tint=None,grain=0,grain_scale=900,coat=0):
    m,nt,b=_bsdf(name); N,L=nt.nodes,nt.links
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    b.inputs['Coat Weight'].default_value=coat
    if tint: b.inputs['Specular Tint'].default_value=(*tint,1)
    if grain:
        no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=grain_scale; no.inputs['Detail'].default_value=6
        L.new(N.new('ShaderNodeTexCoord').outputs['Object'],no.inputs['Vector'])
        bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=grain; bu.inputs['Distance'].default_value=1e-4
        L.new(no.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    return m
def emit_card(name,size,strength,col=(1,1,1),grad=None):
    """카메라에는 안 보이고 반사에만 나타나는 소프트박스 면. grad=(u방향 시작,끝) 밝기 배율, 가장자리는 부드럽게."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; N.clear()
    out=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); L.new(e.outputs[0],out.inputs[0])
    uv=N.new('ShaderNodeTexCoord').outputs['UV']; sp=N.new('ShaderNodeSeparateXYZ'); L.new(uv,sp.inputs[0])
    def M(op,a,b=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    def soft(x):
        d=M('MULTIPLY',M('SUBTRACT',.5,M('ABSOLUTE',M('SUBTRACT',x,.5))),4)
        n=N.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; L.new(d,n.inputs[0]); return n.outputs[0]
    f=M('MULTIPLY',soft(sp.outputs[0]),soft(sp.outputs[1]))
    if grad: f=M('MULTIPLY',f,M('ADD',grad[0],M('MULTIPLY',sp.outputs[0],grad[1]-grad[0])))
    L.new(M('MULTIPLY',f,strength),e.inputs[1])
    w,h=size[0]/2,size[1]/2
    me=bpy.data.meshes.new(name); me.from_pydata([(-w,-h,0),(w,-h,0),(w,h,0),(-w,h,0)],[],[(0,1,2,3)])
    u=me.uv_layers.new(); 
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): u.data[i].uv=c
    me.materials.append(m); o=link(bpy.data.objects.new(name,me)); o.visible_camera=False; o.visible_shadow=False
    o['strength']=strength
    return o
def aim(o,loc,target,roll=0):
    """로컬 -Z 가 target 을 향하게"""
    loc,target=Vector(loc),Vector(target); d=(target-loc)
    q=d.to_track_quat('-Z','Y'); o.matrix_world=Matrix.Translation(loc)@q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')

# ---------- 메시 ----------
def rrect(w,h,r,cy=0,step=1.2,seg=10,inset=0,rs=None):
    """둥근 사각형 외곽 (CCW). inset 이 달라도 점 개수가 같다. rs=(앞, 뒤) 모서리 반지름"""
    rf,rb=rs if rs else (r,r); nx,ny=max(2,int(w/step)),max(2,int(h/step)); W,H=w/2-inset,h/2-inset; P=[]
    c=[(1,-1,rf,-90),(1,1,rb,0),(-1,1,rb,90),(-1,-1,rf,180)]
    arcs=[]
    for sx,sy,rr,a0 in c:
        q=max(rr-inset,.01); q=min(q,W-1e-4,H-1e-4)
        arcs.append([(sx*(W-q)+q*math.cos(math.radians(a0+90*i/seg)),sy*(H-q)+q*math.sin(math.radians(a0+90*i/seg))) for i in range(seg+1)])
    for k in range(4):
        P+=arcs[k]; a,b=arcs[k][-1],arcs[(k+1)%4][0]; n=ny if k%2==0 else nx
        P+=[(lerp(a[0],b[0],i/n),lerp(a[1],b[1],i/n)) for i in range(1,n)]
    return [(x,y+cy) for x,y in P]
def loft(name,loops,mat,cap0=True,cap1=True,uv=None,smooth=30,closed=True):
    n=len(loops[0]); V=[tuple(c*MM for c in p) for l in loops for p in l]; F=[]
    for k in range(len(loops)-1):
        for i in range(n if closed else n-1):
            j=(i+1)%n; F.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    if cap0: F.append(tuple(reversed(range(n))))
    if cap1: F.append(tuple((len(loops)-1)*n+i for i in range(n)))
    return mesh(name,V,F,mat,uv,smooth)
def mesh(name,V,F,mat,uv=None,smooth=30):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(mat)
    if uv:
        u=me.uv_layers.new()
        for l in me.loops: u.data[l.index].uv=uv(me.vertices[l.vertex_index].co/MM)
    me.update(); me.shade_smooth_by_angle(math.radians(smooth)) if hasattr(me,'shade_smooth_by_angle') else me.set_sharp_from_angle(angle=math.radians(smooth))
    for p in me.polygons: p.use_smooth=True
    o=link(bpy.data.objects.new(name,me)); w=o.modifiers.new('wn','WEIGHTED_NORMAL'); w.keep_sharp=True; w.weight=100; return o
def parent(ch,p): 
    for c in ch: c.parent=p
def empty(name,loc=(0,0,0)):
    o=link(bpy.data.objects.new(name,None)); o.location=[c*MM for c in loc]; return o

# ---------- 카메라 / 렌더 ----------
def make_camera():
    c=bpy.data.cameras.new('Cam'); c.sensor_width=36; o=link(bpy.data.objects.new('Cam',c)); bpy.context.scene.camera=o; return o
def set_camera(o,target,dist,az,el,lens,shift=(0,0),fstop=22,focus=None):
    """target mm, dist mm, az/el 도. az=0 이면 앞(-Y)에서 봄. shift 는 화면 폭 비율"""
    t=Vector(target)*MM; a,e=math.radians(az),math.radians(el)
    loc=t+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist*MM
    aim(o,loc,t); c=o.data; c.lens=lens; c.shift_x,c.shift_y=shift; c.clip_start=.01; c.clip_end=20
    c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    f=Vector(focus)*MM if focus else t; c.dof.focus_distance=(f-loc).dot((t-loc).normalized())
    return loc
def setup_render(res=(1920,1080),samples=128,exposure=0.,look='AgX - Medium High Contrast',threads=0):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.012
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter=os.environ.get('PREF','ACCURATE')
    c.max_bounces=int(os.environ.get('BNC','8')); c.glossy_bounces=min(6,c.max_bounces); c.diffuse_bounces=3; c.transmission_bounces=2; c.caustics_reflective=False; c.caustics_refractive=False
    c.sample_clamp_indirect=4; c.blur_glossy=.5
    s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100; s.render.fps=24
    s.render.use_persistent_data=True
    if threads: s.render.threads_mode='FIXED'; s.render.threads=threads
    s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exposure
    im=s.render.image_settings; im.file_format='PNG'; im.color_mode='RGB'; im.color_depth='16'
    for t in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:
            p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=t; p.get_devices()
            if any(d.type==t for d in p.devices):
                for d in p.devices: d.use=d.type==t
                c.device='GPU'; c.denoising_use_gpu=True; print('GPU',t,flush=True); break
        except Exception: pass
def set_world(col,strength):
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True
    b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=strength
def render(path):
    s=bpy.context.scene; s.render.filepath=str(path); t=time.time(); bpy.ops.render.render(write_still=True); print(f'RENDER {path} {time.time()-t:.1f}s',flush=True)
