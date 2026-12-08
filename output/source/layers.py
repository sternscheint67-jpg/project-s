import sys, numpy as np
from PIL import Image
D=sys.argv[1]
full=np.asarray(Image.open(D+'/full.png').convert('RGB')).astype(float)
plate=np.asarray(Image.open(D+'/plate.png').convert('RGB')).astype(float)
H,W,_=full.shape
diff=np.abs(full-plate).max(axis=2)
# icon: find circle bbox from diff in central region
ys,xs=np.nonzero(diff[0:800, 500:1420]>40); 
print('icon bbox', xs.min()+500, xs.max()+500, ys.min(), ys.max())
cx=(xs.min()+xs.max())/2+500; cy=(ys.min()+ys.max())/2; r=max(xs.max()-xs.min(), ys.max()-ys.min())/2
print(cx,cy,r)
yy,xx=np.mgrid[0:H,0:W]
d=np.sqrt((xx-cx)**2+(yy-cy)**2)
core=np.clip((r-2-d)/1.5,0,1)
soft=np.clip(diff/50,0,1)*(d<r+14)
a=np.maximum(core,soft)
x0,x1,y0,y1=int(cx-r-16),int(cx+r+16),int(cy-r-16),int(cy+r+16)
def cut(a,x0,x1,y0,y1,name):
    aa=a[y0:y1,x0:x1,None]; f=full[y0:y1,x0:x1]; p=plate[y0:y1,x0:x1]
    c=np.where(aa>0.02,(f-(1-aa)*p)/np.maximum(aa,1e-3),f)
    rgba=np.dstack([np.clip(c,0,255),aa[...,0]*255]).astype(np.uint8)
    Image.fromarray(rgba,'RGBA').save(name)
cut(a,x0,x1,y0,y1,'icon.png'); open('icon.txt','w').write(f'{x0} {y0}\n')
# text
brown=np.array([0x6f,0x41,0x27],float)
ty0,ty1=790,1030
reg=diff[ty0:ty1]
ys,xs=np.nonzero(reg>30); print('text bbox',xs.min(),xs.max(),ys.min()+ty0,ys.max()+ty0)
den=np.abs(plate-brown).max(axis=2)
ta=np.clip(np.abs(full-plate).max(axis=2)/np.maximum(den,1),0,1)
ta[:ty0]=0; ta[ty1:]=0
# split chars via column gaps
col=(ta[ty0:ty1]>0.15).sum(axis=0)
xsr=np.nonzero(col)[0]; tx0,tx1=xsr.min(),xsr.max()
segs=[];inside=False
for x in range(tx0,tx1+2):
    on=col[x]>0
    if on and not inside: s=x; inside=True
    if not on and inside: segs.append([s,x]); inside=False
# merge segments separated by small gaps (<12px)
m=[segs[0]]
for s in segs[1:]:
    if s[0]-m[-1][1]<14: m[-1][1]=s[1]
    else: m.append(s)
print(len(m),m)
with open('chars.txt','w') as fo:
  for i,(s,e) in enumerate(m):
    cut(ta,s-6,e+6,ty0,ty1,f'ch{i}.png'); fo.write(f'{s-6} {ty0}\n')
