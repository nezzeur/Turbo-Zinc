from art import *
def snowmount(S,x0,y0,w,h,sky=('#f29a5a','#ffd6a0'),seed=1):
    a,b=hx(sky[0]),hx(sky[1])
    for y in range(h):S.c[y0+y,x0:x0+w]=a+(b-a)*y/h
    r=random.Random(seed)
    for c1,c2,hh in(('#c78f8e','#f7dcc8',.72),('#7e6b8e','#e6d3dc',.5)):
        t=r.uniform(0,9)
        for x in range(w):
            q=abs(((x+t*13)/34)%2-1);top=int(h*(1-hh*(q*.8+.2))+2*math.sin(x*1.3));top=max(0,min(h,top));cap=int((h-top)*.32+2*math.sin(x*.9))
            S.c[y0+top:y0+h,x0+x]=hx(c1);S.c[y0+top:min(y0+h,y0+top+cap),x0+x]=hx(c2)
            if ((x+t*13)/34)%2>1:S.c[y0+top:y0+h,x0+x]*=.86
def hangar():
    S=Scene();FL,CE=224,30
    wall=ramp('#5f7f88');n=noise(1,W,H,(1,9));n=(n-n.mean())/n.std()
    ys,xs=np.indices((H,W));S.c[:]=hx('#5f7f88');S.c*=(1+n[...,None]*.035)
    for x in range(-20,W,40): # panneaux
        for y,h in((CE,62),(CE+62,72),(CE+134,60)):
            S.rect(x,y,1,h,'#33474f');S.rect(x+1,y,1,h,'#86a5ab');S.rect(x,y,40,1,'#33474f');S.rect(x+1,y+1,39,1,'#86a5ab')
            for a in(4,35):
                for b in(4,h-5):S.rect(x+a,y+b,2,2,'#33474f');S.rect(x+a,y+b,1,1,'#a9c4c8')
    r=random.Random(6)
    for i in range(26): # coulures de rouille
        x=r.randrange(W);y=r.choice([CE+62,CE+134]);l=r.randrange(6,24)
        for j in range(l):S.c[y+j,x]=S.c[y+j,x]*(.55+.45*j/l)+hx('#8a4f2c')*(.45*(1-j/l))
    for wx in(26,196,366): # baies vitrées
        S.rect(wx-5,56,108,92,'#2a3a42');S.rect(wx-4,57,106,2,'#9ab5ba');S.rect(wx-4,57,2,90,'#7f9ca3');S.rect(wx-1,61,100,83,'#17212a')
        snowmount(S,wx,62,98,81,seed=wx)
        for a in(32,65):S.rect(wx+a,62,3,81,'#33474f');S.rect(wx+a,62,1,81,'#86a5ab')
        S.rect(wx,101,98,3,'#33474f');S.rect(wx,101,98,1,'#86a5ab')
        for k in range(26):S.c[62+k*2:62+k*2+2,wx+20+k-26 if wx+20+k-26>wx else wx:wx+30+k-20]=np.clip(S.c[62+k*2:62+k*2+2,wx+20+k-26 if wx+20+k-26>wx else wx:wx+30+k-20]*1.16+8,0,255)
        S.rect(wx-7,146,112,5,'#40555d');S.rect(wx-7,146,112,1,'#a9c4c8')
        S.glow(wx+49,102,95,'#ffb070',.2)
    for cx in(156,326): # piliers
        g=np.array([.5,.75,1.05,1.25,1.15,1,.9,.8,.7,.6,.5,.42])
        for i in range(24):S.c[CE:FL,cx+i]=hx('#8b7a63')*g[i//2]
        for y in range(CE+8,FL,28):S.rect(cx-2,y,28,5,'#54483a');S.rect(cx-2,y,28,1,'#c7b290');[S.rect(cx+2+k*8,y+2,2,2,'#2f271f') for k in range(3)]
        for k in range(24):
            for y in range(170,186):S.c[y,cx+k]=hx('#f0b429' if (k+y)//6%2 else '#2a2420')*g[k//2]*.95
    # plinthe et bande de sécurité
    S.rect(0,204,W,20,'#3b4d55');S.rect(0,204,W,1,'#9ab5ba')
    for x in range(W):
        for y in range(207,213):S.c[y,x]=hx('#f0b429' if (x+y)//8%2 else '#2a2420')*(.95-(y-207)*.05)
    # plafond, tuyaux, câbles
    S.rect(0,0,W,CE,'#26333a')
    for y,hh,c in((4,9,'#9a4f34'),(17,7,'#5b8a72'),(26,4,'#7d858c')):
        R=ramp(c)
        for j in range(hh):S.rect(0,y+j,W,1,R[[3,5,4,3,2,2,1,1,0][min(8,int(j*9/hh))]])
        for x in range(30+y*3,W,96):
            for j in range(hh+2):S.rect(x,y-1+j,6,1,R[[3,5,5,4,3,2,2,1,1,0,0][min(10,j)]]*.85)
    for x0,x1,s in((40,150,16),(200,300,22),(340,470,14)):
        for x in range(x0,x1):t=(x-x0)/(x1-x0);y=int(30+s*4*t*(1-t));S.c[y:y+2,x]=hx('#1b2328')
    # sol poli avec reflet
    fl=S.c[FL-46:FL][::-1].copy();fl=nd.gaussian_filter(fl,(1.2,1.6,0));fade=np.linspace(.42,.08,46)[:,None,None]
    base=np.linspace(1,.55,46)[:,None,None]*hx('#58504c');S.c[FL:H]=base+fl*fade
    S.rect(0,FL,W,1,'#b9aa98');S.rect(0,FL+1,W,2,'#7c6f66')
    for x in range(-60,W+60,60):
        for y in range(FL+3,H):S.c[y,min(W-1,max(0,int(x+(x-W/2)*(y-FL)*.011)))]*=.72
    for y in(FL+14,FL+30):S.c[y]*=.8;S.c[y+1]*=1.12
    # caisses, fûts, console
    def crate(x,y,s,c='#a8743f'):
        R=ramp(c);S.rect(x,y,s,s,R[2]);S.rect(x,y,s,3,R[4]);S.rect(x,y+s-3,s,3,R[1]);S.rect(x,y,3,s,R[4]);S.rect(x+s-3,y,3,s,R[1])
        for i in range(3,s-3):S.c[y+i,x+i]=R[4];S.c[y+i,x+i-1 if i>3 else x+i]=R[0];S.c[y+i,min(x+s-4,x+i+1)]=R[3]
        S.rect(x-1,y-1,s+2,1,'#1a1220');S.rect(x-1,y,1,s,'#1a1220');S.rect(x+s,y,1,s,'#1a1220')
    crate(8,196,28);crate(38,200,24,'#8d6a48');crate(16,172,24,'#b98549');crate(346,198,26,'#8d6a48')
    def drum(x,y,c):
        s=Cv(26,36);m=s.mask([[(4,3),(22,3),(22,34),(4,34)]]);R=ramp(c)
        for i in range(4,22):s.c[3:34,i]=R[[1,3,4,5,4,4,3,3,3,2,2,2,2,1,1,1,0,0][i-4]]
        s.a|=m
        for yy in(3,12,23,32):s.c[yy,4:22]*=1.25;s.c[yy+1,4:22]*=.6
        s.c=np.clip(s.c,0,255);s.outline();S.put(s,x,y)
    drum(388,207,'#c23b2c');drum(408,208,'#3a76a8');drum(180+8,207,'#c23b2c')
    # avion garé en construction
    S.put(sprite([p for p in FOE],.42,90,60,44,34,0,colors=dict(fbody='#8a8f96',ftail='#6c7178',fwing='#6c7178',fcock='#59616e',eye='#8a8f96',pupil='#6c7178',teeth='#8a8f96')),244,206)
    for x in(70,240,410):
        S.rect(x-15,CE,30,5,'#2a2420');S.rect(x-13,CE+5,26,3,'#fff6d0');S.cone(x,CE+6,205,14,52,'#ffdf9a',.34);S.glow(x,CE+7,40,'#ffe9b0',.6);S.glow(x,FL+10,58,'#ffdf9a',.3,12)
    S.dim((.74,.72,.84))
    man(206,228,S,0);man(330,230,S,1,hair='#c9c4bb');man(290,227,S,0,coat='#d98a2e',hair='#2c2420')
    for i in range(5):coin(S,196+i*15,int(172-12*math.sin(i/4*math.pi)),i)
    for i in range(5):coin(S,196+i*15,int(186-12*math.sin(i/4*math.pi)),i+1)
    action(S,112,(312,128,312,190),(420,84))
    return hud(finish(S,'h',(1,1,1)))
if __name__=='__main__':
    hangar().resize((1920,1080),Image.NEAREST).save('hangar.png')
