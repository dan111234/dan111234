"""자동 검사. python3 qa.py meishi A 파일.mp4 [--preview]  -> 05_qa/QA_<제품>_<훅>.md, 콘택트 시트"""
import sys,os,shutil,subprocess,json,re,cv2,numpy as np,pathlib
import captions as C
R=pathlib.Path(__file__).resolve().parents[1]; prod,hook,mp4=sys.argv[1:4]; prev='--preview' in sys.argv; tag='_preview' if prev else ''
SPEC=dict(meishi=['名刺を出す一瞬が、変わる。','仕事道具に、美しい一枚を。','光で表情が変わる、螺鈿。','日本の名刺が約10枚','文様は3種類','LUSHAURA','螺鈿の名刺入れ'],
 mirror=['この絵、手鏡です。','ひらく前から、美しい。','光で咲く、螺鈿の梅。','開くと、2面ミラー','手のひらサイズ','約6×6.5cm','LUSHAURA','5つの文様の手鏡'],
 card=['レバーを引くと、スッと。','龍を、ポケットに。','龍が目を覚ます、螺鈿。','カード最大7枚','アルミ製スライド式','LUSHAURA','螺鈿のカードケース'],
 jbox=['この箱、まんなかから開きます。','閉じれば、ひとつの箱。','隠れていた、4つの引き出し。','指輪もピアスも、ひとつずつ。','木製・約14×7×7cm','LUSHAURA','螺鈿の宝石箱'],
 pen=['指先に、龍を。','一本に、龍が宿る。','漆黒に浮かぶ、螺鈿の輝き。','全長 約13cm','ギフトケース付き','LUSHAURA','螺鈿のボールペン'])   # 콘티 원문에서 옮긴 기준 문구
CUTS=dict(meishi=[60,132,228,288],mirror=[60,132,216,276],card=[60,144,228,288],jbox=([24] if hook=='B' else [])+[72,156,228,288],pen=[60,144,216,288]); LIGHT=prod in C.COL; res=[]
def ck(n,ok,v): res.append((n,ok,v)); print('PASS' if ok else 'FAIL',n,v)
def probe():
    if shutil.which('ffprobe') and not os.environ.get('NOFFPROBE'): return json.loads(subprocess.run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',mp4],capture_output=True,text=True).stdout)
    import av   # ffprobe 가 없는 PC 용. 같은 항목을 PyAV 로 읽는다
    c=av.open(mp4); O=[]; fr=lambda x:f'{x.numerator}/{x.denominator}'
    for s in c.streams:
        k=s.codec_context
        if s.type=='video': O.append(dict(codec_type='video',width=k.width,height=k.height,r_frame_rate=fr(s.base_rate),avg_frame_rate=fr(s.average_rate),profile=k.profile,pix_fmt=k.pix_fmt,color_space='bt709' if int(k.colorspace)==1 else str(k.colorspace),bit_rate=s.bit_rate or k.bit_rate))
        else: O.append(dict(codec_type='audio',codec_name=k.name,channels=k.layout.nb_channels,sample_rate=str(k.sample_rate),bit_rate=s.bit_rate or k.bit_rate))
    V=next(o for o in O if o['codec_type']=='video'); q=[f.interlaced_frame for f in c.decode(video=0)]; V['nb_read_frames']=len(q); V['field_order']='interlaced' if any(q) else 'progressive'
    return dict(streams=O,format=dict(duration=c.duration/1e6,size=pathlib.Path(mp4).stat().st_size))
j=probe()
v=next(s for s in j['streams'] if s['codec_type']=='video'); au=next((s for s in j['streams'] if s['codec_type']=='audio'),None); W,H=int(v['width']),int(v['height'])
want=(960,540) if prev else (1920,1080)
ck('해상도',(W,H)==want,f'{W}x{H}'); ck('24fps 고정',v['r_frame_rate']==v['avg_frame_rate']=='24/1',v['avg_frame_rate']); ck('360프레임',int(v['nb_read_frames'])==360,v['nb_read_frames'])
ck('H.264 Main, yuv420p, 프로그레시브, bt709',v['profile']=='Main' and v['pix_fmt']=='yuv420p' and v.get('field_order','progressive')=='progressive' and v.get('color_space')=='bt709',f"{v['profile']} {v['pix_fmt']} {v.get('field_order')} {v.get('color_space')}")
br=int(v['bit_rate'])/1e6; ck('비트레이트 '+('(미리보기 1 이상)' if prev else '12~20Mbps'),br>=1 if prev else 12<=br<=20,f'{br:.1f}Mbps')
ck('길이 15.0초',abs(float(j['format']['duration'])-15)<.05,j['format']['duration']); ck('500MB 이하',int(j['format']['size'])<5e8,f"{int(j['format']['size'])/1e6:.1f}MB")
if au:
    ck('AAC 스테레오 48kHz 96kbps 이상',au['codec_name']=='aac' and au['channels']==2 and au['sample_rate']=='48000' and int(au['bit_rate'])>=96000,f"{au['codec_name']} {au['channels']}ch {au['sample_rate']} {int(au['bit_rate'])//1000}k")
    r=subprocess.run(['ffmpeg','-hide_banner','-i',mp4,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); P=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1]); ck('음량 -22~-18 LUFS, 피크 -3dBTP 이하',-22<=I<=-18 and P<=-3,f'{I} LUFS, {P} dBTP')
