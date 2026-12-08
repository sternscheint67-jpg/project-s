import sys, math, os, numpy as np
from PIL import Image, ImageDraw
D=sys.argv[1]; OUT='frames'; os.makedirs(OUT,exist_ok=True)
W,H,FPS,DUR=1920,1080,30,2.0
plate=Image.open(D+'/plate.png').convert('RGBA')
icon=Image.open('icon.png'); ix,iy=map(int,open('icon.txt').read().split())
icx,icy=ix+icon.width/2, iy+icon.height/2
chars=[]
for i,l in enumerate(open('chars.txt').read().split('\n')):
    if not l.strip(): continue
    x,y=map(int,l.split()); chars.append((Image.open(f'ch{i}.png'),x,y))
BLUE=(169,214,242,255)
def clamp(v): return max(0.0,min(1.0,v))
def easeOutCubic(p): return 1-(1-p)**3
def easeInCubic(p): return p**3
def backOut(p,s=2.2): p-=1; return p*p*((s+1)*p+s)+1
def paste_scaled(canvas,img,cx,cy,sc,rot=0,alpha=1.0):
    if sc<=0.01 or alpha<=0: return
    im=img
    if alpha<1:
        a=np.asarray(im).copy(); a[...,3]=(a[...,3]*alpha).astype(np.uint8); im=Image.fromarray(a,'RGBA')
    w,h=max(1,int(im.width*sc)),max(1,int(im.height*sc))
    im=im.resize((w,h),Image.LANCZOS)
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    canvas.alpha_composite(im,(int(round(cx-im.width/2)),int(round(cy-im.height/2))))
def iris(canvas,r):
    # show canvas inside circle radius r, blue outside
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).ellipse((W/2-r,H/2-r,W/2+r,H/2+r),fill=255)
    bg=Image.new('RGBA',(W,H),BLUE); bg.paste(canvas,(0,0),m); return bg
RMAX=math.hypot(W/2,H/2)+10
N=int(FPS*DUR)
for f in range(N):
    t=f/FPS
    c=plate.copy()
    # icon pop
    p=clamp((t-0.12)/0.45)
    sc=backOut(p) if p>0 else 0
    rot=(1-easeOutCubic(p))*-14
    pulse=1+0.035*math.sin(math.pi*clamp((t-1.05)/0.35))
    paste_scaled(c,icon,icx,icy,sc*pulse,rot)
    # chars
    for i,(im,x,y) in enumerate(chars):
        q=clamp((t-0.42-i*0.045)/0.34)
        if q<=0: continue
        dy=(1-backOut(q,1.8))*-70
        s=0.6+0.4*backOut(q,1.8)
        paste_scaled(c,im,x+im.width/2,y+im.height/2+dy,s,0,clamp(q*2.5))
    # iris in / out
    if t<0.34: c=iris(c,RMAX*easeOutCubic(clamp(t/0.34)))
    elif t>1.72: c=iris(c,RMAX*(1-easeInCubic(clamp((t-1.72)/0.28))))
    c.convert('RGB').save(f'{OUT}/f{f:03d}.png')
print('frames',N)
