"""자막이 제품과 겹치는지: 자막 없는 원본 프레임에서 글자 둘레 안에 윤곽선이 있으면 실패. overlap.py meishi A 프레임폴더 훅B폴더 [프레임,...]"""
import sys,cv2,numpy as np,pathlib,captions as C
prod,hook,A,B=sys.argv[1:5]; only=set(map(int,sys.argv[5].split(','))) if len(sys.argv)>5 else None; bad=0
for a,b,hk,items in C.COPY[prod]:
    if hk and hk!=hook: continue
    m=cv2.resize(np.asarray(C.draw(items)),(960,540),interpolation=cv2.INTER_AREA); m=cv2.dilate((m>20).astype(np.uint8),np.ones((13,13)))   # 1080p 기준 약 12px 여유
    w=[]
    for f in range(a,b):
        if only and f not in only: continue
        g=cv2.imread(str(pathlib.Path(B if hook=='B' and f<C.HOOK[prod] else A)/f'{f:04d}.png'),0); g=cv2.GaussianBlur(cv2.resize(g,(960,540),interpolation=cv2.INTER_AREA),(0,0),1.2)
        n=int((cv2.Canny(g,18,40)[m>0]>0).sum()); w.append((n,f))
    if w: n,f=max(w); bad+=n>0; print('FAIL' if n else 'PASS',items[0][0],f'윤곽선 {n}px (프레임 {f}), 겹친 프레임 {sum(x>0 for x,_ in w)}/{len(w)}')
sys.exit(bool(bad))
