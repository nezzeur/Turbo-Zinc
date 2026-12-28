from art import *
ys,xs=np.indices((H,W))
def sky(S,cols,h=H):
    c=[hx(q) for q in cols];n=len(c)-1
    for y in range(h):
        t=min(y/h*n,n-1e-6);i=int(t);f=t-i
        for k in range(4):S.c[y,k::4]=c[i]+(c[i+1]-c[i])*np.clip(round((f+BAY[y%4,k]*.16)*7)/7,0,1)
def blob(S,x,y,parts,col,r=9,out=False,lim=None,L=(-.35,-.8,.5)):
    s=Cv(W,H);m=np.zeros((H,W),bool)
    for a,b,q in parts:m|=(xs-x-a)**2+(ys-y-b)**2<q*q
    if lim is not None:m&=ys<lim
    s.vol(m,col,r,L,edge=False);S.c[m]=s.c[m]
def cloud(S,x,y,k,col,seed):
    q=random.Random(seed);n=int(5+4*k);p=[]
    for i in range(n):
        t=i/(n-1)*2-1;p.append((t*42*k,-q.uniform(0,16*k)*(1-t*t),(7+12*(1-t*t)*q.uniform(.75,1.2))*k))
    blob(S,x,y,p,col,8*k,lim=y+5*k)
def ridge(S,base,amp,sc,seed,col,rough=1.5,shade=.8):
    r=np.random.default_rng(seed);t=nd.gaussian_filter1d(r.random(W+40),sc)[20:-20];t=(t-t.min())/(np.ptp(t)+1e-9)
    t2=nd.gaussian_filter1d(r.random(W),1.2)-.5;top=(base-amp*t+t2*rough*4).astype(int);g=np.gradient(nd.gaussian_filter1d(top.astype(float),2))
    for x in range(W):
        S.c[max(0,top[x]):,x]=hx(col)*(1.12 if g[x]<-.1 else shade if g[x]>.1 else 1)
    return top
