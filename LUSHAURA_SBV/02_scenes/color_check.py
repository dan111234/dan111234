"""정합 후 자개 화소의 색을 원본 사진과 비교. 사용: color_check.py 문양 렌더.png ..."""
import cv2,numpy as np,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[1]; n=sys.argv[1]
a=cv2.imread(str(R/f'00_src/meishi/front_{n}.png')).astype(np.float32); mk=cv2.imread(str(R/f'01_textures/meishi/{n}_nacre.png'),0)
g=lambda x:cv2.cvtColor(x.astype(np.uint8),cv2.COLOR_BGR2GRAY)
sl=(slice(286,934),slice(57,1194))
for f in sys.argv[2:]:
    b=cv2.resize(cv2.imread(f),(1254,1254),interpolation=cv2.INTER_AREA)
    M=np.eye(2,3,dtype=np.float32); M[1,2]=7
    cc,M=cv2.findTransformECC(g(a)[sl],g(b)[sl],M,cv2.MOTION_AFFINE,(3,200,1e-6))
    B=cv2.warpAffine(b[sl],M,(1137,648),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP).astype(np.float32); A=a[sl]
    k=(1,1); A=cv2.GaussianBlur(A,(0,0),2); B=cv2.GaussianBlur(B,(0,0),2)
    m=cv2.erode(mk,np.ones((5,5)))>240; blk=cv2.dilate(mk,np.ones((9,9)))<10
    LA,LB=[cv2.cvtColor(x/255,cv2.COLOR_BGR2LAB) for x in (A,B)]; C=lambda L:np.hypot(L[...,1],L[...,2])[m]
    hd=np.degrees(np.arctan2(LA[...,2],LA[...,1])-np.arctan2(LB[...,2],LB[...,1])); hd=np.abs((hd+180)%360-180)[m][C(LA)>8]
    print(pathlib.Path(f).parent.name,f'상관 {cc:.3f} | 채도C* {C(LA).mean():.1f} -> {C(LB).mean():.1f} | L* {LA[...,0][m].mean():.0f} -> {LB[...,0][m].mean():.0f} | 색상각 차 중앙값 {np.median(hd):.0f}도 | 검정 L* {LA[...,0][blk].mean():.0f} -> {LB[...,0][blk].mean():.0f}')
