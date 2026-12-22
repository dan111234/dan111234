"""명함케이스 문양 텍스처: 정면 사진 -> 편 문양(art), 자개 마스크(nacre), 불투명 색 마스크(paint). 픽셀은 원본 그대로."""
import cv2, numpy as np, pathlib
R=pathlib.Path(__file__).resolve().parents[1]
# 문양판 네 변 (px): 여러 주사선에서 금속->검정 전환점의 중앙값
RECT=dict(unkaku=(57,286,1194,934), songhak=(57,286,1194,934), sipjangsaeng=(57,284,1196,934))
# 직접 보고 고친 목록: 십장생은 학 머리 1개만 불투명 색 (해, 영지, 복숭아는 결이 보이는 자개)
KEEP=dict(sipjangsaeng=[(785,253)])
TOPDARK=dict(sipjangsaeng=26)  # 위쪽 가장자리 사진 반사는 자개가 아님
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
for n,(x0,y0,x1,y1) in RECT.items():
    im=cv2.imread(str(R/f'00_src/meishi/front_{n}.png'))
    art=im[y0:y1,x0:x1]; f=art.astype(np.float32)/255
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); H,Sa,V=cv2.split(hsv)
    red=(((H<16)|(H>344))&(Sa>.62)&(V>.35)).astype(np.uint8)
    # 학 머리만: 작은 덩어리. 십장생의 해/영지는 결이 보이는 자개라 제외
    k,lab,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(red,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)))
    paint=np.zeros(V.shape,np.float32); info=[]
    for i in range(1,k):
        x,y,w,h,a=st[i]
        if n in KEEP and (x,y) not in KEEP[n]: continue
        if 25<a<900: paint[lab==i]=1; info.append((x,y,w,h,a))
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
