import sys, numpy as np
from PIL import Image
D=sys.argv[1]
full=np.asarray(Image.open(D+'/full.png').convert('RGB')).astype(float)
plate=np.asarray(Image.open(D+'/plate.png').convert('RGB')).astype(float)
brown=np.array([0x6f,0x41,0x27],float)
ty0,ty1=815,1030
den=np.abs(plate-brown).max(axis=2)
ta=np.clip(np.abs(full-plate).max(axis=2)/np.maximum(den,1),0,1); ta[:ty0]=0; ta[ty1:]=0
col=(ta[ty0:ty1]>0.15).sum(axis=0)
bounds=[372,493,612,725]
# split 733..1288 into 4 at min columns
s,e=733,1288; w=(e-s)/4
for k in (1,2,3):
    c=int(s+w*k); lo,hi=c-30,c+30
    bounds.append(lo+int(np.argmin(col[lo:hi])))
bounds+= [1294,1408,1520]
print(bounds, [col[b] for b in bounds])
def cut(x0,x1,name):
    aa=ta[ty0:ty1,x0:x1,None]; f=full[ty0:ty1,x0:x1]; p=plate[ty0:ty1,x0:x1]
    c=np.where(aa>0.02,(f-(1-aa)*p)/np.maximum(aa,1e-3),f)
    Image.fromarray(np.dstack([np.clip(c,0,255),aa[...,0]*255]).astype(np.uint8),'RGBA').save(name)
import os
for f in os.listdir('.'):
    if f.startswith('ch') and f.endswith('.png'): os.remove(f)
with open('chars.txt','w') as fo:
  for i in range(len(bounds)-1):
    cut(bounds[i],bounds[i+1],f'ch{i}.png'); fo.write(f'{bounds[i]} {ty0}\n')
