from PIL import Image
import numpy as np,sys
def runs(mask,mingap):
    idx=np.where(mask)[0];out=[]
    if not len(idx):return out
    s=p=idx[0]
    for i in idx[1:]:
        if i-p>mingap:out.append((s,p+1));s=i
        p=i
    out.append((s,p+1));return out
def grid(path,rowgap=10,colgap=14,minw=30):
    a=np.array(Image.open(path).convert('RGBA'))[...,3]>40
    rows=[r for r in runs(a.any(1),rowgap) if r[1]-r[0]>20]
    res=[]
    for (y0,y1) in rows:
        cols=runs(a[y0:y1].any(0),colgap)
        # merge tiny bits into neighbour
        m=[]
        for c in cols:
            if m and (c[1]-c[0]<minw or m[-1][1]-m[-1][0]<minw):m[-1]=(m[-1][0],c[1])
            else:m.append(c)
        res.append([(x0,y0,x1,y1) for x0,x1 in m])
    return res
if __name__=='__main__':
    for r in grid(sys.argv[1]):print(len(r),r)
