"""장면 프레임의 문양판을 특징점으로 펴서 원본 사진과 색 비교. 사용: color_scene.py 문양 프레임.png ..."""
import cv2,numpy as np,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[1]; n=sys.argv[1]
A=cv2.imread(str(R/f'01_textures/meishi/{n}_art.png')); mk=cv2.imread(str(R/f'01_textures/meishi/{n}_nacre.png'),0); h,w=mk.shape
sift=cv2.SIFT_create(6000); ka,da=sift.detectAndCompute(cv2.cvtColor(A,cv2.COLOR_BGR2GRAY),None)
for f in sys.argv[2:]:
    b=cv2.imread(f); s=1600/b.shape[1]; b=cv2.resize(b,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    kb,db=sift.detectAndCompute(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),None)
    g=[x for x,y in cv2.BFMatcher().knnMatch(db,da,k=2) if x.distance<.75*y.distance]
    H,inl=cv2.findHomography(np.float32([kb[m.queryIdx].pt for m in g]),np.float32([ka[m.trainIdx].pt for m in g]),cv2.RANSAC,4)
    B=cv2.warpPerspective(b,H,(w,h)); bl=lambda x:cv2.GaussianBlur(x.astype(np.float32),(0,0),2.5)/255
    m=cv2.erode(mk,np.ones((5,5)))>240; k=cv2.dilate(mk,np.ones((9,9)))<10
    LA,LB=[cv2.cvtColor(bl(x),cv2.COLOR_BGR2LAB) for x in (A,B)]; C=lambda L:np.hypot(L[...,1],L[...,2])[m]
    blown=((B.min(2)>=245)&m).sum()/m.sum()*100
    hd=np.degrees(np.arctan2(LA[...,2],LA[...,1])-np.arctan2(LB[...,2],LB[...,1])); hd=np.abs((hd+180)%360-180)[m][C(LA)>8]
    print('/'.join(pathlib.Path(f).parts[-2:]),f'일치점 {int(inl.sum())} | 채도C* {C(LA).mean():.1f} -> {C(LB).mean():.1f} | L* {LA[...,0][m].mean():.0f} -> {LB[...,0][m].mean():.0f} | 색상각 차 {np.median(hd):.0f}도 | 검정 L* {LB[...,0][k].mean():.0f} | 하얗게 날아간 자개 {blown:.1f}%')
