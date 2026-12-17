# Střely, efekty, hrob a semínka (2026-12-17) z Pepových listů z Gemini -> assets/fx.webp + JSON pro FX_META.
#   python3 build_fx.py <složka se zdroji> <assets>
# strely_sheet.jpg 4x4: trn, bomba, seminko, lahvicka / kapka, vcela, vcela2, dyne / koren, kaktus, pyl, led / voda, msice, koule, jiskra
# efekty_sheet.jpg 4x4 (řádek = 4 snímky): vyb (hlína), kys (kyselina), zab (záblesk), kour (kouř)
# hrob_duch.png (průhledné): hrob, duch;  seminka_regen_srdce.jpg: sem_regen, sem_srdce
import sys,json,numpy as np
from PIL import Image
D=sys.argv[1].rstrip('/')+'/';OUT=sys.argv[2]
def alpha(im):
    a=np.array(im.convert('RGB')).astype(float);l=a.max(2);al=np.clip((l-14)/40,0,1)*255
    return Image.fromarray(np.dstack([a,al]).astype('uint8'),'RGBA')
def tight(im,pad=2):
    b=np.array(im)[...,3]>30;ys,xs=np.where(b)
    return im.crop((max(0,xs.min()-pad),max(0,ys.min()-pad),xs.max()+pad,ys.max()+pad)) if len(xs) else im
def fit(im,m):k=m/max(im.size);return im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS)
items=[]
S=Image.open(D+'strely_sheet.jpg');c=S.width//4
for i,n in enumerate('trn bomba seminko lahvicka kapka vcela vcela2 dyne koren kaktus pyl led voda msice koule jiskra'.split()):
    items.append((n,fit(tight(alpha(S.crop(((i%4)*c,(i//4)*c,(i%4+1)*c,(i//4+1)*c)))),96)))
E=Image.open(D+'efekty_sheet.jpg');c=E.width//4
for r,n in enumerate(['vyb','kys','zab','kour']):
    fr=[tight(alpha(E.crop((k*c,r*c,(k+1)*c,(r+1)*c)))) for k in range(4)];m=max(max(f.size) for f in fr);k=192/m
    for j,f in enumerate(fr):items.append((f'{n}{j}',f.resize((max(1,round(f.width*k)),max(1,round(f.height*k))),Image.LANCZOS)))
G=Image.open(D+'hrob_duch.png').convert('RGBA');h=G.width//2
items.append(('hrob',fit(tight(G.crop((0,0,h,G.height))),200)));R=G.crop((h,0,G.width,G.height));ra=np.array(R).astype(int);blue=(ra[...,3]>30)&(ra[...,2]>ra[...,0]+10)  # duch = modrobílá část (bez květináče)
ys,xs=np.where(blue);gh=np.array(R);gh[...,3]=np.where(blue|((ra[...,3]>30)&(np.arange(R.height)[:,None]<ys.max()-40)&(ra[...,0]>150)&(ra[...,2]>150)),gh[...,3],0)
items.append(('duch',fit(tight(Image.fromarray(gh,'RGBA').crop((xs.min()-10,ys.min()-10,xs.max()+10,ys.max()+10))),140)));items.append(('kvetinac',fit(tight(R.crop((0,ys.max()-30,R.width,R.height))),140)))
Z=Image.open(D+'seminka_regen_srdce.jpg');h=Z.width//2
items.append(('sem_regen',fit(tight(alpha(Z.crop((0,0,h,Z.height)))),110)));items.append(('sem_srdce',fit(tight(alpha(Z.crop((h,0,Z.width,Z.height)))),110)))
W=1024;x=y=rh=0;pos=[]
for n,im in items:
    if x+im.width>W:x=0;y+=rh+2;rh=0
    pos.append((x,y));x+=im.width+2;rh=max(rh,im.height)
at=Image.new('RGBA',(W,y+rh));meta={}
for (n,im),(px,py) in zip(items,pos):at.paste(im,(px,py));meta[n]=[px,py,im.width,im.height]
at.save(OUT+'/fx.webp',quality=88,method=6);print(json.dumps(meta,separators=(',',':')))
