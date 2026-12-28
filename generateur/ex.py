from art import *
import os
O='/mnt/project-files/jeu-avion/godot/sprites/';os.makedirs(O,exist_ok=True)
def sv(s,n):
    ys,xs=np.where(s.a);a=np.dstack([np.clip(s.c,0,255),s.a*255]).astype('uint8')[ys.min():ys.max()+1,xs.min():xs.max()+1];Image.fromarray(a,'RGBA').save(O+n+'.png')
sv(sprite(HERO,.3,130,90,64,48,0,True),'heros_luge')
for n,c in dict(hangar={},ocean=dict(fbody='#7a8a4a',ftail='#5c6a38',fwing='#c23b2c',fcock='#8fd0e6'),ville=dict(fbody='#3b4660',ftail='#28304a',fwing='#ff3f9a',fcock='#3fe8ff',teeth='#3fe8ff'),espace=dict(fbody='#4f9a6a',ftail='#35704c',fwing='#8a5ad0',fcock='#ff7ac8'),desert=dict(fbody='#a87038',ftail='#7a4a28',fwing='#5a5048',fcock='#d8402a')).items():sv(sprite(FOE,.36,76,56,37,31,0,colors=c),'ennemi_'+n)
sv(sprite(MIS,.36,50,30,24,14),'missile')
class T(Scene):
    def put(s,sp,*a,**k):s.got=sp
    def glow(s,*a,**k):pass
t=T()
for i in range(3):coin(t,8,8,i);sv(t.got,f'piece_{i}')
zapper(t,100,100,100,160);sv(t.got,'arc_embout')
for i,(c,h) in enumerate((('#e8edf0','#5a3a22'),('#d98a2e','#2c2420'))):
    for p in(0,1):man(20,40,t,p,c,h);sv(t.got,f'passant{i}_{p}')
