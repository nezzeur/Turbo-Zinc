import re,math,random,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from scipy import ndimage as nd
W,H=480,270
src=open('old.py').read();ns={};exec(src[src.index('HERO=['):src.index('COINS=')],ns)
HERO,FOE,MIS,RUN=ns['HERO'],ns['FOE'],ns['MIS'],ns['RUN']
i=src.index('import re\ndef poly_');exec(src[i:src.index('def spr(',i)])
hx=lambda s:np.array([int(s[k:k+2],16) for k in(1,3,5)],float)
def ramp(c,n=6,warm=(1.0,.93,.78),cool=(.5,.42,.62)):
    c=hx(c) if isinstance(c,str) else np.array(c,float);o=[]
    for k in range(n):
        t=k/(n-1)
        o.append(c*(np.array(cool)*(1-t/.55)+t/.55) if t<.55 else c+(255*np.array(warm)-c)*((t-.55)/.45)*.5)
    return np.clip(np.array(o),0,255)
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
class Cv:
    def __init__(s,w,h):s.w,s.h=w,h;s.c=np.zeros((h,w,3));s.a=np.zeros((h,w),bool)
    def mask(s,polys,width=0):
        q=4;m=Image.new('L',(s.w*q,s.h*q),0);D=ImageDraw.Draw(m)
        for p in polys:
            p=[(x*q,y*q) for x,y in p]
            if width:D.line(p,fill=255,width=int(width*q),joint='curve')
            else:D.polygon(p,fill=255)
        return np.array(m.resize((s.w,s.h),Image.BOX))>127
    def vol(s,m,col,r=6,L=(-.35,-.8,.5),dith=.5,edge=True,amb=-.06):
        if not m.any():return
        R=ramp(col) if not isinstance(col,np.ndarray) else col
        d=nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]
        t=np.clip(d/r,0,1);h=np.sqrt(1-(1-t)**2)*r;h=nd.gaussian_filter(h,.8)
        gy,gx=np.gradient(h);n=np.sqrt(gx**2+gy**2+1);l=(-gx*L[0]*-1*-1-gy*L[1]+L[2])/n
        l=(np.clip(l/1.0,-.3,1)+.3)/1.3+amb
        ys,xs=np.indices(m.shape);k=np.clip(np.round(l*(len(R)-1)+BAY[ys%4,xs%4]*dith),0,len(R)-1).astype(int)
        if edge:
            prev=nd.binary_dilation(m)&~m&s.a;s.c[prev]*=.45
        s.c[m]=R[k][m];s.a|=m
    def flat(s,m,c):s.c[m]=hx(c);s.a|=m
    def outline(s,c='#1a1220'):
        o=nd.binary_dilation(s.a)&~s.a;s.c[o]=hx(c);s.a|=o
def poly(d,cx,cy,k,rot=0,flip=False):
    c,n=math.cos(rot),math.sin(rot);f=-1 if flip else 1
    return[[(cx+f*(a*c-b*n)*k,cy+(a*n+b*c)*k) for a,b in p] for p in poly_(d)]
HC=dict(tail='#d8322a',nozzle='#59616e',engine='#7f8995',body='#8a5230',leg='#3d5f8f',boot='#50352a',gun='#6b7480',barrel='#8b949e',muzzle='#59616e',arm='#a8683c',glove='#d8322a',collar='#f2b81f',scarf='#f2b81f',head='#ffc596',nose='#ff9f78',grin='#ffffff',pom='#f1ead8',hat='#1f9683',cuff='#f1ead8',goggle='#3b2a26',lens='#58c8ee',deck='#b8733a',wing='#d8322a',
 ftail='#5b3a70',fbody='#7d5596',fcock='#9fd25a',teeth='#ffffff',eye='#ffe04a',pupil='#1a1220',fwing='#e07a26',mfin='#a82420',mbody='#d9dee2',mnose='#d8322a')
