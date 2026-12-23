"""자막 합성 (3D 아님). 문구는 COPY 한 곳에만 둔다."""
from PIL import Image, ImageDraw, ImageFont, features as pf
import numpy as np, cv2, pathlib, hashlib, os
F=pathlib.Path(__file__).parent/'fonts'
IVORY=(0xF7,0xF3,0xEC); INK=(0x1A,0x1A,0x1A)
def font(kind,size):
    f=ImageFont.truetype(str(F/('notoserifjp_NotoSerifJP_wght.ttf' if kind=='serif' else 'notosansjp_NotoSansJP_wght.ttf')),size)
    f.set_variation_by_axes([600 if kind=='serif' else 500]); return f
# 제품: [(시작,끝,훅, [(문구,서체,크기,x,y기준선,정렬,자간)])]
COPY=dict(meishi=[
 (0,60,'A',[('名刺を出す一瞬が、変わる。','serif',100,115,993,'l',0)]),
 (0,60,'B',[('仕事道具に、美しい一枚を。','serif',100,115,993,'l',0)]),
 (60,132,'',[('光で表情が変わる、螺鈿。','serif',100,115,993,'l',0)]),
 (132,228,'',[('日本の名刺が約10枚','serif',96,905,470,'l',0)]),
 (228,288,'',[('文様は3種類','serif',100,115,993,'l',0)]),
 (288,360,'',[('LUSHAURA','serif',100,1140,515,'l',9),('螺鈿の名刺入れ','sans',76,1140,645,'l',4)]),
],mirror=[
 (0,60,'A',[('この絵、手鏡です。','serif',100,115,993,'l',0)]),
 (0,60,'B',[('ひらく前から、美しい。','serif',100,115,993,'l',0)]),
 (60,132,'',[('光で咲く、螺鈿の梅。','serif',100,115,993,'l',0)]),
 (132,216,'',[('開くと、2面ミラー','serif',100,115,993,'l',0)]),
 (216,276,'',[('手のひらサイズ','serif',100,115,885,'l',0),('約6×6.5cm','sans',76,120,993,'l',0)]),
 (300,360,'',[('LUSHAURA','serif',100,960,815,'c',9),('5つの文様の手鏡','sans',76,960,945,'c',4)]),
],card=[
 (0,60,'A',[('レバーを引くと、スッと。','serif',100,115,993,'l',0)]),
 (0,60,'B',[('龍を、ポケットに。','serif',100,115,993,'l',0)]),
 (60,144,'',[('龍が目を覚ます、螺鈿。','serif',100,115,993,'l',0)]),
 (144,228,'',[('カード最大7枚','serif',100,115,993,'l',0)]),
 (228,288,'',[('アルミ製スライド式','serif',100,115,993,'l',0)]),
 (288,360,'',[('LUSHAURA','serif',100,1140,515,'l',7),('螺鈿のカードケース','sans',72,1140,640,'l',1)]),
],jbox=[
 (0,72,'A',[('この箱、まんなかから開きます。','serif',96,115,993,'l',0)]),
 (0,72,'B',[('閉じれば、ひとつの箱。','serif',96,115,993,'l',0)]),
 (72,156,'',[('隠れていた、4つの引き出し。','serif',96,115,993,'l',0)]),
 (156,228,'',[('指輪もピアスも、ひとつずつ。','serif',96,115,993,'l',0)]),
 (228,288,'',[('木製・約14×7×7cm','serif',96,115,993,'l',0)]),
 (288,360,'',[('LUSHAURA','serif',96,1195,850,'c',8),('螺鈿の宝石箱','sans',76,1195,980,'c',4)]),
],pen=[
 (0,60,'A',[('指先に、龍を。','serif',100,115,993,'l',0)]),
 (0,60,'B',[('一本に、龍が宿る。','serif',100,115,993,'l',0)]),
 (60,144,'',[('漆黒に浮かぶ、螺鈿の輝き。','serif',100,115,993,'l',0)]),
 (144,216,'',[('全長 約13cm','serif',100,115,993,'l',0)]),
 (216,288,'',[('ギフトケース付き','serif',100,115,993,'l',0)]),
 (288,360,'',[('LUSHAURA','serif',100,1130,515,'l',9),('螺鈿のボールペン','sans',76,1130,645,'l',4)]),
])
COL=dict(mirror=INK,jbox=INK)   # 밝은 공간은 먹색, 나머지는 아이보리
FADE=10
HOOK={p:v[0][1] for p,v in COPY.items()}   # 훅 컷이 끝나는 프레임
RAQM=pf.check('raqm') and not os.environ.get('NORAQM')   # Windows 에는 일본어 글자 간격(palt) 기능이 없어 미리 그려 둔 자막 그림을 쓴다
def mask_file(items): return pathlib.Path(__file__).parent/'capmask'/(hashlib.md5(repr(items).encode()).hexdigest()+'.png')
def draw(items,size=(1920,1080)):
    if not RAQM: return Image.open(mask_file(items)).convert('L')
    im=Image.new('L',size,0); d=ImageDraw.Draw(im); boxes=[]
    for t,k,s,x,y,al,tr in items:
        f=font(k,s); feat=['palt'] if k=='serif' and t!='LUSHAURA' else None
        if al=='c': x-=(sum(f.getlength(c)+tr for c in t)-tr)/2
        if tr:
            X=x
            for ch in t: d.text((X,y),ch,font=f,fill=255,anchor='ls'); X+=f.getlength(ch)+tr
        else: 
            try: d.text((x,y),t,font=f,fill=255,anchor='ls',features=feat)
            except Exception: d.text((x,y),t,font=f,fill=255,anchor='ls')
    return im
def overlay(rgb,product,frame,hook='A'):
    """rgb: 0..1 float HxWx3"""
    col=COL.get(product,IVORY)
    h,w=rgb.shape[:2]
    for a,b,hk,items in COPY[product]:
        if not a<=frame<b or (hk and hk!=hook): continue
        t=min((frame-a)/FADE,1); t=t*t*(3-2*t); 
        if b<360: o=min((b-1-frame)/6,1); t=min(t,max(o,0))
        rise=6*(1-min((frame-a)/FADE,1))**2
        m=np.asarray(draw(items),np.float32)/255; m=cv2.warpAffine(m,np.float32([[1,0,0],[0,1,rise]]),(1920,1080))
        if (w,h)!=(1920,1080): m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
        m=(m*t)[...,None]; rgb=rgb*(1-m)+np.array(col,np.float32)/255*m
    return rgb
if __name__=='__main__':
    import sys
    if sys.argv[1]=='masks':
        mask_file([]).parent.mkdir(exist_ok=True)
        for v in COPY.values():
            for *_,it in v: draw(it).save(mask_file(it))
        sys.exit()
    prod,hook,src,dst,fr=sys.argv[1:6]
    im=cv2.imread(src,-1)[:,:,::-1].astype(np.float32); im/=65535 if im.max()>255 else 255
    out=overlay(im,prod,int(fr),hook); cv2.imwrite(dst,(np.clip(out,0,1)[:,:,::-1]*255+.5).astype(np.uint8))
