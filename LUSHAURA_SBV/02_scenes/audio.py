"""소리를 코드로 합성한다 (외부 음원 없음). python3 audio.py 제품 훅 out.wav"""
import numpy as np, sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR,DUR=48000,15.0; n=int(SR*DUR); t=np.arange(n)/SR; fr=lambda f:f/24
# (종류, 시작초, 길이초, 세기)
EV=dict(meishi=dict(common=[('glass',fr(66),2.4,.5),('open',fr(134),2.0,1),('slide',fr(188),1.1,1),('glass',fr(232),2.2,.8),('glass',fr(296),2.2,.5)],
        A=[('glass',.10,2.1,1.)],B=[('open',.05,.95,1.),('glass',.9,1.6,.9)]),
 mirror=dict(common=[('glass',fr(70),2.4,.6),('open',fr(140),1.8,1),('glass',fr(220),2.0,.5),('glass',fr(290),2.4,.6)],
        A=[('glass',.10,2.1,1.)],B=[('glass',.15,2.0,1.)]),
 card=dict(common=[('glass',fr(64),3.0,.9),('slide',fr(158),1.0,.9),('open',fr(179),.6,.7),('glass',fr(232),2.0,.5),('glass',fr(292),2.2,.6)],
        A=[('open',fr(8),.6,1.),('slide',fr(9),.55,1.2)],B=[('glass',.05,1.8,1.),('open',fr(34),.5,.9),('slide',fr(35),.55,1.1)]),
 jbox=dict(common=[('glass',fr(104),2.2,.8),('slide',fr(162),1.4,.9),('slide',fr(184),1.4,.8),('slide',fr(229),.9,.5),('open',fr(273),.6,.9),('glass',fr(292),2.2,.7)],
        A=[('glass',.05,1.8,.9),('open',fr(18),1.2,.9)],B=[('glass',.05,1.4,.9),('slide',fr(25),1.0,.9)]),
 pen=dict(common=[('glass',fr(64),2.8,.8),('glass',fr(148),2.4,.7),('open',fr(218),1.8,.8),('glass',fr(294),2.2,.6)],
        A=[('glass',.08,2.1,1.)],B=[('glass',.3,1.9,1.)]))
rng=np.random.default_rng(7)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def env(x,a,r): e=np.ones(n); k=int(a*SR); e[:k]=.5-.5*np.cos(np.pi*np.arange(k)/k); k=int(r*SR); e[-k:]*=.5+.5*np.cos(np.pi*np.arange(k)/k); return x*e
def add(o,x,s,pan=0.):
    i=int(s*SR); x=x[:max(0,n-i)]; o[i:i+len(x),0]+=x*np.sqrt(.5*(1-pan)); o[i:i+len(x),1]+=x*np.sqrt(.5*(1+pan))
def main(prod,hook,out):
    o=np.zeros((n,2))
    for c in (0,1):   # 낮은 공기감 + 패드 (D-A-E-A)
        air=bp(rng.normal(size=n),70,420)*.05
        pad=sum(a*np.sin(2*np.pi*f*(1+(c-.5)*.0016)*t+p)*(1+.25*np.sin(2*np.pi*r*t+p+c)) for f,a,p,r in ((73.42,.30,0,.07),(110,.26,1,.09),(146.83,.20,2,.06),(220,.11,.5,.11),(329.63,.055,1.7,.08),(440,.022,3,.13)))
        o[:,c]+=air+pad*.32
    for k,s,d,g in EV[prod]['common']+EV[prod][hook]:
        m=int(d*SR); u=np.arange(m)/SR; w=np.sin(np.pi*np.minimum(u/d,1))**2
        if k=='glass':      # 빛이 지나갈 때의 아주 작은 유리질 울림
            for j,f in enumerate((1174.7,1318.5,1760,1174.7*1.5,2349.3)):
                a0=j*d*.15; q=np.maximum(u-a0,0); x=np.sin(2*np.pi*f*q)*np.exp(-q*3.2)*(1-np.exp(-q*60))*(u>=a0); add(o,x*g*.016/(1+j*.35),s,(j-2)*.3)
        elif k=='open':     # 뚜껑: 짧은 금속음 + 바람
            q=u; x=sum(a*np.sin(2*np.pi*f*q)*np.exp(-q*dd) for f,a,dd in ((1930,.5,55),(2870,.3,75),(960,.5,45)))*(1-np.exp(-q*1500)); add(o,x*g*.045,s,-.1)
            add(o,bp(rng.normal(size=m),250,1100)*w*g*.03,s); add(o,x*g*.02,s+d*.9,.1)
        elif k=='slide': add(o,bp(rng.normal(size=m),900,3200)*w*g*.022,s,.2)
    o[:,0]=env(o[:,0],.25,.35); o[:,1]=env(o[:,1],.25,.35)
    o*=.5/np.abs(o).max(); wavfile.write(out,SR,(o*32767).astype(np.int16))
if __name__=='__main__': main(*sys.argv[1:4])