RAD=dict(head=6,body=5,wing=3,deck=3,hat=5,engine=4,scarf=2.5,arm=3,leg=3,fbody=8,fwing=3,fcock=4,mbody=4)
def sprite(parts,k,w,h,cx,cy,rot=0,runner=False,skip=(),colors={},flip=False):
    s=Cv(w,h);C={**HC,**colors}
    if runner:
        for p in poly(RUN,cx,cy,k,rot,flip):s.vol(s.mask([p],max(1.7,8*k)),'#b8c4cf',2)
    for n,d,_ in parts:
        if n in skip or 'flame' in n:continue
        m=s.mask(poly(d,cx,cy,k,rot,flip))
        if n in('grin','pupil','teeth','eye'):s.flat(m,C[n])
        else:s.vol(m,C[n],RAD.get(n,3))
        if n=='lens':
            ys,xs=np.where(m)
            if len(xs):s.c[ys.min()+1,xs.min()+1:xs.min()+4]=255
        if n=='deck': # veines du bois
            ys,xs=np.where(m)
            for y,x in zip(ys,xs):
                if (y*5+x//7)%9==0:s.c[y,x]*=.8
    s.outline();return s
class Scene:
    def __init__(s):s.c=np.zeros((H,W,3));s.light=np.ones((H,W,3));s.add=np.zeros((H,W,3));s.over=[]
    def put(s,sp,x,y,lit=1):
        x,y=int(x-sp.w/2),int(y-sp.h/2);x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+sp.w),min(H,y+sp.h)
        if x1<=x0 or y1<=y0:return
        a=sp.a[y0-y:y1-y,x0-x:x1-x];s.c[y0:y1,x0:x1][a]=sp.c[y0-y:y1-y,x0-x:x1-x][a]
    def dim(s,amb):s.c*=np.array(amb)
    def rect(s,x,y,w,h,c):s.c[max(0,int(y)):max(0,int(y+h)),max(0,int(x)):max(0,int(x+w))]=hx(c) if isinstance(c,str) else c
    def glow(s,x,y,r,c,k=1,ry=None):
        ys,xs=np.indices((H,W));d=np.sqrt(((xs-x)/r)**2+((ys-y)/(ry or r))**2);s.add+=(np.clip(1-d,0,1)**2)[...,None]*hx(c)*k
    def cone(s,x,y,h,w0,w1,c,k):
        ys,xs=np.indices((H,W));t=(ys-y)/h;w=w0+(w1-w0)*t;e=np.clip((1-np.abs(xs-x)/np.maximum(w,1))*3,0,1)
        s.add+=(e*np.clip(1-t,0,1)*(t>=0))[...,None]*hx(c)*k
    def poly(s,p,c):
        m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon(p,fill=255);s.c[np.array(m)>0]=hx(c)
def noise(seed,w,h,sc):
    r=np.random.default_rng(seed);return nd.gaussian_filter(r.random((h,w)),sc,mode='wrap')
def flame(S,x,y,l,w,seed=1):
    r=random.Random(seed)
    for c,L,Wd in(('#ff5a1a',1,1),('#ffa126',.74,.72),('#fff3a6',.46,.42)):
        for i in range(int(l*L)):
            hw=w*Wd*(1-(i/(l*L))**1.6)*.5+r.uniform(-.6,.6)
            for j in range(int(-hw),int(hw)+1):
                X,Y=int(x-i),int(y+j)
                if 0<=X<W and 0<=Y<H:S.c[Y,X]=hx(c)
    S.glow(x-l*.3,y,l*1.6,'#ff8a2a',.55)
def coin(S,x,y,ph):
    s=Cv(16,16);w=[5.2,4,1.6,4][ph%4];ys,xs=np.indices((16,16));m=((xs-7.5)/w)**2+((ys-7.5)/5.2)**2<=1
    s.vol(m,'#eaa51c',3,dith=0)
    if w>3:
        i=((xs-7.5)/(w-2))**2+((ys-7.5)/3.2)**2<=1;s.c[i]=hx('#ffd84a');s.c[5:10,7]=hx('#c97f10');s.c[4:6,5]=hx('#fffbd0')
    s.outline('#6b3a08');S.put(s,x,y);S.glow(x,y,11,'#ffc637',.16)
