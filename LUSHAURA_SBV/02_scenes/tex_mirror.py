"""손거울 문양 텍스처: 정면 사진의 문양 원(살짝 타원) -> 900px 원. 픽셀은 원본 그대로, 원근 보정만 한다."""
import cv2,numpy as np,pathlib
R=pathlib.Path(__file__).resolve().parents[1]; C0=(610,612); N=900
# 중심 C0 에서 45도 간격(오른쪽부터 시계방향)으로 잰 문양 경계 반지름 px
EDGE=dict(maehwa=('01_N_maehwa',(443,440,442,450,450,443,443,443)),kkotnabi=('02_N_kkotnabi',(440,450,457,452,445,435,440,442)),
 chochungdo=('03_N_chochungdo',(442,438,448,457,465,453,447,443)),nabi=('04_K_nabi_white',(447,442,445,453,467,458,455,452)),mokdan=('05_K_mokdan_white',(442,442,453,462,460,440,435,432)))
WHITE=('chochungdo','nabi','mokdan')     # 바탕 전체가 자개인 문양
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
d=R/'01_textures/mirror'; d.mkdir(parents=True,exist_ok=True)
for n,(src,rad) in EDGE.items():
    im=cv2.imread(str(R/f'00_src/mirror/{src}.png')); a=np.radians(np.arange(8)*45); x=C0[0]+np.array(rad)*np.cos(a); y=C0[1]+np.array(rad)*np.sin(a)
    # 축이 나란한 타원 최소제곱
    A=np.c_[x*x,y*y,x,y]; p=np.linalg.lstsq(A,np.ones(8),rcond=None)[0]; cx,cy=-p[2]/2/p[0],-p[3]/2/p[1]; k=1+p[0]*cx*cx+p[1]*cy*cy; rx,ry=np.sqrt(k/p[0])-4,np.sqrt(k/p[1])-4
    g=(np.arange(N)+.5)/N*2-1; X,Y=np.meshgrid(cx+g*rx,cy+g*ry); art=cv2.remap(im,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LANCZOS4)
    hsv=cv2.cvtColor(art.astype(np.float32)/255,cv2.COLOR_BGR2HSV); Sa,V=hsv[...,1],hsv[...,2]
    m=ss(V,.45,.72)*(1-.75*ss(Sa,.30,.60)) if n in WHITE else ss(V,.16,.40)
    cv2.imwrite(str(d/f'{n}_art.png'),art); cv2.imwrite(str(d/f'{n}_nacre.png'),(m*255).astype(np.uint8))
    print(n,f'중심 {cx:.1f},{cy:.1f} 반지름 {rx:.1f}x{ry:.1f} 확대 {N/2/rx:.2f}배 자개 {m.mean()*100:.0f}%')
