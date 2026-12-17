# Chibi postavy (2026-12-17): rozřeže sprite sheety 6 řádků (klid 4, chůze 6, míření 3, zásah 3, smrt 6, skok 3)
# a složí atlasy + portréty do assets/postavy. Použití:
#   python3 build_chibi.py <složka se zdroji> <výstup assets/postavy>
# Zdroje: <postava>_sheet_chibi.png a <postava>_portret_chibi.png (ruze, slunecnice, masozravka, tulipan, bodlak) + kaktus_sprite_sheet_C_pouzity.png
# Vypíše JSON pro CHAR_META do meta.json.
import sys,os,json
from PIL import Image
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import seg
D=sys.argv[1].rstrip('/')+'/';OUT=sys.argv[2];os.makedirs(OUT,exist_ok=True)
ACTS=['klid','chuze','mireni','zasah','smrt','skok'];COUNT=[4,6,3,3,6,3]
def bands(im,n=6):
    a=np.array(im)[...,3]>40;H=a.shape[0];prof=a.sum(1);cuts=[0]
    for k in range(1,n):
        c=int(k*H/n);w=int(H/n*.3);cuts.append(c-w+int(np.argmin(prof[c-w:c+w])))
    cuts.append(H);out=[]
    for r,(y0,y1) in enumerate(zip(cuts,cuts[1:])):
        for gap in (12,8,5,3,2):
            cols=[c for c in seg.runs(a[y0:y1].any(0),gap) if c[1]-c[0]>12]
            if len(cols)>=COUNT[r]:break
        # víc kousků než snímků = odletující lístky; spoj nejmenší se sousedem
        while len(cols)>COUNT[r]:
            i=min(range(len(cols)),key=lambda j:cols[j][1]-cols[j][0])
            if i==0:cols[0:2]=[(cols[0][0],cols[1][1])]
            elif i==len(cols)-1 or (cols[i][0]-cols[i-1][1])<(cols[i+1][0]-cols[i][1]):cols[i-1:i+1]=[(cols[i-1][0],cols[i][1])]
            else:cols[i:i+2]=[(cols[i][0],cols[i+1][1])]
        out.append([im.crop((x0-3,y0,x1+3,y1)) for x0,x1 in cols])
    return dict(zip(ACTS,out))
KBANDS=[('klid',0,184),('chuze',184,362),('mireni',362,528),('zasah',528,698),('smrt',698,848),('skok',848,1024)]
def kaktus(path):
    im=Image.open(path).convert('RGBA');a=np.array(im)[...,3]>40;out={}
    for k,y0,y1 in KBANDS:out[k]=[im.crop((int(x0)-4,y0,int(x1)+4,y1)) for x0,x1 in seg.runs(a[y0:y1].any(0),14)]
    return out
def tight(im):
    a=np.array(im)[...,3];ys,xs=np.where(a>40)
    if not len(xs):return None
    x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    # kotva x = střed nohou (spodních 15 % postavy)
    fy=ys>=y1-(y1-y0)*.15;cx=xs[fy].mean() if fy.any() else xs.mean()
    return im.crop((x0,y0,x1,y1)),cx-x0
CH={c:bands(Image.open(D+c+'_sheet_chibi.png').convert('RGBA')) for c in ['ruze','slunecnice','masozravka','tulipan','bodlak']}
CH['kaktus']=kaktus(D+'kaktus_sprite_sheet_C_pouzity.png')
TARGET={'ruze':60,'slunecnice':60,'masozravka':58,'kaktus':56,'tulipan':58,'bodlak':58};RES=2
meta={}
for c,acts in CH.items():
    fr=[]
    for k,lst in acts.items():
        ts=[tight(im) for im in lst];ts=[t for t in ts if t]
        hs=[t[0].height for t in ts];ref=hs[0] if k=='smrt' else sum(hs)/len(hs) if k=='klid' else max(hs)
        s=TARGET[c]*RES/ref
        if k in('smrt','zasah','skok','mireni','chuze'):s=TARGET[c]*RES/(sum(h for h in [t[0].height for t in [tight(i) for i in acts['klid']]])/len(acts['klid']))
        for i,(t,cx) in enumerate(ts):
            w2=max(1,round(t.width*s));h2=max(1,round(t.height*s));fr.append((k,i,t.resize((w2,h2),Image.LANCZOS),cx*s))
    W=1024;x=y=rowh=0;pos=[]
    for k,i,im,ax in fr:
        if x+im.width>W:x=0;y+=rowh+2;rowh=0
        pos.append((x,y));x+=im.width+2;rowh=max(rowh,im.height)
    atlas=Image.new('RGBA',(W,y+rowh));m={}
    for (k,i,im,ax),(px,py) in zip(fr,pos):atlas.paste(im,(px,py));m.setdefault(k,[]).append([px,py,im.width,im.height,round(ax),im.height])
    atlas.save(f'{OUT}/{c}.webp',quality=88,method=6);meta[c]=m
    print(c,atlas.size,os.path.getsize(f'{OUT}/{c}.webp'),{k:len(v) for k,v in m.items()})
json.dump({'res':RES,'chars':meta},open(OUT+'/meta.json','w'),separators=(',',':'))
# portréty: hlava z portrétového obrázku (čtverec nahoře)
for c in ['ruze','slunecnice','masozravka','tulipan','bodlak']:
    t,cx=tight(Image.open(D+c+'_portret_chibi.png').convert('RGBA'));w,h=t.size;side=min(w,int(h*.68))
    x0=int(max(0,min(w-side,w/2-side/2)));t.crop((x0,0,x0+side,side)).resize((96,96),Image.LANCZOS).save(f'{OUT}/{c}_portret.webp',quality=90)