def zapper(S,x1,y1,x2,y2,seed=3):
    r=random.Random(seed);n=int(math.hypot(x2-x1,y2-y1)/5);im=Image.new('RGB',(W,H));masks=[]
    for c,wd,am in(('#ff7a1a',4,3.2),('#ffd23a',2,4),('#ffffff',1,2.4)):
        p=[]
        for i in range(n+1):
            t=i/n;o=r.uniform(-am,am)*(0<i<n);a=math.atan2(y2-y1,x2-x1);p.append((x1+(x2-x1)*t-math.sin(a)*o,y1+(y2-y1)*t+math.cos(a)*o))
        m=Image.new('L',(W,H));ImageDraw.Draw(m).line(p,fill=255,width=wd);S.c[np.array(m)>0]=hx(c)
    for t in(.1,.5,.9):S.glow(x1+(x2-x1)*t,y1+(y2-y1)*t,34,'#ffae2a',.42)
    a=math.atan2(y2-y1,x2-x1)
    for x,y,f in((x1,y1,1),(x2,y2,-1)):
        s=Cv(30,30);ys,xs=np.indices((30,30));u=(xs-14.5)*math.cos(a)+(ys-14.5)*math.sin(a);v=-(xs-14.5)*math.sin(a)+(ys-14.5)*math.cos(a)
        s.vol((u*f>-9)&(u*f<0)&(abs(v)<5),'#6f7884',3);s.vol((u*f>=-1)&(u*f<3)&(abs(v)<7),'#454c58',2);s.vol((u*u+v*v<14),'#ffcf3a',3);s.outline();S.put(s,x,y)
def missile(S,x,y):
    flame(S,x+12,y,1,1);r=random.Random(4)
    for c,L,Wd in(('#ff5a1a',20,8),('#ffd23a',13,5),('#ffffff',7,3)):
        for i in range(L):
            hw=Wd*(1-i/L)*.5
            for j in range(int(-hw),int(hw)+1):
                if x+12+i<W:S.c[int(y+j),int(x+12+i)]=hx(c)
    S.glow(x+20,y,30,'#ff8a2a',.6);S.put(sprite(MIS,.36,50,30,24,14),x,y)
def bullet(S,x,y,a=0):
    for i in range(11):
        X,Y=int(x+i),int(y+a*i);S.c[Y-1:Y+2,X]=hx('#ff8a1e');S.c[Y,X]=hx('#fff7c2')
    S.glow(x+6,y,13,'#ffb52e',.4)
def boomfx(S,x,y,r,seed=1):
    q=random.Random(seed)
    for c,k,n in(('#4a3a40',1.15,10),('#d8401a',1,11),('#ff8f1f',.76,9),('#ffd84a',.5,7),('#fffbe0',.26,4)):
        for _ in range(n):
            a=q.uniform(0,6.28);d=q.uniform(.2,.75)*r*k;R=r*k*q.uniform(.28,.5);X,Y=x+math.cos(a)*d,y+math.sin(a)*d
            ys,xs=np.indices((H,W));S.c[(xs-X)**2+(ys-Y)**2<R*R]=hx(c)
    for _ in range(16):
        a=q.uniform(0,6.28);d=q.uniform(1,1.9)*r;X,Y=int(x+math.cos(a)*d),int(y+math.sin(a)*d);S.c[Y:Y+2,X:X+2]=hx(q.choice(['#ffd84a','#ff8f1f','#4a3a40']))
    S.glow(x,y,r*2.8,'#ff9a2e',.55)
def smoke(S,x,y,n,seed=2,c=('#8d8894','#a9a5ae','#c7c4ca')):
    q=random.Random(seed);ys,xs=np.indices((H,W))
    for i in range(n):
        X=x-i*7-q.uniform(0,3);Y=y+q.uniform(-2,2)-i*.4;R=2.2+i*.42
        for k,cc in enumerate(c):
            m=(xs-X+k*.6)**2+(ys-Y+k*.9)**2<(R-k*1.1)**2
            S.c[m]=S.c[m]*(.25+i*.05)+hx(cc)*(.75-i*.05)
def man(x,y,S,ph=0,coat='#e8edf0',hair='#5a3a22',scale=.5):
    s=Cv(34,40);k=scale;P=lambda pts:s.mask([[(17+a*k,38+b*k) for a,b in pts]])
    l=[(-12,-2),(10,-6)] if ph%2==0 else [(4,0),(-8,-8)]
    for i,(lx,ly) in enumerate(l):s.vol(P([(-5+i*4,-28),(4+i*4,-28),(lx+5,ly-2),(lx+9,ly+2),(lx-3,ly+2),(lx-3,ly-6)]),'#3f4a63',2)
    s.vol(P([(-9,-50),(8,-50),(12,-18),(4,-14),(-6,-15),(-15,-20)]),coat,4)
    s.vol(P([(4,-49),(22,-60),(26,-56),(8,-40)]),coat,2);s.vol(P([(-7,-49),(-22,-62),(-26,-58),(-9,-40)]),coat,2)
    s.vol(P([(-8,-70),(-4,-75),(6,-75),(10,-68),(9,-54),(2,-50),(-7,-54)]),'#f0b98a',4);s.vol(P([(-11,-66),(-8,-78),(6,-79),(11,-70),(2,-71),(-6,-64)]),hair,2)
    s.outline();s.c[38+int(-62*k),17+int(6*k)]=0;S.put(s,x,y-19)
