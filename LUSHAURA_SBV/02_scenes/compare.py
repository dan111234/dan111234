"""원본 사진 vs 렌더(중립 조명) 비교 이미지. 학/달 확대 포함"""
import cv2,numpy as np,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[1]; n=sys.argv[1]
a=cv2.imread(str(R/f'00_src/meishi/front_{n}.png')); b=cv2.imread(str(R/f'03_frames/meishi_style/neutral_{n}.png'))
b=cv2.resize(b,(1254,1254),interpolation=cv2.INTER_AREA)
c=lambda x:x[235:1030]; z=lambda x,r:cv2.resize(x[r[1]:r[3],r[0]:r[2]],(627,418),interpolation=cv2.INTER_CUBIC)
r1,r2=(320,390,680,630),(690,540,1050,780)
row=lambda x:np.vstack([c(x),np.hstack([z(x,r1),z(x,r2)])])
W=np.hstack([row(a),np.full((795+418,20,3),255,np.uint8),row(b)]); cv2.imwrite(str(R/f'05_qa/compare_{n}.png'),W)
A=a[286:934,57:1194].astype(np.float32); B=b[286:934,57:1194].astype(np.float32)
g=lambda x:cv2.cvtColor(x.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32); (dx,dy),resp=cv2.phaseCorrelate(g(A),g(B))
print('정합 어긋남 px',round(dx,2),round(dy,2),'명암 상관',round(float(np.corrcoef(g(A).ravel(),g(B).ravel())[0,1]),3))
h=lambda x:cv2.cvtColor(x/255,cv2.COLOR_BGR2HSV); HA,HB=h(A),h(B); m=(HA[...,2]>.45)&(HA[...,1]>.2)
d=np.abs((HA[...,0]-HB[...,0]+180)%360-180)[m]; print('색상각 차이 중앙값',round(float(np.median(d)),1),'도, 채도',round(float(HA[...,1][m].mean()),2),'->',round(float(HB[...,1][m].mean()),2),'명도',round(float(HA[...,2][m].mean()),2),'->',round(float(HB[...,2][m].mean()),2))
