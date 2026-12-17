# Grafika náhodných událostí (2026-12-17) z Pepových obrázků z Gemini (průhledné PNG) -> assets/udalosti.webp + JSON pro UD_META.
#   python3 build_udalosti.py <složka se zdroji> <assets>
# udalosti_sheet.png 4x4: tornado0-3 / sisk, sisk2, prask, prask2 / mrak_slunce, kapka, cak, klicek / ik_storm, ik_cones, ik_quake, ik_rain
# udalosti_ikona_hojnost.png: ik_gift
import sys,json,numpy as np
from PIL import Image
D=sys.argv[1].rstrip('/')+'/';OUT=sys.argv[2]
def tight(im,pad=2):
    b=np.array(im)[...,3]>30;ys,xs=np.where(b)
    return im.crop((max(0,xs.min()-pad),max(0,ys.min()-pad),xs.max()+pad,ys.max()+pad)) if len(xs) else im
def fit(im,m):k=m/max(im.size);return im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS)
S=Image.open(D+'udalosti_sheet.png').convert('RGBA');c=S.width//4
cell=lambda i:S.crop(((i%4)*c,(i//4)*c,(i%4+1)*c,(i//4+1)*c))
items=[]
# tornádo: všechny snímky stejně velké (společný rámeček), ať neposkakuje
fr=[cell(i) for i in range(4)];bb=[np.where(np.array(f)[...,3]>30) for f in fr]
x0=min(b[1].min() for b in bb);x1=max(b[1].max() for b in bb);y0=min(b[0].min() for b in bb);y1=max(b[0].max() for b in bb)
for i,f in enumerate(fr):items.append((f'tornado{i}',fit(f.crop((x0-2,y0-2,x1+2,y1+2)),220)))
for i,(n,m) in enumerate([('sisk',64),('sisk2',64),('prask',150),('prask2',150),('mrak_slunce',150),('kapka',48),('cak',90),('klicek',90)]):
    items.append((n,fit(tight(cell(4+i)),m)))
for i,n in enumerate(['ik_storm','ik_cones','ik_quake','ik_rain']):items.append((n,fit(tight(cell(12+i)),96)))
items.append(('ik_gift',fit(tight(Image.open(D+'udalosti_ikona_hojnost.png').convert('RGBA')),96)))
W=1024;x=y=rh=0;pos=[]
for n,im in items:
    if x+im.width>W:x=0;y+=rh+2;rh=0
    pos.append((x,y));x+=im.width+2;rh=max(rh,im.height)
at=Image.new('RGBA',(W,y+rh));meta={}
for (n,im),(px,py) in zip(items,pos):at.paste(im,(px,py));meta[n]=[px,py,im.width,im.height]
at.save(OUT+'/udalosti.webp',quality=88,method=6);print(json.dumps(meta,separators=(',',':')))
