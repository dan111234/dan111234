"""명함케이스 문양 텍스처: 정면 사진 -> 편 문양(art), 자개 마스크(nacre), 불투명 색 마스크(paint). 픽셀은 원본 그대로."""
import cv2, numpy as np, pathlib
R=pathlib.Path(__file__).resolve().parents[1]
# 문양판 네 변 (px): 여러 주사선에서 금속->검정 전환점의 중앙값
RECT=dict(unkaku=(57,286,1194,934), songhak=(57,286,1194,934), sipjangsaeng=(57,284,1196,934))
# 직접 보고 고친 목록: 십장생은 학 머리 1개만 불투명 색 (해, 영지, 복숭아는 결이 보이는 자개)
KEEP=dict(sipjangsaeng=[(785,253)])
TOPDARK=dict(sipjangsaeng=26)  # 위쪽 가장자리 사진 반사는 자개가 아님
# 실물 대조 결과 구름학과 송학은 정면 컷이 실물과 달라(구름 모양, 붉은 머리) 실물과 같은 3/4 컷을 정면으로 펴서 쓴다. 값은 문양판 네 모서리(px)
REAL=dict(unkaku=[[302,166],[926,497],[674,816],[50,447]],songhak=[[300,176],[912,510],[676,806],[78,436]])
OUT=(1706,972)
def flatten(n):
    """문양판과 금속 테두리의 경계를 네 변에서 찾아 직선으로 맞추고, 네 직선의 교점으로 편다. 픽셀은 원근 보정과 확대만 한다"""
    W,H=OUT; im=cv2.imread(str(R/f'00_src/meishi/real_{n}.png'))[:,:,:3]; q=np.float32(REAL[n]); c=q.mean(0)
    f=cv2.GaussianBlur(im,(0,0),1).astype(np.float32); mx,mn=f.max(2),f.min(2); metal=((mx-mn)/np.maximum(mx,1)<.13)&(mx>70)
    lines=[]
    for k in range(4):
        p0,p1=q[k],q[(k+1)%4]; d=(p1-p0)/np.linalg.norm(p1-p0); nm=np.array([-d[1],d[0]]); nm=nm if (c-p0)@nm>0 else -nm; P=[]
        for t in np.linspace(.12,.88,160):
            o=p0+(p1-p0)*t; run=0
            for v in np.arange(-26,22,.5):      # 바깥에서 안쪽으로: 금속이 끝나는 마지막 지점
                x,y=o+nm*v; m=metal[int(round(y))%1000,int(round(x))%1000]; run=run+1 if m else run
                if not m and run>=6: P.append((x,y)); break
        P=np.array(P); best=None; rng=np.random.default_rng(0)
        for _ in range(400):
            i,j=rng.choice(len(P),2,replace=False); e=P[j]-P[i]; L=np.linalg.norm(e)
            if L<60: continue
            w=np.abs((P-P[i])@np.array([-e[1],e[0]])/L)<1.2
            if best is None or w.sum()>best.sum(): best=w
        vx,vy,x0,y0=cv2.fitLine(P[best].astype(np.float32),cv2.DIST_L2,0,.01,.01).ravel(); lines.append((vx,vy,x0,y0)); print(n,'변',k,'맞은 점',int(best.sum()),'/',len(P))
    def X(a,b): A=np.array([[a[0],-b[0]],[a[1],-b[1]]]); s=np.linalg.solve(A,np.array([b[2]-a[2],b[3]-a[3]])); return [a[2]+a[0]*s[0],a[3]+a[1]*s[0]]
    C=np.float32([X(lines[(k-1)%4],lines[k]) for k in range(4)]); print(n,'모서리',C.round(1).tolist())
    D=np.float32([[0,0],[W,0],[W,H],[0,H]])
    for it in range(3):     # 편 그림에서 남은 금속 띠를 재고 네 변을 안쪽으로 옮긴다
        T=cv2.getPerspectiveTransform(C,D); a=cv2.warpPerspective(im,T,OUT,flags=cv2.INTER_LANCZOS4)
        g=cv2.GaussianBlur(a,(0,0),1.5).astype(np.float32); m=((g.max(2)-g.min(2))<.16*g.max(2)+6)&(g.max(2)>62)
        E=[]
        for v in (m,m[:,::-1].T,m[::-1],m.T):        # 위, 오른쪽, 아래, 왼쪽 -> 모두 "위에서부터" 금속 두께
            top=v[:64]; d=np.argmin(top|(np.arange(64)[:,None]<3),0).astype(float); n0=v.shape[1]; x=np.arange(n0); d[top[:8].mean(0)<.5]=0
            k=(x>.06*n0)&(x<.94*n0); c1=np.polyfit(x[k],d[k],1)
            for _ in range(6): r=np.abs(np.polyval(c1,x)-d)<2.5; c1=np.polyfit(x[k&r],d[k&r],1) if (k&r).sum()>200 else c1
            E.append((max(0,np.polyval(c1,0)),max(0,np.polyval(c1,n0))))
        print(n,'남은 금속(px) 위/오른/아래/왼',[tuple(round(float(q),1) for q in e) for e in E])
        (t0,t1),(r0,r1),(b0,b1),(l0,l1)=E; pad=1.5 if it==2 else 0
        L=lambda p,q:np.cross([*p,1],[*q,1]); Xp=lambda u,v:(lambda z:[z[0]/z[2],z[1]/z[2]])(np.cross(u,v))
        lt=L((0,t0+pad),(W,t1+pad)); lr=L((W-r0-pad,0),(W-r1-pad,H)); lb=L((0,H-b0-pad),(W,H-b1-pad)); ll=L((l0+pad,0),(l1+pad,H))
        C=cv2.perspectiveTransform(np.float32([[Xp(lt,ll),Xp(lt,lr),Xp(lb,lr),Xp(lb,ll)]]),np.linalg.inv(T))[0].astype(np.float32)
    return cv2.warpPerspective(im,cv2.getPerspectiveTransform(C,D),OUT,flags=cv2.INTER_LANCZOS4)
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
for n,(x0,y0,x1,y1) in RECT.items():
    im=cv2.imread(str(R/f'00_src/meishi/front_{n}.png'))
    art=im[y0:y1,x0:x1]
    if n in REAL: art=flatten(n)
    f=art.astype(np.float32)/255
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); H,Sa,V=cv2.split(hsv)
    red=(((H<16)|(H>344))&(Sa>.62)&(V>.35)).astype(np.uint8)
    # 학 머리만: 작은 덩어리. 십장생의 해/영지는 결이 보이는 자개라 제외
    k,lab,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(red,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)))
    paint=np.zeros(V.shape,np.float32); info=[]
    for i in range(1,k):
        x,y,w,h,a=st[i]
        if n in KEEP and (x,y) not in KEEP[n]: continue
        if 25<a<900 and not (n in REAL and a<120): paint[lab==i]=1; info.append((x,y,w,h,a))
    paint=cv2.GaussianBlur(paint,(0,0),.8)
    nac=ss(V,.16,.40)*(1-paint)
    if n in TOPDARK:
        b=np.arange(V.shape[0])[:,None]<TOPDARK[n]; g0=cv2.GaussianBlur(Sa,(0,0),2)<.45
        nac=np.where(b&(V<.45)&g0,0,nac)
    d=R/'01_textures/meishi'; d.mkdir(parents=True,exist_ok=True)
    cv2.imwrite(str(d/f'{n}_art.png'),art)
    cv2.imwrite(str(d/f'{n}_nacre.png'),(nac*255).astype(np.uint8)); cv2.imwrite(str(d/f'{n}_paint.png'),(paint*255).astype(np.uint8))
    g=lambda m:cv2.cvtColor((m*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    cv2.imwrite(str(R/f'05_qa/mask_check_{n}.png'),np.vstack([art,g(nac),g(paint)]))
    print(n,art.shape,'nacre%',round(float(nac.mean())*100,1),'paint blobs',info)
