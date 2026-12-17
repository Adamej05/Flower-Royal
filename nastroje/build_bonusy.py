# Bonusová semínka (2026-12-17): z bonusy_sheet.png (mřížka 4x4) udělá assets/bonusy.webp + vypíše BONUS_META.
# Řádky 1-2: semínka hp, heal, dmg, shield, armor, move, unlock, pumpkin; řádek 3: chmýří (3 náklony + chmýřík); řádek 4: záblesk 4 snímky.
import sys;from PIL import Image;import numpy as np,json
src,out=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGBA');W,H=im.size;cw,ch=W//4,H//4
names=['hp','heal','dmg','shield','armor','move','unlock','pumpkin','para0','para1','para2','fluff','fx0','fx1','fx2','fx3']
size={'seed':72,'para':110,'fluff':40,'fx':120}  # cílová výška (2x rozlišení)
fr=[]
for i,n in enumerate(names):
    c=im.crop(((i%4)*cw,(i//4)*ch,(i%4+1)*cw,(i//4+1)*ch));a=np.array(c)[...,3];ys,xs=np.where(a>30)
    t=c.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    k='para' if n.startswith('para') else 'fx' if n.startswith('fx') else 'fluff' if n=='fluff' else 'seed'
    s=size[k]/(t.height if k!='fx' else max(t.size));fr.append((n,t.resize((max(1,round(t.width*s)),max(1,round(t.height*s))),Image.LANCZOS)))
x=y=rh=0;pos=[];AW=512
for n,t in fr:
    if x+t.width>AW:x=0;y+=rh+2;rh=0
    pos.append((x,y));x+=t.width+2;rh=max(rh,t.height)
at=Image.new('RGBA',(AW,y+rh));meta={}
for (n,t),(px,py) in zip(fr,pos):at.paste(t,(px,py));meta[n]=[px,py,t.width,t.height]
at.save(out+'/bonusy.webp',quality=90,method=6);print(json.dumps(meta,separators=(',',':')))
