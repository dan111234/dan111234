"""볼펜 문양: 확대 사진을 똑바로 세우고 원통을 편다 (x = R sin θ). 가로 -90~90도, 세로 아래 몸체 전체. 바깥쪽 70도부터는 검정으로 지운다.
네 사진은 같은 몸체라 폭은 공통 값을 쓰고, 네 장에 똑같이 나타나는 세로 하이라이트는 문양에서 뺀다."""
import cv2, numpy as np, pathlib
R=pathlib.Path(__file__).resolve().parents[1]; D=R/'01_textures/pen'; D.mkdir(parents=True,exist_ok=True); H,W=1160,600; N=('yong','kkothak','maehwa_white','maehwa_red')
WID=([43,180,340,500,660,820,900,980,1060,1150],[211,208,207,206,202,192,186,176,164,151])      # 세운 사진의 y -> 몸체 폭(px), 18.7px/mm
WIPE=dict(yong=[(0,40,150,230),(937,1035,163,176),(1035,1160,140,230)],kkothak=[(0,70,120,160),(0,62,100,185),(955,1160,100,240)],maehwa_white=[(785,1160,207,232),(870,1160,150,240)],maehwa_red=[(785,1160,207,232),(870,1160,150,240)])
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def edges(r,ys):
    g=cv2.GaussianBlur(r.max(2).astype(np.float32),(0,0),1); o=[]
    for y in ys:
        x=np.where(g[y]<205)[0]
        if len(x)>60: o.append((y,x.min(),x.max()))
    return np.array(o,float)
def line(x,v):
    k=np.ones(len(x),bool)
    for _ in range(10): p=np.polyfit(x[k],v[k],1); z=np.abs(np.polyval(p,x)-v); k=z<max(1.2,2*np.median(z))
    return p
T=[]
for n in N:
    im=cv2.imread(str(R/f'00_src/pen/2_{n}.png'))[:,:,:3]; E=edges(im,range(110,1100,4)); p=line(E[:,0],(E[:,1]+E[:,2])/2); th=np.degrees(np.arctan(p[0]))
    for _ in range(3):      # 세운 뒤 남은 기울기를 다시 잰다
        M=cv2.getRotationMatrix2D((np.polyval(p,627),627),-th,1); M[0,2]+=300-np.polyval(p,627); r=cv2.warpAffine(im,M,(600,1400),flags=cv2.INTER_LANCZOS4,borderValue=(255,255,255)); E=edges(r,range(60,1130,4)); q=line(E[:,0],(E[:,1]+E[:,2])/2); th+=np.degrees(np.arctan(q[0]))
    ys=np.linspace(43,1150,H); w=np.interp(ys,*WID)/2; k=np.ones(25)/25; w=np.convolve(np.pad(w,12,'edge'),k,'valid'); c=np.polyval(q,ys); a=np.linspace(-90,90,W)
    t=cv2.remap(r,(c[:,None]+w[:,None]*np.sin(np.radians(a))).astype(np.float32),np.repeat(ys[:,None],W,1).astype(np.float32),cv2.INTER_LANCZOS4).astype(np.float32)/255; T.append(t); print(n,'기울기',round(float(-th),2),'중심',round(float(np.polyval(q,600)),1),'잰 폭-공통 폭(중앙값)',round(float(np.median(E[:,2]-E[:,1]-np.interp(E[:,0],*WID))),1))
Vm=np.min([cv2.GaussianBlur(t.max(2),(0,0),1.2) for t in T],0); P=[]      # 문양이 없는 행에서 하이라이트 줄의 위치를 찾아 전체로 잇는다
for y in list(range(20,60,2))+list(range(960,1085,4)): x=150+int(np.argmax(Vm[y,150:270])); P.append((y,x,Vm[y,x]))
P=np.array(P); q=line(P[:,0],P[:,1]); cx=np.polyval(q,np.arange(H)); pk=float(np.percentile(P[:,2],95)); print('하이라이트 위치',cx[[0,600,1159]].round(),'밝기 최대',round(pk,2),'위/아래',P[:20,2].mean().round(2),P[20:,2].mean().round(2))
hl=pk*np.exp(-np.clip(np.abs(np.arange(W)[None]-cx[:,None])-13,0,None)**2/(2*7.**2)).astype(np.float32); O=[]; a=np.linspace(-90,90,W)
for n,t in zip(N,T):
    v=cv2.GaussianBlur(t.max(2),(0,0),.7); lo=np.maximum(.42,hl+.05); m=ss(v,lo,lo+.13)*(1-ss(np.abs(a),70,77))[None]; m[:14]=0; m[-70:]=0
    for y0,y1,x0,x1 in WIPE[n]: m[y0:y1,x0:x1]=0      # 문양이 없는 자리에 남은 하이라이트 조각 (보고 지정)
    L=cv2.connectedComponentsWithStats((m>.35).astype(np.uint8))
    for i in range(1,L[0]):
        if L[2][i][4]<70: m[L[1]==i]=0
    t=np.clip(t-.18*hl[...,None],0,1)*m[...,None]+.02*(1-m[...,None]); cv2.imwrite(str(D/f'{n}_art.png'),(t*255).astype(np.uint8)); cv2.imwrite(str(D/f'{n}_nacre.png'),(m*255).astype(np.uint8)); O+=[t,np.repeat(m[...,None],3,2)]
O.append(np.repeat(hl[...,None],3,2)); cv2.imwrite(str(R/'05_qa/tex_check_pen.png'),(np.hstack(O)*255).clip(0,255).astype(np.uint8))
