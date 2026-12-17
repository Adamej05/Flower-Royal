# Rozřeže Pepovu sadu dílů menu z Gemini (menu_dily.jpg, černé pozadí) na samostatné obrázky assets/menu/*.webp
# python3 nastroje/build_menu.py /cesta/menu_dily.jpg
import sys,numpy as np
from PIL import Image
src=sys.argv[1] if len(sys.argv)>1 else '/mnt/project-files/grafika/chibi/menu_dily.jpg'
im=Image.open(src).convert('RGB');a=np.array(im).astype(int)
# průhlednost: čistě černé pozadí pryč, plynulý přechod u okrajů
mx=a.max(2);al=np.clip((mx-14)*255/26,0,255).astype(np.uint8)
rgba=Image.fromarray(np.dstack([a.astype(np.uint8),al]),'RGBA')
P={ # název: (x0,y0,x1,y1) v pixelech zdroje 2048x2048
 'board':(317,49,1731,568),'card_g':(340,578,777,1116),'card_p':(816,587,1233,1109),'card_on':(1296,599,1684,1094),
 'arrow_l':(875,1128,1010,1263),'arrow_r':(1038,1128,1173,1263),
 'ab_ruze':(329,1286,534,1493),'ab_slunecnice':(565,1286,771,1491),'ab_masozravka':(803,1286,1008,1491),'ab_kaktus':(1040,1286,1245,1494),'ab_tulipan':(1277,1286,1486,1494),'ab_bodlak':(1514,1286,1719,1494),
 'btn_p':(209,1522,591,1660),'btn_p_dn':(621,1523,1002,1660),'btn_g':(1046,1523,1428,1660),'btn_g_dn':(1457,1522,1840,1660),
 'tog_on':(599,1692,828,1817),'tog_off':(857,1692,1086,1816),'minus':(1154,1686,1291,1823),'plus':(1314,1686,1449,1823),'field':(624,1848,1424,1985)}
for k,b in P.items():
  c=rgba.crop(b);bb=c.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox();c=c.crop(bb)
  if k=='board':c=c.resize((c.width//2,c.height//2),Image.LANCZOS)
  elif k.startswith(('card','btn','field')):c=c.resize((round(c.width*.6),round(c.height*.6)),Image.LANCZOS)
  else:c=c.resize((round(c.width*.5),round(c.height*.5)),Image.LANCZOS)
  c.save(f'assets/menu/{k}.webp',quality=90);print(k,c.size)
