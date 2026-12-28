import json,random,math
from PIL import Image,ImageDraw,ImageFilter,ImageChops
W,H=960,540
HERO=[ # nom, tracé, y où commence l'ombre
('flame','M-110 -11Q-150 -15 -186 0Q-150 13 -110 10Z',2),('flame2','M-110 -6Q-134 -8 -152 0Q-134 7 -110 5Z',9),
('scarf','M-20 -44Q-50 -58 -76 -42Q-94 -32 -118 -48Q-104 -20 -80 -22Q-50 -26 -22 -32Z',-34),
('tail','M-98 12L-122 -36Q-106 -46 -90 -34L-58 10Z',-6),('nozzle','M-94 -9L-114 -15V13L-94 9Z',0),('engine','M-96 -12H-54Q-44 -10 -44 0V12H-96Z',0),
('body','M-40 12Q-48 -38 -14 -46Q14 -44 16 -10L10 12Z',-14),('leg','M-22 12Q-24 -14 4 -15L46 -9Q56 -6 54 12Z',0),('boot','M40 12V-15Q54 -21 61 -6L66 12Z',0),
('gun','M50 -10H86V6H50Z',-2),('barrel','M86 -6H126V2H86Z',-2),('muzzle','M126 -9H135V5H126Z',-2),
('arm','M-18 -34Q-4 -40 6 -28L22 -15L48 -18V-5L16 -1Q0 -6 -18 -18Z',-14),('glove','M42 -11a10 10 0 1 0 20 0a10 10 0 1 0 -20 0Z',-9),
('collar','M-30 -48Q-6 -38 18 -48L16 -34Q-6 -24 -30 -34Z',-37),
('head','M-30 -66a27 25 0 1 0 54 0a27 25 0 1 0 -54 0Z',-54),('nose','M20 -65Q36 -66 34 -56Q27 -49 18 -54Z',-57),('grin','M-4 -53Q10 -44 20 -49Q14 -38 4 -42Q-4 -46 -4 -53Z',0),
('pom','M-28 -109a12 12 0 1 0 24 0a12 12 0 1 0 -24 0Z',-106),('hat','M-32 -72Q-34 -104 -6 -104Q22 -104 25 -74Q-4 -84 -32 -72Z',-88),('cuff','M-36 -78Q-4 -92 28 -81V-70Q-4 -81 -36 -66Z',-76),
('goggle','M-4 -76Q12 -82 29 -76Q34 -66 27 -58Q12 -54 0 -58Q-8 -66 -4 -76Z',99),('lens','M1 -72Q13 -77 25 -72Q28 -66 23 -62Q12 -59 3 -62Q-2 -67 1 -72Z',-67),
('deck','M-104 11H72Q90 11 94 -4L103 4Q100 28 74 28H-104Q-110 19 -104 11Z',19),
('wing','M-42 20L32 20L-4 64Q-12 71 -30 69L-62 66Q-67 61 -60 54Z',46)]
RUN='M-96 46H66Q116 46 108 0Q102 -18 88 -8Q80 2 90 8M-66 44V28M-4 44V28M54 44V28'
FOE=[('ftail','M44 -12L62 -48L80 -46L74 2Z',-12),('fbody','M-62 0Q-44 -28 4 -24Q44 -20 72 -6L76 4Q40 24 -8 26Q-52 24 -62 0Z',6),('fcock','M-20 -23Q-14 -48 8 -44Q24 -38 24 -21Z',-30),
('teeth','M-59 6Q-38 18 -12 9Q-18 25 -40 22Q-54 19 -59 6Z',99),('eye','M-48 -13L-24 -21Q-20 -4 -34 -2Q-46 -3 -48 -13Z',99),('pupil','M-40 -11L-31 -14V-5L-38 -4Z',99),('fwing','M-14 2Q18 -6 46 6Q50 17 32 21L-4 21Q-22 14 -14 2Z',12)]
MIS=[('mflame','M36 -8L74 0L36 8Z',2),('mfin','M14 -10L38 -26V26L14 10Z',0),('mbody','M-42 0Q-30 -13 -10 -13H30V13H-10Q-30 13 -42 0Z',2),('mnose','M-42 0Q-30 -13 -14 -13V13Q-30 13 -42 0Z',2)]
COINS=[(400+i*34,418-70*math.sin(i/6*math.pi)) for i in range(7)]
def g(x,y,s,c,r=0):return f'<g transform="translate({x} {y}) rotate({r}) scale({s})">{c}</g>'
def P(d,**k):return '<path d="%s" %s></path>'%(d,' '.join(f'{a.replace("_","-")}="{b}"' for a,b in k.items()))
def R(x,y,w,h,f,**k):return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{f}" '+' '.join(f'{a.replace("_","-")}="{b}"' for a,b in k.items())+'></rect>'
def C(x,y,r,f,**k):return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{f}" '+' '.join(f'{a.replace("_","-")}="{b}"' for a,b in k.items())+'></circle>'
def page(name,title,font,bg,svg,html,label):
    link=f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={font}&amp;display=swap">'
    s=f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{link}
