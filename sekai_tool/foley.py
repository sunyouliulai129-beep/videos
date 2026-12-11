import sys, numpy as np, wave, subprocess
sys.path.insert(0,'/home/claude')
from countries import *
rs = np.random.default_rng(7)
def env(n, a, d): t=np.arange(n)/SR; return (1-np.exp(-t/a))*np.exp(-t/d)
def bp(x, lo, hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x))
def clink(pitch=1.0, v=0.35):
    n=int(SR*0.5); t=np.arange(n)/SR; w=np.zeros(n)
    for f,a,d in [(2400,1,.12),(3870,.6,.08),(5310,.4,.05),(7020,.25,.03)]:
        w+=a*np.sin(2*np.pi*f*pitch*t+rs.random()*6)*np.exp(-t/d)
    w+=bp(rs.normal(size=n),3000,9000)*np.exp(-t/.004)*.5
    return w*v/np.abs(w).max()
def crunch(v=0.5, dur=0.18):
    n=int(SR*dur); w=np.zeros(n)
    for _ in range(40):
        i=rs.integers(0,n-400); g=rs.normal(size=300)*np.exp(-np.arange(300)/40)*rs.random(); w[i:i+300]+=g
    w=bp(w,800,7000)*np.exp(-np.arange(n)/SR/(dur*0.6)); return w*v/np.abs(w).max()
def chew(k=3):
    out=np.zeros(int(SR*0.32*k))
    for i in range(k): c=crunch(0.35,0.14); s=int(i*0.32*SR); out[s:s+len(c)]+=c
    return out
def slurp(v=0.45, dur=0.7):
    n=int(SR*dur); x=rs.normal(size=n); t=np.arange(n)/SR; out=np.zeros(n); hop=1024
    for s in range(0,n-hop,hop):
        fc=500+2500*(s/n); seg=bp(x[s:s+hop*2] if s+hop*2<=n else np.pad(x[s:],(0,s+hop*2-n)),fc*0.7,fc*1.4)
        out[s:s+hop*2]+=seg[:min(hop*2,n-s)]*np.hanning(hop*2)[:min(hop*2,n-s)]
    out*=np.sin(np.pi*t/dur)**0.7*(0.6+0.4*np.sin(2*np.pi*11*t)); return out*v/np.abs(out).max()
def scribble(v=0.3, dur=0.9):
    n=int(SR*dur); t=np.arange(n)/SR; x=bp(rs.normal(size=n),2500,9000)
    x*=(0.5+0.5*np.abs(np.sin(2*np.pi*4.5*t)))*np.sin(np.pi*t/dur); return x*v/np.abs(x).max()
def rustle(v=0.3, dur=0.5):
    n=int(SR*dur); x=bp(rs.normal(size=n),1500,8000)*(rs.random(n)>0.7)
    x=np.convolve(x,np.ones(20)/20,'same')*np.sin(np.pi*np.arange(n)/n); return x*v/np.abs(x).max()
def thud(v=0.6):
    n=int(SR*0.35); t=np.arange(n)/SR; w=np.sin(2*np.pi*(90+120*np.exp(-t/.02))*t)*np.exp(-t/.08)
    w+=bp(rs.normal(size=n),200,3000)*np.exp(-t/.01)*.4; return w*v/np.abs(w).max()
def tick(v=0.25):
    n=int(SR*0.06); t=np.arange(n)/SR; w=np.sin(2*np.pi*1800*t)*np.exp(-t/.008); return w*v
def scrape(v=0.3, dur=0.5):
    n=int(SR*dur); t=np.arange(n)/SR; w=np.sin(2*np.pi*(1400+300*np.sin(2*np.pi*3*t))*t)*0.3+bp(rs.normal(size=n),2000,6000)
    w*=np.sin(np.pi*t/dur); return w*v/np.abs(w).max()
def room(T):
    n=int(SR*T); x=np.cumsum(rs.normal(size=n)); x-=np.convolve(x,np.ones(2000)/2000,'same'); return x/np.abs(x).max()*0.02

def audio2(key, vdir):
    o=f'/home/claude/v2_{key}'; k=key+'_'
    V={n: wav_read(f'{vdir}/{n}.wav') for n in [k+'a',k+'b',k+'c',k+'d',k+'e0',k+'e1',k+'e2','end']}
    L=lambda n: len(V[n])/SR
    da=L(k+'a')+0.5; db=max(1.8,L(k+'b')+0.7); dc=L(k+'c')+1.0; dd=L(k+'d')+0.9; tok=L(k+'d')*0.45+0.25
    de=[L(f'{k}e{i}')+0.8 for i in range(3)]; df=L('end')+1.6
    A=0; B=da; Cc=B+db; D=Cc+dc; E=[D+dd, D+dd+de[0], D+dd+de[0]+de[1]]; Fs=E[2]+de[2]; T=Fs+df
    ev=[('ng',B+0.15),('pop',Cc+0.2),('ok',D+tok),('ok',Fs+0.2)]+[('swish',e) for e in E]
    make_audio(f'{o}/bgm.wav', T, ev, C[key]['no'])
    mix=wav_read(f'{o}/bgm.wav')*0.22; mix[:int(SR*Fs)]+=room(Fs)
    def put(w,at,g=1.0):
        i=int(at*SR); w=w[:len(mix)-i]; mix[i:i+len(w)]+=w*g
    for n,at in [(k+'a',0.25),(k+'b',B+0.35),(k+'c',Cc+0.3),(k+'d',D+0.25)]+[(f'{k}e{i}',E[i]+0.35) for i in range(3)]+[('end',Fs+0.3)]: put(V[n],at)
    put(clink(1.0),0.15); put(clink(1.15,0.25),0.5)
    if key=='thai':
        put(clink(0.9),da-0.9); put(chew(2),da-0.6); put(crunch(0.4),B+0.05)
        put(clink(1.2,0.3),D+0.2); put(scrape(0.2,0.4),D+0.35); put(chew(4),D+0.9); put(clink(1.1,0.25),D+2.2)
    if key=='usa':
        put(rustle(0.35),da-1.2); put(rustle(0.25),da-0.6); put(clink(0.7,0.2),Cc+0.1)
        put(scribble(0.35,1.1),D+0.3); put(tick(0.3),D+1.5); put(rustle(0.2),D+1.8)
    if key=='italy':
        put(scrape(0.3,0.7),da-1.0); put(clink(0.95,0.3),B+0.05)
        for j in range(5): put(clink(1.0+0.05*j,0.18),D+0.25+j*0.16)
        put(slurp(0.45,0.8),D+1.2); put(chew(2),D+2.1)
    for e in E: put(tick(0.2),e+0.3)
    put(thud(0.7),Fs+0.15)
    mix=np.clip(mix/np.abs(mix).max()*0.92,-1,1)
    with wave.open(f'{o}/a3.wav','wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
    names={'thai':'01_タイ','usa':'02_アメリカ','italy':'03_イタリア'}
    out=f'/mnt/user-data/outputs/せかいの食卓{names[key]}.mp4'
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'/home/claude/final2/{key}.mp4','-i',f'{o}/a3.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out],check=True)
if __name__=="__main__":
    for k in ["thai","usa","italy"]: audio2(k,"/mnt/user-data/uploads/youtube/sekai/voice")
