# Ikony zbraní a jedovatý mrak (2026-12-17) z Pepových listů z Gemini (černé pozadí).
#   python3 build_ikony.py <ikony_sheet.jpg> <mrak_sheet.jpg> <assets>
# ikony: mřížka 4x4 (trn, semínková bomba, kořen, kyselý déšť / včela, dýně, výbuch, konvička /
#        mšice, mrak s deštěm, sekačka, kaktus / šlahoun, jedovatý mrak, pytel se semínky, zámek)
# mrak: 2 řady x 4 snímky (4 nástup, 4 mizení) -> assets/mrak.webp + JSON pro MRAK_META
import sys,json,numpy as np
from PIL import Image
def alpha(im):  # černé pozadí -> průhlednost (měkký přechod podle jasu)
    a=np.array(im.convert('RGB')).astype(float);l=a.max(2)
    al=np.clip((l-14)/40,0,1)*255
    return Image.fromarray(np.dstack([a,al]).astype('uint8'),'RGBA')
def tight(im,pad=4):
    b=np.array(im)[...,3]>30;ys,xs=np.where(b)
    if not len(xs):return im
    return im.crop((max(0,xs.min()-pad),max(0,ys.min()-pad),xs.max()+pad,ys.max()+pad))
ik,mr,OUT=sys.argv[1:4]
S=Image.open(ik);c=S.width//4
NAMES=['trn','semena','koren','kysely','vcela','dyne','vybuch','konev','msice','dest','sekacka','kaktus','sahoun','jed','pytel','zamek']
for i,n in enumerate(NAMES):
    t=tight(alpha(S.crop(((i%4)*c,(i//4)*c,(i%4+1)*c,(i//4+1)*c))));s=max(t.size)
    sq=Image.new('RGBA',(s,s));sq.paste(t,((s-t.width)//2,(s-t.height)//2));sq.resize((128,128),Image.LANCZOS).save(f'{OUT}/ikony/{n}.webp',quality=90)
M=Image.open(mr);cw=M.width//4;rh=M.height//2;fr=[]
for r in range(2):
    for k in range(4):fr.append(tight(alpha(M.crop((k*cw,r*rh,(k+1)*cw,(r+1)*rh)))))
sc=300/max(f.width for f in fr);fr=[f.resize((max(1,round(f.width*sc)),max(1,round(f.height*sc))),Image.LANCZOS) for f in fr]
W=sum(f.width+2 for f in fr);H=max(f.height for f in fr);at=Image.new('RGBA',(W,H));x=0;meta=[]
for f in fr:at.paste(f,(x,H-f.height));meta.append([x,H-f.height,f.width,f.height]);x+=f.width+2
at.save(f'{OUT}/mrak.webp',quality=88);print(json.dumps(meta,separators=(',',':')))
