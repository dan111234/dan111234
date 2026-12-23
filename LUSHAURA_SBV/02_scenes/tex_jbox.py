"""보석함 문양 텍스처. 쌍합은 배경 없는 3/4 원본에서 다섯 면을, 서랍 나비는 정면 사진에서, 작은 상자 3종은 윗면과 앞면 사진에서 편다. 픽셀은 원근 보정과 확대만 한다."""
import cv2, numpy as np, pathlib
R=pathlib.Path(__file__).resolve().parents[1]; S=R/'00_src/jbox'; D=R/'01_textures/jbox'; D.mkdir(parents=True,exist_ok=True)
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def warp(im,q,w,h): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h),flags=cv2.INTER_LANCZOS4)
def save(n,a,lo=.20,hi=.44,paint=False,black=True,wipe=()):
    f=a.astype(np.float32)/255; hs=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); v=hs[...,2]; m=ss(v,lo,hi)
    if paint: p=ss(hs[...,1],.55,.75)*ss(v,.15,.3)*(((hs[...,0]<140)|(hs[...,0]>290))); m=m*(1-.75*cv2.GaussianBlur(p.astype(np.float32),(0,0),1.2))
    for x0,y0,x1,y1 in wipe: m[y0:y1,x0:x1]=0; f[y0:y1,x0:x1]=.03
    if black: k=np.maximum(ss(v,.10,.26),0)[...,None]; f=f*k+.045*(1-k)      # 문양이 아닌 바탕은 몸체와 같은 검정으로 통일
    for x0,y0,x1,y1 in wipe: f[y0:y1,x0:x1]=.045
    cv2.imwrite(str(D/f'{n}_art.png'),(f*255+.5).clip(0,255).astype(np.uint8)); cv2.imwrite(str(D/f'{n}_nacre.png'),(m*255).astype(np.uint8)); return f
if __name__=='__main__':
    im=cv2.imread(str(S/'s1_nabi_nukki.png'),-1); a=im[...,3:]/255.; im=(im[...,:3]*a).astype(np.uint8); O=[]
    # 쌍합: 면 이름 -> 네 모서리 (왼위, 오위, 오아래, 왼아래). 폭 70mm, 높이 67mm, 깊이 70mm, 14px/mm
    F=dict(top_l=([[412,99],[876,191],[624,401],[157,297]],980,980),top_r=([[882,191],[1367,290],[1131,508],[630,402]],980,980),front_l=([[157,299],[625,403],[632,846],[170,729]],980,938),front_r=([[630,404],[1131,510],[1118,966],[636,846]],980,938),side_r=([[1131,510],[1367,291],[1368,722],[1118,966]],980,938))
    # 잠금쇠가 붙은 자리는 비운다 (잠금쇠는 3D로 만든다)
    W=dict(front_l=[(760,370,980,600)],front_r=[(0,370,225,600)])
    E=lambda w,h,e:[(0,0,w,e),(0,h-e,w,h),(0,0,e,h),(w-e,0,w,h)]      # 모서리에 비친 가는 선은 문양이 아니다
    for n,(q,w,h) in F.items(): O.append(save('nabi_'+n,warp(im,q,w,h),wipe=list(W.get(n,()))+E(w,h,9)))
    # 잠금쇠 나비 장식: 원본 화소를 그대로 펴서 금속 질감으로 쓴다
    q=cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32([[157,299],[625,403],[632,846],[170,729]]),np.float32([[0,0],[2800,0],[2800,2680],[0,2680]])),(3300,2680),flags=cv2.INTER_LANCZOS4)[1080:1680,2480:3080]; cv2.imwrite(str(D/'latch.png'),q)
    # 서랍 앞판 4개 (정면 사진. 12.24px/mm -> 24px/mm). 바깥 57 x 24.6mm 에 나비만 원래 비율로
    f=cv2.imread(str(S/'3_nabi_front.png'))[:,:,:3]; X=lambda x,y:(20+x/1.5,380+y/1.5); PX=(895-38)/1.5/70
    for n,(cx,cy) in dict(l_up=(469,216),l_lo=(471,524),r_up=(1355,216),r_lo=(1356,524)).items():
        c=X(cx,cy); w2,h2=57/2*PX,20/2*PX; b=warp(f,[[c[0]-w2,c[1]-h2],[c[0]+w2,c[1]-h2],[c[0]+w2,c[1]+h2],[c[0]-w2,c[1]+h2]],1368,480); t=np.full((590,1368,3),12,np.uint8); t[62:542]=b
        O.append(cv2.resize(save('drawer_'+n,t,wipe=[(470,0,900,330),(0,0,1368,92),(0,0,14,590),(1354,0,1368,590),(0,560,1368,590)]),(980,938)))
    # 작은 상자 3종: 윗면(정면 사진), 앞면(3/4 사진. 잠금쇠 포함)
    k=1254/784; o=lambda P,y0,x0=0:[[ (x-x0)*k,(y-y0)*k] for x,y in P]
    T=dict(hak=(o([[813,9],[1529,9],[1529,747],[813,747]],0,784),1200,1200),songhak=(o([[811,907],[1541,907],[1541,1437],[811,1437]],784,784),1320,900),mokdan=(o([[814,1711],[1534,1711],[1534,2190],[814,2190]],1568,784),1620,1080))
    for n,(q,w,h) in T.items(): O.append(cv2.resize(save('mini_top_'+n,warp(cv2.imread(str(S/f'mini_2_{n}_top.png'))[:,:,:3],q,w,h),paint=n!='hak',wipe=E(w,h,22) if n=='hak' else ()),(980,938)))
    G=dict(hak=('mini_1_hak',o([[291,518],[764,296],[747,512],[291,733]],0),1200,720),songhak=('mini_songhak1',o([[10,1119],[656,1284],[643,1545],[33,1360]],784),1320,720),mokdan=('mini_1_mokdan',o([[173,2108],[760,1914],[752,2088],[181,2276]],1568),1620,660))
    for n,(p,q,w,h) in G.items(): O.append(cv2.resize(save('mini_front_'+n,warp(cv2.imread(str(S/f'{p}.png'))[:,:,:3],q,w,h),paint=n!='hak'),(980,938)))
    O=[cv2.resize(x,(480,460)) for x in O]; 
    while len(O)%5: O.append(O[0]*0+.4)
    cv2.imwrite(str(R/'05_qa/tex_check_jbox.png'),(np.vstack([np.hstack(O[i:i+5]) for i in range(0,len(O),5)])*255).astype(np.uint8))