<style>body{{margin:0}}</style>
</helmet>
<div style="position: relative; width: 960px; height: 540px; overflow: hidden; background: {bg}">
<svg role="img" aria-label="{label}" width="960" height="540" viewBox="0 0 960 540" style="position: absolute; left: 0; top: 0; display: block">{svg}</svg>
{html}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":960,"height":540}}}}'>
class Component extends DCLogic {{ renderVals() {{ return {{}}; }} }}
</script>
</body>
</html>'''
    open(f'project/{name}.dc.html','w').write(s)
def T(x,y,s,txt,css,right=False):return f'<div style="position: absolute; {"right" if right else "left"}: {x}px; top: {y}px; font-size: {s}px; line-height: 1; white-space: nowrap; {css}">{txt}</div>'

# ---------- A : cartoon ----------
INK='#14304a'
CA=dict(flame=('#ff8a2b','#f2551f'),flame2=('#fff0a0',0),scarf=('#ffc928','#e09a12'),tail=('#e8392d','#ae1f1c'),nozzle=('#5d7183','#3d4d5c'),engine=('#8ea4b5','#5d7183'),body=('#8a5230','#623618'),leg=('#3f6f9e','#2b5079'),boot=('#4a2f20','#301c12'),gun=('#5d7183','#3d4d5c'),barrel=('#8ea4b5','#5d7183'),muzzle=('#3d4d5c',0),arm=('#a5643b','#784223'),glove=('#e8392d','#ae1f1c'),collar=('#ffc928','#e09a12'),head=('#ffd0a3','#eda874'),nose=('#ff9d7a','#e87b58'),grin=('#ffffff',0),pom=('#ffffff','#cfe3f0'),hat=('#1f9e8f','#14756b'),cuff=('#ffffff','#cfe3f0'),goggle=('#4a2f20',0),lens=('#9deaff','#5cc4ea'),deck=('#d98d45','#a9632a'),wing=('#e8392d','#ae1f1c'),
 ftail=('#4c2a63','#331a45'),fbody=('#7d4a9c','#573070'),fcock=('#b8f07a','#82c048'),teeth=('#ffffff',0),eye=('#ffffff',0),pupil=(INK,0),fwing=('#ff8a2b','#d9621a'),mflame=('#ffc928','#ff8a2b'),mfin=('#ae1f1c',0),mbody=('#ffffff','#bdd3e2'),mnose=('#e8392d','#ae1f1c'))
def cart(parts,pre):
    o=''
    for n,d,y in parts:
        f,k=CA[n];o+=P(d,fill=f)
        if k:o+=f'<clipPath id="{pre}{n}"><path d="{d}"></path></clipPath>'+R(-200,y,400,200,k,clip_path=f'url(#{pre}{n})')
        o+=P(d,fill='none',stroke=INK,stroke_width=3.2 if n not in('lens','grin','pupil','flame2') else 1.8,stroke_linejoin='round')
    return o
def range_(pts,base,fill,cap,sh):
    o='';
    for x,h,w in pts:
        t=base-h;o+=P(f'M{x-w} {base}Q{x-w*.35:.0f} {base-h*.55:.0f} {x-10} {t+6}Q{x} {t-6} {x+10} {t+6}Q{x+w*.4:.0f} {base-h*.5:.0f} {x+w} {base}Z',fill=fill)
        o+=P(f'M{x} {t-1}Q{x+6} {t} {x+10} {t+6}Q{x+w*.4:.0f} {base-h*.5:.0f} {x+w} {base}H{x+w*.25:.0f}Q{x+w*.02:.0f} {base-h*.45:.0f} {x} {t-1}Z',fill=sh)
        c=h*.34;a=w*.215
        o+=P(f'M{x-a:.0f} {t+c:.0f}Q{x-a*.6:.0f} {t+c*.55:.0f} {x-10} {t+6}Q{x} {t-6} {x+10} {t+6}Q{x+a*.65:.0f} {t+c*.5:.0f} {x+a*1.05:.0f} {t+c:.0f}L{x+a*.45:.0f} {t+c*.8:.0f}L{x+a*.12:.0f} {t+c*1.25:.0f}L{x-a*.35:.0f} {t+c*.85:.0f}Z',fill=cap)
    return o
def pine(x,y,s,a,b,snow):
    o=R(-4,-6,8,12,'#5a3620')
    for i,(w,yy) in enumerate([(30,-2),(24,-24),(17,-44)]):
        o+=P(f'M{-w} {yy}Q0 {yy+8} {w} {yy}L0 {yy-36}Z',fill=a)+P(f'M4 {yy+5}Q{w*.6:.0f} {yy+4} {w} {yy}L0 {yy-36}Z',fill=b)+P(f'M{-w*.52:.0f} {yy-17}Q{-w*.2:.0f} {yy-10} 0 {yy-17}Q{w*.25:.0f} {yy-10} {w*.5:.0f} {yy-17}L0 {yy-36}Z',fill=snow)
    return g(x,y,s,o)
cloud=lambda x,y,s,f:g(x,y,s,P('M-90 20Q-104 -6 -72 -12Q-66 -44 -30 -36Q-6 -66 30 -42Q62 -48 68 -16Q100 -12 88 20Z',fill=f))
a='<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a9ddb"></stop><stop offset="1" stop-color="#d4f4ff"></stop></linearGradient></defs>'+R(0,0,W,H,'url(#sky)')
a+=C(770,96,84,'#fff6c8',opacity=.35)+C(770,96,54,'#fff3b0')+cloud(420,92,1,'#ffffff')+cloud(905,190,.7,'#ffffffcc')+cloud(120,190,.6,'#ffffffcc')
a+=range_([(120,230,210),(370,190,190),(640,250,230),(900,200,200)],470,'#8ccbe4','#ffffff','#73b7d6')
a+=range_([(250,170,190),(520,130,170),(800,180,210)],490,'#4d95bb','#ffffff','#3a7ca2')
a+=P('M0 452Q160 402 340 452T700 446T960 430V540H0Z',fill='#e3f4fb')
for x,y,s in[(60,455,1),(110,462,.75),(560,470,.8),(850,456,1.1),(905,464,.8)]:a+=pine(x,y,s,'#1f8a72','#156454','#ffffff')
a+=P('M0 500Q240 456 480 498T960 484V540H0Z',fill='#ffffff')+P('M0 522Q300 494 560 524T960 512V540H0Z',fill='#cfe7f3')
for x,y in COINS:a+=C(x,y,14,'#e09a12',stroke=INK,stroke_width=3)+C(x-1,y-1,9.5,'#ffd83d')+C(x-3,y-4,3,'#fff6c0')
for i in range(3):a+=g(480+i*76,238-i*6,1,P('M-22 -4H12Q24 0 12 4H-22Z',fill='#fff0a0',stroke='#f2551f',stroke_width=3),-4)
a+=g(268,262,1.32,P(RUN,fill='none',stroke=INK,stroke_width=11,stroke_linecap='round')+P(RUN,fill='none',stroke='#cfdde8',stroke_width=5,stroke_linecap='round')+cart(HERO,'h'),-5)
a+=g(792,206,1.25,cart(FOE,'f')+P('M-68 -34V34',stroke=INK,stroke_width=5,stroke_linecap='round')+C(-66,0,6,'#ffc928',stroke=INK,stroke_width=3),3)+g(850,352,1,cart(MIS,'m'))
random.seed(3)
for i in range(38):a+=C(random.randint(0,W),random.randint(0,H),random.choice([2,3,4]),'#ffffff')
sh=f'font-family: \'Lilita One\', sans-serif; color: #ffffff; text-shadow: 0 3px 0 {INK}, 0 0 6px {INK}'
page('Main','A. Cartoon coloré','Lilita+One','#2a9ddb',a,T(28,24,44,'1 240 m',sh)+T(28,74,26,'86 pièces',sh+'; color: #ffe07a')+T(28,28,26,'Vague 3',sh,True),'Un pilote sur une luge volante au-dessus de montagnes enneigées, style cartoon')

# ---------- C : néon ----------
CY,MG,LM,OR='#2ff3ff','#ff2f8e','#c6ff3d','#ff9a3d'
def neon(parts,cm,base):
    o=''
    for n,d,y in parts:
        c=cm.get(n,base);o+=P(d,fill=c if n in('flame2','lens','eye','muzzle','mnose') else '#07131f',stroke=c,stroke_width=2.6,stroke_linejoin='round')
    return o
def glow(x,y,s,c,r=0):return g(x,y,s,f'<g filter="url(#gl)" opacity=".85">{c}</g>{c}',r)
c='<defs><filter id="gl" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="7"></feGaussianBlur></filter><linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd23d"></stop><stop offset="1" stop-color="#ff2f8e"></stop></linearGradient><linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a3350"></stop><stop offset="1" stop-color="#03070d"></stop></linearGradient></defs>'
c+=R(0,0,W,H,'#040a12')
random.seed(5)
for i in range(70):c+=C(random.randint(0,W),random.randint(0,300),random.choice([1,1,1.6]),random.choice(['#ffffff',CY,'#9fc6d8']),opacity=random.choice([.5,.8,1]))
c+=C(560,270,150,MG,opacity=.16)+C(560,270,122,'url(#sun)')
for i in range(6):c+=R(420,268+i*20,280,4+i*2.4,'#040a12')
def poly(pts,col,fill,base):
    d='M'+'L'.join(f'{x} {y}' for x,y in pts)
    o=P(d+f'V{base}H{pts[0][0]}Z',fill=fill)
    for i,(x,y) in enumerate(pts):
        if 0<i<len(pts)-1:
            for q in(-60,-20,30,70):o+=P(f'M{x} {y}L{x+q} {base}',stroke=col,stroke_width=1,opacity=.35,fill='none')
    return o+P(d,fill='none',stroke=col,stroke_width=6,opacity=.3)+P(d,fill='none',stroke=col,stroke_width=2,stroke_linejoin='round')
c+=poly([(0,330),(70,250),(130,300),(230,190),(330,320),(400,280),(470,390)],CY,'#06182a',400)+poly([(620,390),(700,290),(760,340),(850,220),(910,290),(960,250)],CY,'#06182a',400)
c+=R(0,398,W,142,'url(#fl)')
for i in range(-14,15):c+=P(f'M{480+i*42} 398L{480+i*190} 540',stroke=CY,stroke_width=1.4,opacity=.5)
for i in range(8):y=398+142*(i/7.5)**2;c+=P(f'M0 {y:.0f}H960',stroke=CY,stroke_width=1.6,opacity=.6)
for x,y in COINS:c+=glow(x,y,1,P('M0 -14L12 0L0 14L-12 0Z',fill='#2a2f06',stroke=LM,stroke_width=2.6)+P('M0 -6L5 0L0 6L-5 0Z',fill=LM))
for i in range(3):c+=glow(484+i*76,238-i*6,1,P('M-30 0H26',stroke='#eaffff',stroke_width=5,stroke_linecap='round'),-4)
c+=glow(268,262,1.32,P(RUN,fill='none',stroke=CY,stroke_width=4,stroke_linecap='round')+neon(HERO,dict(flame=OR,flame2='#fff3b0',scarf=MG,collar=MG,wing=MG,tail=MG,head='#eafcff',nose='#eafcff',grin='#eafcff',hat=LM,cuff=LM,pom=LM,goggle=OR,lens=OR,glove=MG,muzzle='#eafcff'),CY),-5)
c+=glow(792,206,1.25,neon(FOE,dict(eye=LM,pupil='#07131f',fcock=OR,fwing=OR,teeth='#eafcff'),MG)+P('M-68 -34V34',stroke='#eafcff',stroke_width=3),3)+glow(850,352,1,neon(MIS,dict(mflame='#fff3b0',mnose=MG),OR))
nf=lambda col:f"font-family: 'Orbitron', sans-serif; font-weight: 800; color: {col}; text-shadow: 0 0 14px {col}"
page('Neon','C. Néon futuriste','Orbitron:wght@800','#040a12',c,T(28,26,38,'1 240 M',nf('#eafcff'))+T(28,74,22,'86 crédits',nf(LM))+T(28,30,22,'Vague 3',nf(MG),True),'La même scène en traits de néon sur fond noir')

# ---------- D : BD sombre ----------
K='#0d0e10';RD='#c8201c';BO='#e9e6df'
GR=dict(flame=(RD,K),flame2=(BO,0),scarf=(RD,'#7d1010'),collar=(RD,'#7d1010'),wing=('#77797c',K),tail=('#77797c',K),nozzle=('#4a4c50',K),engine=('#9b9da0',K),body=('#5a5c60',K),leg=('#6d6f73',K),boot=('#2c2d30',K),gun=('#77797c',K),barrel=('#b9b9b6',K),muzzle=(BO,K),arm=('#8a8c8f',K),glove=('#b9b9b6',K),head=('#d8d5ce','#55575a'),nose=('#d8d5ce','#55575a'),grin=(BO,0),pom=('#b9b9b6','#55575a'),hat=('#4a4c50',K),cuff=('#b9b9b6','#55575a'),goggle=(K,0),lens=(RD,'#7d1010'),deck=('#9b9da0',K),
 ftail=('#2c2d30',K),fbody=('#55575a',K),fcock=(RD,'#7d1010'),teeth=(BO,0),eye=(RD,0),pupil=(BO,0),fwing=('#77797c',K),mflame=(BO,RD),mfin=(K,0),mbody=('#9b9da0',K),mnose=(RD,K))
def bd(parts,pre):
    o=''.join(P(d,fill=BO,stroke=BO,stroke_width=13,stroke_linejoin='round') for n,d,y in parts)
    for n,d,y in parts:
        f,k=GR[n];o+=P(d,fill=f,stroke=K,stroke_width=5.5 if n not in('lens','grin','pupil','flame2','eye','nose') else 2.4,stroke_linejoin='round')
        if k:
            o+=f'<clipPath id="{pre}{n}"><path d="{d}"></path></clipPath><g clip-path="url(#{pre}{n})">'+P(f'M-200 {y+5}L200 {y-3}V200H-200Z',fill=k)
            o+=''.join(P(f'M{i} {y-9}L{i-7} {y+6}',stroke=k,stroke_width=1.7) for i in range(-190,190,8))+'</g>'
    return o
d='<defs><filter id="ink" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4"></feTurbulence><feDisplacementMap in="SourceGraphic" scale="6"></feDisplacementMap></filter><pattern id="dot" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><circle cx="4.500" cy="4.500" r="2.300" fill="#0d0e10"></circle></pattern></defs>'
d+=R(0,0,W,H,'#a9aaa9')+R(0,0,W,250,'url(#dot)',opacity=.55)+C(640,170,118,BO)
d+='<g filter="url(#ink)">'
d+=P('M0 0H960V70Q880 110 800 78Q700 130 610 74Q520 120 420 80Q300 140 210 92Q110 140 0 96Z',fill=K)+P('M0 96Q110 140 210 92Q300 140 420 80Q360 150 250 138Q120 176 0 134Z',fill='#55575a')
def rock(x,h,w,b):
    t=b-h;o=P(f'M{x-w} {b}L{x-w*.45:.0f} {b-h*.5:.0f}L{x-w*.3:.0f} {b-h*.62:.0f}L{x} {t}L{x+w*.25:.0f} {b-h*.7:.0f}L{x+w*.5:.0f} {b-h*.4:.0f}L{x+w} {b}Z',fill=K)
    o+=P(f'M{x} {t}L{x-w*.3:.0f} {b-h*.62:.0f}L{x-w*.45:.0f} {b-h*.5:.0f}L{x-w*.72:.0f} {b-h*.25:.0f}L{x-w*.38:.0f} {b-h*.38:.0f}L{x-w*.3:.0f} {b-h*.2:.0f}L{x-w*.14:.0f} {b-h*.55:.0f}L{x-w*.06:.0f} {b-h*.36:.0f}Z',fill=BO)
    return o+''.join(P(f'M{x+w*(.1+i*.1):.0f} {b-h*(.78-i*.12):.0f}L{x+w*(.02+i*.1):.0f} {b-h*(.4-i*.07):.0f}',stroke='#77797c',stroke_width=2.5) for i in range(5))
d+=rock(90,250,190,480)+rock(470,210,200,480)+rock(860,270,230,480)+rock(290,160,160,490)+rock(680,140,170,490)
d+=P('M0 470Q180 432 400 476T960 450V540H0Z',fill=BO)+P('M0 505Q220 470 480 508T960 492V540H0Z',fill='#77797c')+P('M0 524Q300 500 600 528T960 516V540H0Z',fill=K)
for x,s in[(40,1.1),(120,.8),(790,1),(900,1.3)]:d+=g(x,478,s,P('M-3 4V-80H3V4ZM-26 -8L0 -34L24 -4L0 -16ZM-20 -30L0 -58L20 -28L0 -38ZM-13 -52L0 -86L13 -52L0 -60Z',fill=K))
d+='</g>'
for x,y in COINS:d+=C(x,y,14,BO,stroke=K,stroke_width=5)+P(f'M{x+1:.0f} {y-9:.0f}A9 9 0 0 1 {x+1:.0f} {y+9:.0f}Z',fill=K)
for i in range(3):d+=g(484+i*76,238-i*6,1,P('M-32 0L10 -6L30 0L10 6Z',fill=BO,stroke=K,stroke_width=3.5),-4)
d+=g(268,262,1.32,P(RUN,fill='none',stroke=K,stroke_width=13,stroke_linecap='round')+P(RUN,fill='none',stroke=BO,stroke_width=3.5,stroke_linecap='round')+bd(HERO,'h'),-5)
d+=g(792,206,1.25,bd(FOE,'f')+P('M-68 -36L-64 36',stroke=K,stroke_width=7),3)+g(850,352,1,bd(MIS,'m'))
random.seed(9)
for i in range(46):x,y=random.randint(0,W),random.randint(60,H);d+=P(f'M{x} {y}l-14 5',stroke=BO,stroke_width=2.5,stroke_linecap='round')
d+=R(6,6,948,528,'none',stroke=K,stroke_width=12)
bf="font-family: 'Bangers', cursive; letter-spacing: 1px; "
page('BD','D. BD sombre','Bangers','#a9aaa9',d,T(30,28,40,'1 240 m',bf+f'background: {BO}; color: {K}; border: 4px solid {K}; padding: 6px 14px')+T(30,92,24,'86 pièces',bf+f'background: {RD}; color: #ffffff; border: 4px solid {K}; padding: 4px 12px')+T(30,28,26,'Vague 3',bf+f'background: {BO}; color: {K}; border: 4px solid {K}; padding: 5px 12px',True)+T(470,134,54,'Ratatata !',bf+f'color: {RD}; -webkit-text-stroke: 2px {BO}; text-shadow: 4px 4px 0 {K}; transform: rotate(-8deg)'),'La même scène en noir, gris et rouge, encrée comme une BD')

# ---------- B : pixel art, 240 x 135 agrandi 4 fois ----------
random.seed(2)
im=Image.new('RGB',(240,135));px=ImageDraw.Draw(im)
bands=['#2b3a8c','#3558b0','#3f7fd0','#5aa6e2','#86cbee','#b9e6f5']
bd4=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
hx=lambda s:tuple(int(s[i:i+2],16) for i in(1,3,5))
for y in range(135):
    t=min(y/112*5,4.999);i=int(t);f=t-i
    for x in range(240):im.putpixel((x,y),hx(bands[i+1 if max(0,(f-.55)/.45)*16>bd4[y%4][x%4]+.5 else i]))
px.ellipse((150,8,178,36),fill='#ffe98a');px.ellipse((153,11,175,33),fill='#fff8d0')
def pcloud(x,y,s=1):
    for a,b,w,h in[(0,6,34,5),(5,2,12,8),(14,-2,13,10),(25,3,8,6)]:px.rectangle((x+a*s,y+b*s,x+(a+w)*s,y+(b+h)*s),fill='#ffffff')
    px.rectangle((x,y+10*s,x+34*s,y+11*s),fill='#b9d8f0')
pcloud(88,16);pcloud(208,46);pcloud(8,44)
def pm(x,h,w,b,c1,c2):
    for r in range(h):
        y=b-h+r;l=int(w*r/h+(r//3%2));m=x+(r//5%3)-1
        px.line((x-l,y,x+l,y),fill=c1);px.line((m,y,x+l,y),fill=c2)
        if r<h*.34+0:
            px.line((x-l,y,x+l,y),fill='#ffffff');px.line((m+1,y,x+l,y),fill='#c4dcf2')
        elif r<h*.46:
            for q in range(x-l,x+l+1):
                if (q*7//4)%5<3-(r-h*.34)*.35:px.point((q,y),fill='#ffffff' if q<m else '#c4dcf2')
for z in[(30,60,46),(95,48,42),(160,64,54),(228,52,46)]:pm(*z,118,'#6f9fd6','#5a86c2')
for z in[(62,42,42),(130,32,38),(200,46,48)]:pm(*z,122,'#3f63a6','#314f8c')
for x in range(240):
    y=114+int(3*math.sin(x/19)+2*math.sin(x/7+1));px.line((x,y,x,135),fill='#ffffff');px.line((x,y+7+int(2*math.sin(x/11)),x,135),fill='#cfe4f5');px.line((x,y+14,x,135),fill='#9fc3e6')
def ppine(x,b,n):
    px.rectangle((x-1,b-2,x,b+2),fill='#5a3420')
    for k in range(n):
        for r in range(6):
            y=b-3-k*5-(5-r);w=r+max(0,(n-k-1));px.line((x-w,y,x+w-1,y),fill='#1f7a5c');px.line((x,y,x+w-1,y),fill='#125040')
            if r<2:px.line((x-w,y,x+w-1,y),fill='#ffffff')
for x,b,n in[(14,118,4),(27,120,3),(140,119,3),(212,117,4),(228,120,3)]:ppine(x,b,n)

import re
def poly_(d):
    tk=re.findall(r'[A-Za-z]|-?\d*\.?\d+',d);out=[];cur=[];i=0;x=y=0;c='M'
    def n(k):
        nonlocal i
        v=[float(t) for t in tk[i:i+k]];i+=k;return v
    while i<len(tk):
        if tk[i].isalpha():c=tk[i];i+=1
        if c in'Zz':
            if cur:out.append(cur);cur=[]
            continue
        if c=='M':
            x,y=n(2);cur=[(x,y)];c='L'
        elif c=='L':x,y=n(2);cur.append((x,y))
        elif c=='H':x,=n(1);cur.append((x,y))
        elif c=='V':y,=n(1);cur.append((x,y))
        elif c=='Q':
            a,b,e,f=n(4)
            for k in range(1,9):t=k/8;cur.append(((1-t)**2*x+2*t*(1-t)*a+t*t*e,(1-t)**2*y+2*t*(1-t)*b+t*t*f))
            x,y=e,f
        elif c=='a':
            rx,ry,_,_,sw,dx,dy=n(7);sg=1 if dx>0 else -1
            for k in range(1,13):t=k/12*math.pi;cur.append((x+dx/2-sg*rx*math.cos(t),y+(ry*math.sin(t))*(-sg)))
            x+=dx
    if cur:out.append(cur)
    return out
def spr(parts,cx,cy,s,runner=False):
    L=Image.new('RGBA',(240,135),(0,0,0,0))
    f=lambda q:[(round(cx+a*s),round(cy+b*s)) for a,b in q]
    def layer(d,col,k=None,ys=0,edge=True):
        m=Image.new('L',(240,135),0);D=ImageDraw.Draw(m)
        for q in poly_(d):D.polygon(f(q),fill=255)
        if edge:
            e=ImageChops.subtract(m.filter(ImageFilter.MaxFilter(3)),m);e=ImageChops.multiply(e,L.getchannel('A'))
            L.paste(hx(INK)+(255,),mask=e)
        L.paste(hx(col)+(255,),mask=m)
        if k:
            h=Image.new('L',(240,135),0);ImageDraw.Draw(h).rectangle((0,round(cy+ys*s),240,135),fill=255);L.paste(hx(k)+(255,),mask=ImageChops.multiply(m,h))
    if runner:
        D=ImageDraw.Draw(L)
        for q in poly_(RUN):D.line(f(q),fill=hx('#cfdde8')+(255,),width=2)
    for n,d,y in parts:
        c,k=CA[n]
        layer(d,c,k or None,y,n in('scarf','wing','head','hat','arm','body','tail','engine','goggle','fwing','fcock','eye','teeth','deck'))
    a=L.getchannel('A');o=Image.new('L',a.size,0)
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):o=ImageChops.lighter(o,ImageChops.offset(a,dx,dy))
    im.paste(hx(INK),mask=o);im.paste(L,mask=a)
spr(HERO,66,66,.34,True);spr(FOE,198,52,.32);spr(MIS,212,88,.27)
px.line((176,41,176,63),fill=INK,width=2)
for x,y in COINS:
    x,y=int(x/4),int(y/4);px.ellipse((x-4,y-4,x+4,y+4),fill=INK);px.ellipse((x-3,y-3,x+3,y+3),fill='#e09a12');px.rectangle((x-2,y-2,x+1,y+2),fill='#ffd83d');px.point((x-1,y-2),fill='#ffffff')
for i in range(3):
    x,y=120+i*18,59-i;px.rectangle((x-1,y-1,x+8,y+2),fill='#c8401a');px.rectangle((x,y,x+7,y+1),fill='#fff0a0')
for i in range(45):px.point((random.randint(0,239),random.randint(0,134)),fill='#ffffff')
im.resize((960,540),Image.NEAREST).save('pixel.png')
import sys
url=sys.argv[1] if len(sys.argv)>1 else 'pixel.png'
pf=f"font-family: 'Press Start 2P', monospace; color: #ffffff; text-shadow: 4px 4px 0 {INK}"
page('Pixel','B. Pixel art rétro','Press+Start+2P','#3f7fd0','',T(28,28,32,'1240 M',pf)+T(28,76,20,'86 PIÈCES',pf+'; color: #ffe07a')+T(28,32,20,'VAGUE 3',pf,True),'x')
q=open('project/Pixel.dc.html').read();q=re.sub(r'<svg.*?</svg>',f'<img src="{url}" alt="La même scène en pixel art" style="position: absolute; left: 0; top: 0; width: 960px; height: 540px; image-rendering: pixelated">',q,flags=re.S);open('project/Pixel.dc.html','w').write(q)
B={}
for n,t,x,y in[('Main','A. Cartoon coloré',0,0),('Pixel','B. Pixel art rétro',1040,0),('Neon','C. Néon futuriste',0,660),('BD','D. BD sombre',1040,660)]:B[n+'.dc.html']=dict(x=x,y=y,w=960,h=540,title=t)
json.dump({"v":3,"createdOnFiles":{"v":1,"at":"2026-12-28T10:50:00Z"},"title":"Jeu d'avion, les 4 styles","launch":{"view":"canvas"},"pages":[],"boards":B,"order":list(B),"notes":{"titre":{"x":0,"y":-260,"text":"La même scène dans 4 styles","kind":"title1","maxW":2000}},"designSystems":[]},open('project/canvas.json','w'),ensure_ascii=False,indent=1)
