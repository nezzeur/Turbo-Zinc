import s1,s2,os
from PIL import Image
O='/mnt/project-files/jeu-avion/godot/fonds/';os.makedirs(O,exist_ok=True)
no=lambda *a,**k:None
for m in(s1,s2):m.action=no;m.coin=no;m.man=no;m.hud=lambda c,*a:Image.fromarray(c.astype('uint8'))
for n,f in dict(hangar=s1.hangar,ocean=s2.ocean,ville=s2.city,espace=s2.space,desert=s2.desert).items():f().save(O+n+'.png')
