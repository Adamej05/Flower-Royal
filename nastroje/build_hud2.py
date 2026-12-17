# HUD v2 (2026-12-17): rozřeže Pepův UI kit z Gemini (ui_kit_v2.jpg, černé pozadí) -> assets/hud2.webp + JSON pro HUD2_META,
# a logo (logo_v2.jpg) -> assets/logo.webp.   python3 build_hud2.py <zdroje> <assets>
import sys,json,numpy as np
from PIL import Image
D=sys.argv[1].rstrip('/')+'/';OUT=sys.argv[2]
def alpha(im,lo=12,rng=30):
    a=np.array(im.convert('RGB')).astype(float);l=a.max(2);al=np.clip((l-lo)/rng,0,1)*255
    return Image.fromarray(np.dstack([a,al]).astype('uint8'),'RGBA')
# boxy (x,y,w,h) nalezené v listu 2048x2048
B={'rose':(1056,96,916,416),'vine':(80,104,916,400),'ring':(88,556,388,376),'sun':(1172,560,360,364),'leaf':(1588,564,320,344),
   'bar':(528,568,604,228),'fill':(560,804,408,76),'plank':(80,976,964,316),'gold':(1388,988,292,296),'ring2':(1100,996,280,284),
   'roots':(76,1324,484,396),'paper':(944,1348,580,624),'ringr':(604,1416,296,224),'btn':(96,1776,388,172)}
K=Image.open(D+'ui_kit_v2.jpg');items=[]
for n,(x,y,w,h) in B.items():
    im=alpha(K.crop((x,y,x+w,y+h)));im=im.resize((w//2,h//2),Image.LANCZOS);items.append((n,im))
W=1024;x=y=rh=0;pos=[]
for n,im in items:
    if x+im.width>W:x=0;y+=rh+2;rh=0
    pos.append((x,y));x+=im.width+2;rh=max(rh,im.height)
at=Image.new('RGBA',(W,y+rh));meta={}
for (n,im),(px,py) in zip(items,pos):at.paste(im,(px,py));meta[n]=[px,py,im.width,im.height]
at.save(OUT+'/hud2.webp',quality=90,method=6);print(json.dumps(meta,separators=(',',':')))
L=alpha(Image.open(D+'logo_v2.jpg'),14,40);b=np.array(L)[...,3]>40;ys,xs=np.where(b)
L=L.crop((xs.min()-6,ys.min()-6,xs.max()+6,ys.max()+6));L.thumbnail((520,520),Image.LANCZOS);L.save(OUT+'/logo.webp',quality=92)
# samostatné kousky pro CSS lišty zbraní (HUD 2)
A=Image.open(OUT+'/hud2.webp')
for n,f in [('ring2','hud2_slot'),('gold','hud2_slot_on'),('plank','hud2_lista')]:
    x,y,w,h=meta[n];A.crop((x,y,x+w,y+h)).save(f'{OUT}/{f}.webp',quality=90)
# --- UI kit v3 (2026-12-17, ui_kit_v3.jpg 1024x1024): tenké rámy týmů, cedulky, sloty zbraní, lišta. Přepíše vine/rose/btn, přidá plate.
import os
if os.path.exists(D+'ui_kit_v3.jpg'):
    from PIL import ImageDraw
    K3=Image.open(D+'ui_kit_v3.jpg').convert('RGB')
    def cut3(x,y,w,h,p=6):
        im=K3.crop((x-p,y-p,x+w+p,y+h+p));a=np.array(im).astype(float);l=a.max(2)
        dk=l<28;bg=np.zeros_like(dk);bg[0,:]=bg[-1,:]=bg[:,0]=bg[:,-1]=True;bg&=dk
        while True:
            g=bg.copy();g[1:]|=bg[:-1];g[:-1]|=bg[1:];g[:,1:]|=bg[:,:-1];g[:,:-1]|=bg[:,1:];g&=dk
            if (g==bg).all():break
            bg=g
        al=np.where(bg,np.clip((l-10)/30,0,1)*255,255)
        o=Image.fromarray(np.dstack([a,al]).astype('uint8'),'RGBA');bb=o.getbbox();return o.crop(bb)
    B3={'slot':(56,56,284,280),'slot_on':(380,68,264,256),'slot_lock':(684,56,280,280),'lista':(44,360,936,208),
        'vine':(32,596,472,220),'rose':(516,588,480,232),'btn':(108,860,324,88),'plate':(592,840,324,124)}
    P={n:cut3(*b) for n,b in B3.items()}
    for n in ('slot','slot_on','slot_lock','lista'):
        im=P[n]
        if n!='lista':im=im.resize((160,160),Image.LANCZOS)
        im.save(f'{OUT}/hud2_{n}.webp',quality=90)
    # přidat do atlasu (pod stávající)
    A=Image.open(OUT+'/hud2.webp');y0=A.height+2;x=0;rh=0;add={}
    for n in ('vine','rose','btn','plate'):
        im=P[n]
        if x+im.width>W:x=0;y0+=rh+2;rh=0
        add[n]=(x,y0,im);x+=im.width+2;rh=max(rh,im.height)
    N=Image.new('RGBA',(W,y0+rh));N.paste(A,(0,0))
    for n,(px,py,im) in add.items():N.paste(im,(px,py));meta[n]=[px,py,im.width,im.height]
    N.save(OUT+'/hud2.webp',quality=90,method=6);print(json.dumps(meta,separators=(',',':')))