def finish(S,name,amb,grade=(1,1,1),refl=None):
    c=S.c*np.array(amb)*S.light+S.add*(.35+S.c/255*.9)
    ys,xs=np.indices((H,W));v=1-.32*(((xs-W/2)/(W/2))**2*.6+((ys-H/2)/(H/2))**2*.5)
    c=np.clip(c*v[...,None]*np.array(grade),0,255)
    return c
def hud(c,dist='1240',coins='86',best='RECORD 3310 M'):
    im=Image.fromarray(c.astype('uint8'));d=ImageDraw.Draw(im)
    F={ # police bitmap 5x7
    '0':'01110100011001110101110011000101110','1':'00100011000010000100001000010001110','2':'01110100010000100010001000100011111','3':'11110000010000101110000010000111110','4':'00010001100101010010111110001000010','5':'11111100001111000001000011000101110','6':'01110100001000011110100011000101110','7':'11111000010001000100010000100001000','8':'01110100011000101110100011000101110','9':'01110100011000101111000010000101110','M':'10001110111010110101100011000110001','R':'11110100011000111110101001001010001','E':'11111100001000011110100001000011111','C':'01110100011000010000100001000101110','O':'01110100011000110001100011000101110','D':'11110100011000110001100011000111110'}
    def t(s,x,y,k,col):
        for ch in s:
            if ch!=' ':
                b=[(i%5,i//5) for i,v in enumerate(F[ch]) if v=='1']
                for ox,oy,cc in[(a,b_,'#1a1220') for a in(-1,0,1) for b_ in(-1,0,1,2)]+[(0,0,col)]:
                    for a,r in b:d.rectangle((x+a*k+ox,y+r*k+oy,x+a*k+k-1+ox,y+r*k+k-1+oy),fill=cc)
            x+=6*k
        return x
    x=t(dist,10,9,3,'#ffffff');t('M',x,16,2,'#c9d3da');t(best,11,35,1,'#c9d3da');x=t(coins,24,47,2,'#ffd84a')
    a=np.array(im).astype(float);S=Scene();S.c=a;S.glow=lambda *k,**q:None;coin(S,15,54,0)
    # bouton pause
    im=Image.fromarray(a.astype('uint8'));d=ImageDraw.Draw(im);d.rectangle((452,9,470,27),fill='#1a1220');d.rectangle((453,10,469,25),fill='#e9edf0');d.rectangle((453,23,469,25),fill='#aab4bc');d.rectangle((457,13,459,20),fill='#1a1220');d.rectangle((463,13,465,20),fill='#1a1220')
    return im
def action(S,hy=112,zap=(292,150,292,216),foe=(410,92),cols={}):
    hx_,k=112,.3
    smoke(S,hx_-62,hy+6,8);flame(S,hx_-33,hy+4,24,9)
    S.put(sprite(HERO,k,130,90,64,48,-.09,True),hx_,hy)
    S.glow(hx_+45,hy-5,20,'#ffd23a',.8)
    q=Cv(18,18);ys,xs=np.indices((18,18));
    for i,(c,r) in enumerate((('#ff8a1e',7),('#ffd84a',5),('#fffbe0',2.6))):
        a=np.arctan2(ys-9,xs-9);R=np.hypot(xs-9,ys-9);q.flat(R<r*(.62+.38*np.cos(a*5)),c)
    S.put(q,hx_+45,hy-5)
    for i in range(4):bullet(S,hx_+66+i*38,hy-8-i*3,-.08)
    if zap:zapper(S,*zap)
    f=sprite(FOE,.36,76,56,37,31,.05,colors=cols);S.put(f,*foe);S.c[foe[1]-13:foe[1]+14,foe[0]-26]=hx('#1a1220');S.c[foe[1]-13:foe[1]+14,foe[0]-27]=hx('#e6ecf0')
    boomfx(S,foe[0]-78,foe[1]+42,13,5) if foe[0]>390 else 0
    missile(S,436,176)
