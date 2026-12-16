# Rozřeže sprite sheety postav na snímky a složí atlasy pro hru (assets/postavy). Meta z meta.json vlož do CHAR_META v index.html.
from PIL import Image
import numpy as np, json, os, shutil
import sys
# Zdrojové sprite sheety (přejmenované), složka se dá změnit parametrem: python3 build_atlas.py <složka> <výstup>
D=(sys.argv[1] if len(sys.argv)>1 else 'grafika/postavy').rstrip('/')+'/'
ACTS={'klid':'klid_4snimky','chuze':'chuze_6snimku','mireni':'mireni_3snimky','zasah':'zasah_3snimky','smrt':'smrt_5snimku','skok':'skok_3snimky'}
SRC={c:{k:D+f'{c}_{v}.png' for k,v in ACTS.items()} for c in ['ruze','slunecnice']}
import sys

C18=D+'kaktus_sprite_sheet_C_pouzity.png'
BANDS=[('klid',0,184),('chuze',184,362),('mireni',362,528),('zasah',528,698),('smrt',698,848),('skok',848,1024)]
import seg
def frames_strip(path):
    im=Image.open(path).convert('RGBA');w,h=im.size;n=round(w/h)
    return [im.crop((i*w//n,0,(i+1)*w//n,h)) for i in range(n)]
def frames_grid(path):
    im=Image.open(path).convert('RGBA');a=np.array(im)[...,3]>40;out={}
    for k,y0,y1 in BANDS:
        cols=seg.runs(a[y0:y1].any(0),14)
        out[k]=[im.crop((int(x0)-4,y0,int(x1)+4,y1)) for x0,x1 in cols]
    return out
def tight(im):
    a=np.array(im)[...,3];ys,xs=np.where(a>40)
    if not len(xs):return None
    x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    # anchor x = centroid of lowest 25% (feet) blended with total centroid
    cx=xs.mean()
    return im.crop((x0,y0,x1,y1)),cx-x0
CH={}
for c,d in SRC.items():CH[c]={k:frames_strip(f) for k,f in d.items()}
CH['kaktus']=frames_grid(C18)
TARGET={'ruze':72,'slunecnice':72,'kaktus':54}  # výška postavy ve hře (px), klidový snímek
RES=2  # uložit v 2x rozlišení
OUT=sys.argv[2] if len(sys.argv)>2 else 'assets/postavy'
os.makedirs(OUT,exist_ok=True)
meta={}
for c,acts in CH.items():
    fr=[];order=[]
    for k,lst in acts.items():
        hs=[tight(im)[0].height for im in lst];ref=hs[0] if k=='smrt' else max(hs)
        if k=='klid':ref=sum(hs)/len(hs)
        s=TARGET[c]*RES/ref
        for i,im in enumerate(lst):
            tt=tight(im)
            if not tt:continue
            t,cx=tt;w2=max(1,round(t.width*s));h2=max(1,round(t.height*s))
            fr.append((k,i,t.resize((w2,h2),Image.LANCZOS),cx*s))
    # shelf pack, width 1024
    W=1024;x=y=rowh=0;pos=[]
    for k,i,im,ax in fr:
        if x+im.width>W:x=0;y+=rowh+2;rowh=0
        pos.append((x,y));x+=im.width+2;rowh=max(rowh,im.height)
    H=y+rowh;atlas=Image.new('RGBA',(W,H))
    m={}
    for (k,i,im,ax),(px,py) in zip(fr,pos):
        atlas.paste(im,(px,py));m.setdefault(k,[]).append([px,py,im.width,im.height,round(ax),im.height])
    atlas.save(f'{OUT}/{c}.webp',quality=88,method=6)
    meta[c]=m;print(c,atlas.size,os.path.getsize(f'{OUT}/{c}.webp'),{k:len(v) for k,v in m.items()})
json.dump({'res':RES,'chars':meta},open(OUT+'/meta.json','w'),separators=(',',':'))
# portréty (hlava z klidového snímku)
for c,acts in CH.items():
    t,cx=tight(acts['klid'][0]);w,h=t.size
    side=int(w*1.02)
    side=min(side,h)
    x0=int(max(0,min(w-side,cx-side/2)));y0=0
    p=t.crop((x0,y0,x0+side,y0+side)).resize((96,96),Image.LANCZOS);p.save(f'{OUT}/{c}_portret.webp',quality=90)
