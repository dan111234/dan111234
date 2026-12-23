"""1080p 최종 렌더: 렌더 -> 자막/소리 합성 -> 검사까지 한 번에. 끊겨도 다시 실행하면 이어서 한다.
python render_final.py [제품 ...]   (비우면 5편 전부)
환경변수 SAMPLES(기본 192), ALLOW_CPU=1(그래픽카드 없이도 진행), LIMIT=n(시험용: 훅마다 앞 n장만 렌더하고 끝낸다), RES(시험용)"""
import sys,os,subprocess,pathlib,time,shutil,re
R=pathlib.Path(__file__).resolve().parents[1]; os.chdir(R); os.environ['PYTHONUTF8']='1'; S=R/'02_scenes'; sys.path.insert(0,str(S))
NAME=dict(meishi='MEISHI_B0HPNS8HNS',mirror='MIRROR_B0HPJ88X6Z',card='CARD_B0HPNMJWVZ',jbox='JBOX_B0HPJLQ1PL',pen='PEN_B0HPJD7VVN'); KO=dict(meishi='명함케이스',mirror='손거울',card='카드케이스',jbox='보석함',pen='볼펜')
SMP=os.environ.get('SAMPLES','192'); RES=os.environ.get('RES','1920x1080'); LIM=int(os.environ.get('LIMIT','0')); todo=sys.argv[1:] or list(NAME); (R/'04_final').mkdir(exist_ok=True); LOG=open(R/'04_final/render_log.txt','a',encoding='utf-8')
def say(*a): t=' '.join(map(str,a)); print(t,flush=True); LOG.write(time.strftime('%m-%d %H:%M ')+t+'\n'); LOG.flush()
def stop(m): say('\n[멈춤]',m); sys.exit(1)
def hm(s): return f'{int(s//3600)}시간 {int(s%3600//60)}분' if s>=3600 else f'{max(1,round(s/60))}분'
def run(cmd): return subprocess.run([sys.executable,*map(str,cmd)],capture_output=True,text=True,encoding='utf-8',errors='replace')
def frames(prod,hook,fr,out):
    """렌더하면서 한 장마다 걸린 시간을 돌려준다"""
    p=subprocess.Popen([sys.executable,str(S/f'{prod}.py'),'--frames',fr,'--hook',hook,'--res',RES,'--samples',SMP,'--out',str(out)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace'); T=[]; tail=[]
    for l in p.stdout:
        tail=(tail+[l])[-25:]; m=re.match(r'RENDER .*?(\d{4})\.png ([\d.]+)s',l)
        if m: T.append(float(m[2])); n=len(T); (n%10==1) and say(f'  {KO[prod]} {hook} 프레임 {int(m[1])}  한 장 {T[-1]:.0f}초')
    if p.wait(): stop(f'{KO[prod]} 렌더가 실패했습니다. 아래 글을 보내 주세요.\n'+''.join(tail))
    return T
def clean(d):
    """꺼질 때 쓰다 만 그림이 있으면 그 장만 지워 다시 그리게 한다"""
    import cv2
    for f in sorted(d.glob('*.png'),key=lambda p:p.stat().st_mtime)[-8:]:
        if cv2.imread(str(f),-1) is None: say('  쓰다 만 프레임을 다시 그림:',f.name); f.unlink()
def main():
    if not str(R).isascii(): stop(f'폴더 경로에 한글이 있으면 안 됩니다. C:\\LUSHAURA 로 옮긴 뒤 다시 실행해 주세요. (지금: {R})')
    need=2e9+13e6*max(0,420*len(todo)-sum(len(list((R/f'03_frames/{p}').glob('*/*.png'))) for p in todo))
    if shutil.disk_usage(R).free<need and not LIM: stop(f'디스크에 빈 공간이 {need/1e9:.0f}GB 이상 필요합니다.')
    if not shutil.which('ffmpeg') or os.environ.get('NOFFPROBE'):
        import imageio_ffmpeg; T=R/'tools'; T.mkdir(exist_ok=True); x=T/('ffmpeg.exe' if os.name=='nt' else 'ffmpeg')
        if not x.exists(): shutil.copy2(imageio_ffmpeg.get_ffmpeg_exe(),x)
        os.environ['PATH']=str(T)+os.pathsep+os.environ['PATH']
    if os.name=='nt':
        import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # 렌더하는 동안 절전으로 들어가지 않게 한다
    g=run(['-c',"import sys;sys.path.insert(0,'02_scenes')\nimport lush,bpy\nlush.setup_render()\nprint([d.name for d in bpy.context.preferences.addons['cycles'].preferences.devices if d.use])"]); m=re.search(r'GPU (\w+)',g.stdout)
    if g.returncode: stop('블렌더를 불러오지 못했습니다. 아래 글을 보내 주세요.\n'+g.stderr[-1500:])
    if m: say('그래픽카드 찾음:',m[1],g.stdout.strip().splitlines()[-1])
    elif not os.environ.get('ALLOW_CPU'): stop('블렌더가 쓸 수 있는 그래픽카드를 찾지 못했습니다. 그래픽카드 드라이버를 최신으로 올린 뒤 다시 실행해 주세요.')
    import captions as C; bad=[]
    say(f'\n[1/2] 속도 재기 ({RES}, {SMP}샘플)'); est=0
    for p in todo:
        T=frames(p,'A','30,250',R/f'03_frames/{p}/A'); D=R/f'03_frames/{p}'; left=360+C.HOOK[p]-len(list(D.glob('*/*.png')))
        if T: s=T[-1]; est+=s*left; say(f'  {KO[p]}: 한 장 {s:.0f}초, 남은 {left}장 약 {hm(s*left)}')
        else: say(f'  {KO[p]}: 남은 {left}장')
    if est: say(f'전체 예상 시간: 약 {hm(est)}')
    say('\n[2/2] 최종 렌더. 창을 닫지 마세요. 꺼져도 다시 실행하면 이어집니다.')
    for p in todo:
        t=time.time(); A,B=(R/f'03_frames/{p}/{h}' for h in 'AB'); A.mkdir(parents=True,exist_ok=True); B.mkdir(parents=True,exist_ok=True); clean(A); clean(B)
        frames(p,'A',f'0-{(LIM or 360)-1}',A); frames(p,'B',f'0-{(LIM or C.HOOK[p])-1}',B)
        if LIM: say(f'{KO[p]} 시험 렌더 끝'); continue
        for h in 'AB':
            o=R/f'04_final/{NAME[p]}_hook{h}_15s_1080p.mp4'; a=run([S/'assemble.py',p,h,RES,A,B,o,'16M'])
            if a.returncode: stop(f'{o.name} 만들기 실패. 아래 글을 보내 주세요.\n'+a.stderr[-1500:])
            v=run([S/'overlap.py',p,h,A,B]); q=run([S/'qa.py',p,h,o]); F=[l for l in (v.stdout+q.stdout).splitlines() if l.startswith('FAIL')]; err=q.returncode and not F and q.stderr[-600:]
            say(f'  완성 {o.name}  검사','통과' if not F and not err else '실패'); [say('   ',l) for l in F]; err and say(err); bad+=[o.name] if F or err else []
        say(f'{KO[p]} 끝, 걸린 시간 {hm(time.time()-t)}')
    say('\n모두 끝났습니다. 영상은 04_final 폴더에 있습니다.' if not bad else '\n끝났지만 검사에 걸린 영상이 있습니다: '+', '.join(bad))
if __name__=='__main__': main()