cap=cv2.VideoCapture(mp4); F=[]
while True:
    ok,f=cap.read()
    if not ok: break
    F.append(f)
Y=np.array([cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).mean() for f in F])
for n,f in (('첫',F[0]),('마지막',F[-1])):
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32); e=np.median(np.concatenate([g[:H//15].ravel(),g[-H//15:].ravel(),g[:,-W//40:].ravel()])); a=((np.abs(g-e) if LIGHT else g-e)>6).mean()   # 밝은 공간은 배경이 이미 밝으므로 '배경과 다른 면적'으로 비어 있지 않은지 본다
    ck(f'{n} 프레임 휘도 24 이상, 배경'+('과 다른' if LIGHT else '보다 밝은')+' 면적 25% 이상',g.mean()>=24 and a>=.25,f'{g.mean():.0f}, {a:.0%}')
d=np.abs(np.diff(Y)); cut=[c-1 for c in CUTS[prod]]; nc=np.delete(d,cut)
ck('연속 프레임 휘도 변화 12 이하',nc.max()<=12,f'{nc.max():.2f} ({np.argmax(np.where(np.isin(np.arange(len(d)),cut),0,d))}프레임)'); ck('컷 지점 40 이하',d[cut].max()<=40,', '.join(f'{x:.1f}' for x in d[cut]))
ck('끝에서 처음 이음매 40 이하',abs(Y[0]-Y[-1])<=40,f'{abs(Y[0]-Y[-1]):.1f}')
flick=0   # 1초 창 안에서 3 이상 오르내림이 2번 넘게 반복되는지
for a,b in zip([0]+CUTS[prod],CUTS[prod]+[360]):
    s=Y[a:b]; last=s[0]; dirn=0; tn=[]
    for i,x in enumerate(s):
        if abs(x-last)>=3:
            q=np.sign(x-last); 
            if dirn and q!=dirn: tn.append(i)
            dirn=q; last=x
        elif dirn and (x-last)*dirn>0: last=x
    flick=max([flick]+[sum(1 for u in tn if t<=u<t+24) for t in tn])
ck('1초 안의 명암 반복 없음',flick<2,f'방향 전환 최대 {flick}회')
bars=[k for k in range(0,360,12) for s in (F[k][:4],F[k][-4:],F[k][:,:4],F[k][:,-4:]) if s.std()<.4 and s.mean()<8]; ck('단색 검은 띠 없음',not bars,f'{len(bars)}건')
def L(x): x=np.asarray(x,float)/255; x=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); return x@np.array([.2126,.7152,.0722])
IV=L(C.COL.get(prod,C.IVORY)); used=[]
for a,b,hk,items in C.COPY[prod]:
    if hk and hk!=hook: continue
    m=np.asarray(C.draw(items)); y,x=np.where(m>40); full=[f for f in range(a,b) if (f-a)>=C.FADE and (b==360 or b-1-f>=6)]
    m2=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA); bb=cv2.dilate((m2>5).astype(np.uint8),np.ones((9,9)))-cv2.dilate((m2>5).astype(np.uint8),np.ones((5,5))); lo=99
    for f in full[::6]: q=L(F[f][:,:,::-1][bb>0]); lo=min(lo,(np.percentile(q,2)+.05)/(IV+.05) if LIGHT else (IV+.05)/(np.percentile(q,98)+.05))
    t=' / '.join(i[0] for i in items); used+=[i[0] for i in items]
    ck(f'자막 「{t}」',x.min()>=115 and x.max()<=1805 and y.min()>=65 and y.max()<=1015 and not((x>1440)&(y>864)).any() and lo>=7 and len(full)>=43,f'x {x.min()}~{x.max()} y {y.min()}~{y.max()}, 대비 {lo:.1f}:1, 완전히 보임 {len(full)}프레임')
al=[i[0] for c in C.COPY[prod] for i in c[3]]; ck('문구가 콘티와 글자까지 같음, 한글 없음',al==SPEC[prod] and not any('\uac00'<=ch<='\ud7a3' or '\u3130'<=ch<='\u318f' for ch in ''.join(al)),f'{len(al)}개')
lines=[f'# QA {prod} 훅 {hook}{" 미리보기" if prev else ""}','',f'파일: `{pathlib.Path(mp4).name}`','','| 항목 | 결과 | 값 |','|---|---|---|']+[f'| {n} | {"통과" if o else "**실패**"} | {x} |' for n,o,x in res]
(R/f'05_qa/QA_{prod}_{hook}{tag}.md').write_text('\n'.join(lines)+'\n')
T=[cv2.resize(F[k],(480,270),interpolation=cv2.INTER_AREA) for k in range(0,360,12)]
for k,i in zip(range(0,360,12),T): cv2.putText(i,str(k),(6,18),0,.5,(80,220,255),1)
cv2.imwrite(str(R/f'05_qa/contact_{prod}_{hook}{tag}.png'),np.vstack([np.hstack(T[i:i+5]) for i in range(0,30,5)]))
ph=[cv2.resize(F[k],(360,202),interpolation=cv2.INTER_AREA) for k in (10,30,100,200,260,340)]; cv2.imwrite(str(R/f'05_qa/phone_{prod}_{hook}{tag}.png'),np.vstack([np.hstack(ph[:3]),np.hstack(ph[3:])]))
print('전체',sum(o for _,o,_ in res),'/',len(res))
