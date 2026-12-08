import numpy as np, wave
SR=48000; DUR=2.0; N=int(SR*DUR)
out=np.zeros(N); rng=np.random.default_rng(7)
def add(sig,t,g=1.0):
    i=int(t*SR); sig=sig[:max(0,N-i)]; out[i:i+len(sig)]+=sig*g
def env(n,a,d):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def whoosh(dur,up=True):
    n=int(dur*SR); x=rng.standard_normal(n); t=np.arange(n)/SR
    # simple moving bandpass via one-pole filters with sweeping cutoff
    fc=np.linspace(400,3500,n) if up else np.linspace(3500,400,n)
    y=np.zeros(n); lp=0; hp_prev=0; lp2=0
    for k in range(n):
        a=np.exp(-2*np.pi*fc[k]/SR); lp=(1-a)*x[k]+a*lp
        a2=np.exp(-2*np.pi*fc[k]*0.4/SR); lp2=(1-a2)*x[k]+a2*lp2
        y[k]=lp-lp2
    shape=np.sin(np.pi*np.clip(t/dur,0,1))**1.5
    return y*shape/np.max(np.abs(y))
def pop(f0=520,f1=180,dur=0.16):
    n=int(dur*SR); t=np.arange(n)/SR
    f=f1+(f0-f1)*np.exp(-t/0.02); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*env(n,0.002,0.045)
def pluck(f,dur=0.22):
    n=int(dur*SR); t=np.arange(n)/SR
    s=np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2*f*t)+0.12*np.sin(2*np.pi*3.01*f*t)
    return s*env(n,0.002,0.06)
def chime(f,dur=0.7):
    n=int(dur*SR); t=np.arange(n)/SR
    s=np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/0.08)+0.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/0.04)
    return s*env(n,0.003,0.22)
add(whoosh(0.38,True),0.0,0.35)
add(pop(),0.22,0.9)                       # icon pop (peak of back-out)
notes=[523.25,587.33,659.25,783.99,880.0,1046.5,1174.66,1318.5,1567.98]  # pentatonic up
for i,f in enumerate(notes): add(pluck(f),0.50+i*0.045,0.32)
add(chime(1567.98),1.08,0.30); add(chime(2093.0),1.14,0.22)  # sparkle on pulse
add(whoosh(0.32,False),1.70,0.32)
out=np.tanh(out*1.1); out*=0.70/np.max(np.abs(out))
fade=int(0.01*SR); out[-fade:]*=np.linspace(1,0,fade)
st=np.stack([out,out],1); pcm=(st*32767).astype('<i2')
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print('ok')
