"""명함 움직임이 앞판, 경첩 원통, 뚜껑을 뚫지 않는지 프레임마다 확인"""
from meishi import *
prev=None; worst=dict(앞판=9,경첩=9,뚜껑=9,속도=0)
for f in range(132,228):
    u=(f-132)/95; e=min(max((u-.58)/.32,0),1); d=lid_c(u); P=profile(*card_state(e,d)) if e>0 else profile(CY0,0)
    up=[(y-CT*math.sin(a),z+CT*math.cos(a)) for y,z,a in P]
    worst['앞판']=min([worst['앞판']]+[3.40-z for y,z in up if y<-14.3]); lo=[(y,z) for y,z,_ in P]
    worst['경첩']=min([worst['경첩']]+[math.hypot(y-AX[0],z-AX[1])-1.5 for y,z in lo+up])
    if u>.55: worst['뚜껑']=min([worst['뚜껑']]+[lid_gap(y,z,d) for y,z in lo+up])
    if prev: worst['속도']=max(worst['속도'],math.dist(prev,lo[-1]))
    prev=lo[-1]
    if f%6==0 and e>0: print(f,'e',round(e,2),'앞끝',round(lo[0][0],1),'뒤끝',[round(v,1) for v in lo[-1]],'각',round(math.degrees(P[-1][2]),1))
print({k:round(v,2) for k,v in worst.items()},'(mm, 속도는 프레임당)'); sys.exit(min(worst['앞판'],worst['경첩'],worst['뚜껑'])<0)