def ocean():
    S=Scene();sky(S,['#1c6fc4','#3fa0e0','#8fd4ee','#fbe8b8'],196)
    S.glow(330,150,130,'#ffd890',.22)
    for a in((70,96,1.7,1),(210,70,1.2,2),(360,104,2,3),(455,60,1.1,4),(150,150,1,5),(270,156,.8,6)):cloud(S,*a[:3],'#dfeef6',a[3])
    for cx,w,h,c in((60,130,62,'#5f9fb8'),(420,150,80,'#4f8fa8')): # volcans
        for x in range(max(0,cx-w),min(W,cx+w)):
            d=abs(x-cx)/w;hh=int(h*max(0,(1-d)**1.7)+1.5*math.sin(x*.8)+1);hh=min(hh,int(h*.82)) if d<.1 else hh
            S.c[196-max(0,hh):196,x]=hx(c)*(1.13 if x<cx else .84)
            for y in range(max(0,196-hh),196):
                if (x*3+y*2+int(4*math.sin(x*.4)))%17<2:S.c[y,x]*=.88
    # mer
    for y in range(196,H):
        t=(y-196)/(H-196);S.c[y]=hx('#2e9fc0')*(1-t)+hx('#0d4a7a')*t
        for x in range(W):
            v=math.sin(x*.5/(.25+t*1.6)+y*2.1)+math.sin(x*.21/(.25+t*1.4)-y*1.3)
            if v>1.45:S.c[y,x]=S.c[y,x]*.45+hx('#bff2f2')*.55
            elif v<-1.4:S.c[y,x]*=.82
        w=60+t*60;m=np.abs(xs[y]-330)<w*np.random.default_rng(y).random(W);S.c[y][m]=S.c[y][m]*.6+hx('#ffe9b0')*.4
    # cuirassé
    s=Cv(230,90);P=lambda *p:s.mask([list(p)])
    for q,c,r in([(P((60,58),(60,36),(74,36),(74,26),(98,26),(98,36),(122,36),(122,58)),'#8b98a5',4),(P((78,26),(78,10),(94,10),(94,26)),'#98a5b2',3),(P((104,36),(106,16),(118,16),(118,36)),'#6f7c89',4),(P((126,58),(126,42),(150,42),(150,58)),'#8b98a5',4),(P((4,52),(226,50),(212,82),(22,82)),'#74828f',9)]):s.vol(q,c,r)
    for x in(40,52,166,178):s.vol(P((x-9,54),(x-7,44),(x+7,44),(x+9,54)),'#8b98a5',4);d=-1 if x<100 else 1;s.vol(P((x,46),(x+d*22,40),(x+d*22,43),(x,50)),'#59656f',1)
    s.rectm=None;s.c[74:82][s.a[74:82]]=hx('#a03a30');
    for x in range(30,205,9):
        if s.a[61,x]:s.c[61:63,x:x+2]=hx('#ffe79a')
    s.c[8:22,86]=hx('#4a545e');s.a[2:10,86]=True;s.c[2:10,86]=hx('#4a545e');s.outline('#22303c');S.put(s,228,168)
    smoke(S,234,140,12,7,('#5c5a66','#75737e','#8f8d97'))
    for x in range(118,342):
        for y in range(204,209):
            if math.sin(x*.7+y*2)>.1:S.c[y,x]=hx('#e8fbfa')
    # palmiers au premier plan
    for bx,by,k in((22,272,1.0),(462,276,.9)):
        s=Cv(W,H)
        for i in range(70):
            t=i/70;x=bx+18*t*t*k*(1 if bx<100 else -1);y=by-92*t*k;m=(np.abs(xs-x)<3.4-1.4*t)&(np.abs(ys-y)<1.2);s.c[m]=hx('#8a5a34')*(1.15-.35*((i//5)%2));s.a|=m
        hx0,hy0=x,y
        for a in range(8):
            an=a/8*6.28+.3;L=40*k
            pts=[(hx0+math.cos(an)*L*t,hy0+math.sin(an)*L*.45*t+22*t*t*k-9*math.sin(t*3.1)) for t in np.linspace(0,1,9)]
            up=[(px,py-6*math.sin(i/8*3.1)) for i,(px,py) in enumerate(pts)];dn=[(px,py+3*math.sin(i/8*3.1)+(i%2)*2) for i,(px,py) in enumerate(pts)]
            s.vol(s.mask([up+dn[::-1]]),['#3f9a4c','#2f7f44'][a%2],3)
        s.outline('#12301f');S.c[s.a]=s.c[s.a]
    S.dim((.93,.93,.95));
    for i in range(12):coin(S,196+i*13,int(140-14*math.sin(i/11*math.pi*2)),i)
    action(S,104,(322,30,366,76),(424,122),dict(fbody='#7a8a4a',ftail='#5c6a38',fwing='#c23b2c',fcock='#8fd0e6'))
    return hud(finish(S,'',(1,1,1)))
def city():
    S=Scene();sky(S,['#120a2c','#2b1450','#6b2468','#d8506a','#ff9a62'],230)
    S.glow(300,190,170,'#ff6a7a',.4)
    r=random.Random(8)
    def bld(x,w,top,c,win,p,neon=False):
        S.rect(x,top,w,H,c);S.rect(x,top,1,H,hx(c)*1.7);S.rect(x+w-3,top,3,H,hx(c)*.7);S.rect(x,top,w,1,hx(c)*2)
        for yy in range(top+5,232,5):
            for xx in range(x+4,x+w-5,4):
                if r.random()<p:S.rect(xx,yy,2,3,r.choice(win))
        if r.random()<.7:a=x+w//2;S.rect(a,top-14,1,14,hx(c)*1.4);S.rect(a,top-15,1,2,'#ff4050');S.glow(a,top-14,9,'#ff4050',.5)
    x=-6
    while x<W:w=r.randrange(16,34);bld(x,w,r.randrange(70,140),'#4a2358',['#8f4a80','#b8608a'],.3);x+=w+1
    x=-10
    while x<W:w=r.randrange(26,48);bld(x,w,r.randrange(92,176),'#2c1a48',['#ffc86a','#ff8a6a','#6ad8e8'],.42);x+=w+r.randrange(2,10)
    x=-14
    while x<W:w=r.randrange(44,70);bld(x,w,r.randrange(140,196),'#1a1230',['#ffd98a','#58e0f0','#ffd98a'],.34);x+=w+r.randrange(8,26)
    def sign(x,y,w,h,c,rows):
        S.rect(x-2,y-2,w+4,h+4,'#0d0a1a');S.rect(x-1,y-1,w+2,1,c);S.rect(x-1,y+h,w+2,1,c);S.rect(x-1,y,1,h,c);S.rect(x+w,y,1,h,c)
        for i in range(rows): # pictogrammes inventés
            yy=y+3+i*10
            for a in range(4):
                for b in range(7):
                    if r.random()<.6:
                        for X in(x+w//2-4+a,x+w//2+3-a):S.rect(X,yy+b,1,1,c)
        S.glow(x+w/2,y+h/2,max(w,h)*1.1,c,.42)
    sign(38,150,14,54,'#ff3f9a',5);sign(168,166,13,43,'#3fe8ff',4);sign(392,140,14,54,'#ffb03a',5);sign(250,176,34,14,'#59ffb0',1);sign(330,186,13,33,'#ff3f9a',3)
    # voie rapide aérienne
    S.rect(0,214,W,18,'#241c38');S.rect(0,214,W,1,'#8a78b0');S.rect(0,215,W,2,'#4a3c68');S.rect(0,229,W,3,'#120e20')
    for x in range(6,W,24):S.rect(x,220,12,2,'#3fe8ff');S.glow(x+6,221,12,'#3fe8ff',.22)
    for x in range(40,W,110):S.rect(x,232,20,40,'#1a1430');S.rect(x,232,2,40,'#5a4a80')
    # rue mouillée
    src_=S.c[178:232][::-1]
    for y in range(238,H):
        t=(y-238)/32;row=src_[min(53,int((y-238)*1.5))];S.c[y]=hx('#120e22')*.75+np.roll(row,int(2*math.sin(y*1.7)),0)*(.55-.3*t)
    for a,y,c in((70,206,'#e23b5a'),(214,206,'#3a8fd0'),(382,206,'#e0a030')):
        s=Cv(60,26);s.vol(s.mask([[(3,16),(10,10),(20,9),(26,3),(42,3),(48,10),(57,12),(57,19),(3,19)]]),c,4);s.vol(s.mask([[(23,9),(28,5),(40,5),(44,9)]]),'#8fe6f5',2);s.outline();S.put(s,a,y);S.glow(a+31,y+4,26,'#fff0b0',.6);S.glow(a-28,y+4,10,'#ff3040',.7)
    S.dim((.95,.92,1))
    for i in range(6):
        for j in range(3):coin(S,196+i*13,132+j*13,i+j)
    action(S,104,(306,142,366,142),(418,74),dict(fbody='#3b4660',ftail='#28304a',fwing='#ff3f9a',fcock='#3fe8ff',teeth='#3fe8ff'))
    q=random.Random(3)
    for _ in range(170):
        a,b=q.randrange(W),q.randrange(H-9)
        for k in range(q.randrange(4,8)):S.c[b+k,max(0,a-k//3)]=S.c[b+k,max(0,a-k//3)]*.72+hx('#a8c4f0')*.28
    return hud(finish(S,'',(1,1,1)))
def space():
    S=Scene();n1=noise(4,W,H,34);n2=noise(9,W,H,22);n3=noise(12,W,H,9)
    f=lambda n:np.clip((n-n.mean())/n.std()*.5+.35,0,1.3)
    q=lambda a:np.round((a+BAY[ys%4,xs%4]*.12)*8)/8
    S.c[:]=hx('#0a0c22');S.c+=q(f(n1)*(.5+.5*f(n3)))[...,None]*hx('#4a2a6a')*.8+q(f(n2)*f(n3))[...,None]*hx('#1a5a7a')*.55
    r=random.Random(2)
    for _ in range(300):S.c[r.randrange(H),r.randrange(W)]=hx(r.choice(['#ffffff','#a8c0e8','#ffe0b0','#6a78a8']))
    for _ in range(9):
        x,y=r.randrange(10,470),r.randrange(10,200);S.rect(x-2,y,5,1,'#c8dcff');S.rect(x,y-2,1,5,'#c8dcff');S.glow(x,y,12,'#a8c8ff',.35)
    # planète à anneaux
    cx,cy,R=300,96,66;d=np.hypot(xs-cx,ys-cy);m=d<R
    z=np.sqrt(np.clip(R*R-d*d,0,None))/R;l=np.clip(-(xs-cx)/R*.62-(ys-cy)/R*.5+z*.6,0,1)
    band=(np.sin((ys-cy)*.32+n3*40+np.sin(xs*.05)*.8)+1)/2
    RA,RB=ramp('#e08a4a',8),ramp('#b8506a',8);k=np.clip(np.round(l*8-.6+BAY[ys%4,xs%4]*.9),0,7).astype(int);S.c[m]=np.where((band>.5)[...,None],RA[k],RB[k])[m]
    S.glow(cx,cy,R*1.5,'#ff9a5a',.2)
    u=(xs-cx)*math.cos(-.3)+(ys-cy)*math.sin(-.3)*1;v=-(xs-cx)*math.sin(-.3)+(ys-cy)*math.cos(-.3);e=np.hypot(u,v*4.2)
    ring=(e>84)&(e<122)&~((e>101)&(e<105))&((v>0)|~m);t=((e-84)/38)[...,None];S.c[ring]=(hx('#f2d0a0')*(1-t)+hx('#8a5a80')*t)[ring]*(.75+.25*np.sin(e*1.1))[ring][:,None]
    for x,y,w,h_ in((226,30,14,10),(196,40,13,10),(166,206,17,13),(448,214,24,18),(392,34,10,8)): # astéroïdes
        s=Cv(70,60);a=np.arctan2(np.indices((60,70))[0]-30,np.indices((60,70))[1]-35);Y,X=np.indices((60,70));rr=1+.13*np.sin(a*3+x)+.09*np.sin(a*5+y)
        s.vol(((X-35)/w)**2+((Y-30)/h_)**2<rr**2,'#8a7480',min(w,h_)*.8)
        for a_,b_,c_ in((-.3,-.2,.24),(.35,.2,.18),(.1,-.5,.13)):
            m2=((X-35-a_*w)**2+((Y-30-b_*h_)*1.2)**2<(c_*w)**2)&s.a;s.c[m2]*=.62;m3=nd.binary_dilation(m2)&~m2&s.a&(Y>30+b_*h_);s.c[m3]*=1.25
        s.c=np.clip(s.c,0,255);s.outline('#150f22');S.put(s,x,y)
    # station
    S.rect(0,236,W,34,'#39415a');S.rect(0,236,W,2,'#b8c6de');S.rect(0,238,W,3,'#6a7898');S.rect(0,264,W,6,'#1c2236')
    for x in range(0,W,48):
        S.rect(x,238,2,32,'#1c2236');S.rect(x+2,238,1,32,'#7a88a8');S.rect(x+8,246,30,12,'#1c2236');S.rect(x+8,246,30,1,'#0c1020')
        for i in range(4):S.rect(x+11+i*7,249,5,6,'#ffd98a' if (x//48+i)%3 else '#4a6a8a')
        if (x//48)%2==0:S.glow(x+23,252,22,'#ffd98a',.32)
    for x in(112,352):
        S.rect(x,206,4,30,'#8a98b4');S.rect(x,206,1,30,'#dfe8f5')
        for sx in(-46,8):
            S.rect(x+sx,196,42,20,'#b8c6de');S.rect(x+sx+1,197,40,18,'#1f4a9a')
            for i in range(5):S.rect(x+sx+1+i*8,197,1,18,'#6a9ae0')
            S.rect(x+sx+1,206,40,1,'#6a9ae0');
            for i in range(14):S.c[198+i,x+sx+10+i:x+sx+16+i]=np.clip(S.c[198+i,x+sx+10+i:x+sx+16+i]*1.6+20,0,255)
    s=Cv(80,40);s.vol(((np.indices((40,80))[1]-40)/34)**2+((np.indices((40,80))[0]-36)/28)**2<1,'#7a88a8',14);s.outline();S.put(s,236,226);S.rect(214,226,44,3,'#58e0f0');S.glow(236,227,34,'#58e0f0',.35)
    for i in range(12):coin(S,186+(i%6)*13+(i//6)*6,144+(i//6)*13,i)
    action(S,104,(330,126,372,168),(424,92),dict(fbody='#4f9a6a',ftail='#35704c',fwing='#8a5ad0',fcock='#ff7ac8'))
    return hud(finish(S,'',(1,1,1)))
def desert():
    S=Scene();sky(S,['#8f3f34','#d0683c','#f0a050','#ffd890'],214)
    d=np.hypot(xs-356,ys-104);S.c[d<40]=hx('#fff2c0');S.glow(356,104,170,'#ffd070',.55)
    for a in((90,60,1.4,11),(240,44,1.1,12),(440,54,1.2,13)):cloud(S,*a[:3],'#e8a070',a[3])
    ridge(S,196,34,16,3,'#c87850',1)
    r=random.Random(5)
    def ruin(x,w,top,c,lean=0):
        t=[top+r.randrange(-5,14)+(6 if (i//5)%3==0 else 0) for i in range(w)]
        for i in range(w):
            for y in range(max(0,t[i]),236):
                X=int(x+i+(236-y)*lean)
                if 0<=X<W:
                    k=1.18 if i<3 else .72 if i>w-6 else 1;S.c[y,X]=hx(c)*k*(1+((y*7+i*3)%11<2)*-.07)
                    if (y-top)%9 in(3,4,5,6) and i%8 in(2,3,4,5) and i<w-6 and y>t[i]+3:S.c[y,X]=hx(c)*(.42 if (i//8*5+(y-top)//9*3)%7 else 1.6)
        for i in range(3,w,9):S.rect(x+i+(236-t[min(i,w-1)])*lean,t[min(i,w-1)]-8,1,9,hx(c)*.5)
    for x,w,t,l in((6,38,96,0),(60,30,124,.06),(150,44,84,0),(214,30,132,-.05),(286,40,112,.04),(420,46,90,-.03)):ruin(x,w,t,'#a86850',l)
    ridge(S,218,14,20,7,'#b87848',.6)
    for x,w,t,l in((96,46,142,0),(384,36,152,.05)):ruin(x,w,t,'#6e4038',l)
    # épave d'avion de ligne
    s=Cv(200,80);P=lambda *p:s.mask([list(p)])
    s.vol(P((150,40),(168,4),(184,6),(178,46)),'#b04a38',4);s.vol(P((6,52),(22,36),(60,30),(178,36),(182,48),(160,62),(60,68),(16,64)),'#cfc4b4',13);s.vol(P((78,54),(120,54),(150,78),(118,78)),'#a89c8c',4)
    for x in range(40,160,9):s.c[43:47,x:x+4]=hx('#3a2a2a')
    s.c[44:50,14:24]=hx('#3a2a2a');s.c[51:54,30:170][s.a[51:54,30:170]]=hx('#b04a38')
    for a,b,q in((66,40,7),(132,58,6)):m=(np.indices((80,200))[1]-a)**2+((np.indices((80,200))[0]-b)*1.4)**2<q*q;s.c[m&s.a]=hx('#2e2024')
    s.outline('#2a1418');S.put(s,246,206)
    t=ridge(S,240,12,26,21,'#d89850',.3)
    for x in range(W):
        for y in range(t[x],H):
            v=math.sin((y-t[x])*.9+math.sin(x*.05)*4+x*.03);k=1-(y-t[x])*.009;S.c[y,x]=hx('#d89850' if v<.75 else '#eab868')*k
        S.c[t[x],x]=hx('#ffdf98')
    for x in(20,70,330,382,452): # barrière de ferraille
        y0=t[x];S.rect(x,y0-24,3,30,'#5a3a30');S.rect(x,y0-24,1,30,'#a87858')
        for k in range(4):S.rect(x-3+k*3,y0-18+k%2*2,2,1,'#5a3a30')
    s=Cv(60,40);s.vol(((np.indices((40,60))[1]-16)**2+(np.indices((40,60))[0]-28)**2<100),'#3a3034',4);s.vol(((np.indices((40,60))[1]-16)**2+(np.indices((40,60))[0]-28)**2<20),'#d89850',2);s.vol(((np.indices((40,60))[1]-34)**2+(np.indices((40,60))[0]-31)**2<64),'#463a3e',4);s.vol(((np.indices((40,60))[1]-34)**2+(np.indices((40,60))[0]-31)**2<12),'#d89850',2);s.outline();S.put(s,130,238)
    man(166,250,S,0,coat='#8a5a3a',hair='#c23b2c');man(420,252,S,1,coat='#5a6a4a',hair='#2c2420')
    S.dim((.95,.92,.95))
    for i in range(11):coin(S,190+i*13,int(128+abs(i-5)*5),i)
    action(S,104,(316,34,316,96),(420,122),dict(fbody='#a87038',ftail='#7a4a28',fwing='#5a5048',fcock='#d8402a'))
    q=random.Random(3)
    for _ in range(110):
        a,b=q.randrange(W-8),q.randrange(H);S.c[b,a:a+q.randrange(1,6)]=S.c[b,a:a+q.randrange(1,6)].mean(0)*.6+hx('#ffe0a0')*.4
    return hud(finish(S,'',(1,1,1)))
if __name__=='__main__':
    n=sys.argv[1];globals()[n]().resize((1920,1080),Image.NEAREST).save(n+'.png')
