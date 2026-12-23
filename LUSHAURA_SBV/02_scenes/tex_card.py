"""카드케이스 문양 텍스처: 정면 사진에서 문양판 네 변을 찾아 편다 -> art, nacre. 픽셀은 원근 보정과 확대만 한다."""
import cv2, numpy as np, pathlib
R=pathlib.Path(__file__).resolve().parents[1]; D=R/'01_textures/card'; D.mkdir(parents=True,exist_ok=True); W,H=1776,1040   # 88.8 x 52mm, 20px/mm
Q=dict(yong=[[222.5,365],[1047.5,362.5],[1062.5,840.6],[230,846]],songhak=[[223,365],[1042,365],[1056,843],[226,843]])   # 눈으로 읽은 모서리(px). 아래에서 다시 맞춘다
def fit(P,rng):
    best=None
    for _ in range(500):
        i,j=rng.choice(len(P),2,replace=False); e=P[j]-P[i]; L=np.linalg.norm(e)
        if L<80: continue
        w=np.abs((P-P[i])@np.array([-e[1],e[0]])/L)<1.
        if best is None or w.sum()>best.sum(): best=w
    vx,vy,x,y=cv2.fitLine(P[best].astype(np.float32),cv2.DIST_L2,0,.01,.01).ravel(); return np.cross([x,y,1],[x+vx,y+vy,1]),int(best.sum())
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
for n,q in Q.items():
    im=cv2.imread(str(R/f'00_src/card/3_{n}.png'))[:,:,:3]; q=np.float32(q); c=q.mean(0); f=cv2.GaussianBlur(im,(0,0),.8).astype(np.float32); V=f.max(2); ln=[]; rng=np.random.default_rng(0)
    for k in range(4):
        p0,p1=q[k],q[(k+1)%4]; d=(p1-p0)/np.linalg.norm(p1-p0); nm=np.array([-d[1],d[0]]); nm=nm if (c-p0)@nm>0 else -nm; P=[]
        for t in np.linspace(.08,.92,240):
            o=p0+(p1-p0)*t; v=np.arange(-12,12,.25); s=cv2.remap(V,*[np.float32([o[i]+nm[i]*v]) for i in (0,1)],cv2.INTER_LINEAR)[0]; g=s[4:]-s[:-4]; i=int(np.argmin(g))
            if g[i]<-35: P.append(o+nm*(v[i+2]))
        l,m=fit(np.array(P),rng); ln.append(l); print(n,'변',k,'맞은 점',m,'/',len(P))
    X=lambda a,b:(lambda z:z[:2]/z[2])(np.cross(a,b)); C=np.float32([X(ln[k-1],ln[k]) for k in range(4)]); print(n,C.round(1).tolist()); C+=(c-C)/np.linalg.norm(c-C,axis=1,keepdims=True)*2.4
    art=cv2.warpPerspective(im,cv2.getPerspectiveTransform(C,np.float32([[0,0],[W,0],[W,H],[0,H]])),(W,H),flags=cv2.INTER_LANCZOS4)
    b=cv2.GaussianBlur(art,(0,0),1.6).astype(np.float32); art=np.clip(art+.35*(art-b),0,255).astype(np.uint8)   # 확대로 무뎌진 선만 살짝 또렷하게
    h=cv2.cvtColor(art.astype(np.float32)/255,cv2.COLOR_BGR2HSV); hu,sa,v=cv2.split(h)
    paint=ss(sa,.5,.68)*((hu<48)|(hu>285))*ss(v,.12,.25); paint=cv2.GaussianBlur(paint.astype(np.float32),(0,0),1.2)   # 입속 자주색, 여의주 둘레 황토색은 불투명 색
    nac=ss(v,.18,.42)*(1-.8*np.clip(paint,0,1)); cv2.imwrite(str(D/f'{n}_art.png'),art); cv2.imwrite(str(D/f'{n}_nacre.png'),(nac*255).astype(np.uint8)); print(n,'확대',round(W/np.linalg.norm(C[1]-C[0]),2))
