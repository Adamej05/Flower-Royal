# Textury map (2026-12-17): z mapy_textury_sheet (5 sloupců: kopce, ostrovy, kanon, veze, jeskyne;
# řádek 1 textura země, řádek 2 horní okraj na černém pozadí) udělá assets/<soubor>.webp a vypíše MAP_ART.
# python3 build_mapy.py <list> <assets> [soubor] [id1,id2,...]   (zimní list: mapy_zima snih,snih2,snihkanon,snihveze,krystaly,zima)
import sys;from PIL import Image,ImageFilter;import numpy as np,json
src,out=sys.argv[1],sys.argv[2];NAME=sys.argv[3] if len(sys.argv)>3 else 'mapy'
im=Image.open(src).convert('RGB');a=np.array(im).astype(int);lum=a.max(2)
def runs(m,gap=8):
    idx=np.where(m)[0];o=[];s=p=idx[0]
    for i in idx[1:]:
        if i-p>gap:o.append((s,p+1));s=i
        p=i
    o.append((s,p+1));return o
rows=runs((lum>40).sum(1)>20);ids=sys.argv[4].split(',') if len(sys.argv)>4 else ['kopce','ostrovy','kanon','veze','jeskyne']
T=256;SW=512;tiles=[];strips=[];meta={}
(ty0,ty1),(ey0,ey1)=rows[0],rows[1]
for i,(x0,x1) in enumerate(runs((lum[ty0:ty1]>40).sum(0)>5)):
    t=im.crop((x0+3,ty0+3,x1-3,ty1-3)).resize((T,T),Image.LANCZOS);tiles.append(t)
for i,(x0,x1) in enumerate(runs((lum[ey0:ey1]>40).sum(0)>5)):
    c=im.crop((x0,ey0-30,x1,ey1+30));ca=np.array(c).astype(int)
    l=ca.max(2);al=np.clip((l-14)*10,0,255).astype(np.uint8)  # černé pozadí -> průhledné
    rgba=np.dstack([ca.astype(np.uint8),al]);s=Image.fromarray(rgba,'RGBA')
    ys,xs=np.where(al>60);s=s.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    k=SW/s.width;s=s.resize((SW,round(s.height*k)),Image.LANCZOS)
    # řádek povrchu = první řádek, kde je pás z 92 % plný (pod ním je hlína okraje)
    sa=np.array(s)[...,3]>200;full=np.where(sa.mean(1)>.92)[0];base=int(full[0]) if len(full) else s.height//2
    strips.append(s);meta[ids[i]]={'base':base,'im':NAME}
AW=max(T*5,SW);y=0;at=Image.new('RGBA',(SW*2,T*((len(tiles)+3)//4)+sum(s.height+2 for s in strips)))
for i,t in enumerate(tiles):
    x=(i%4)*T;yy=(i//4)*T;at.paste(t,(x,yy));meta[ids[i]]['tex']=[x,yy,T,T]
y=T*((len(tiles)+3)//4)
for i,s in enumerate(strips):at.paste(s,(0,y),s);meta[ids[i]]['top']=[0,y,s.width,s.height];y+=s.height+2
at=at.crop((0,0,max(T*4,SW),y));at.save(out+'/'+NAME+'.webp',quality=90,method=6);print(json.dumps(meta,separators=(',',':')))
