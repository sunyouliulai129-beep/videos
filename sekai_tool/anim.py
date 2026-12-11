import sys, math, subprocess, os
sys.path.insert(0,'/home/claude')
from countries import *
from foley import wav_read
def motion(key, shot, t, dur):
    """returns dx, dy, angle(deg), pivot(x,y)"""
    sn=math.sin
    if shot=='a':
        e=ease(t/0.6)
        if key=='thai':   # stab rice, then carry the bite to the mouth (toward camera)
            tip=(430,1280); u=t/dur
            def lerp(a,b,k): return a+(b-a)*k
            if u<0.3:   k=ease(u/0.3); x,y,sc=lerp(430,430,k),lerp(1250,1490,k),1.0
            elif u<0.45: j=math.sin((u-0.3)/0.15*math.pi); x,y,sc=430,1490+25*j,1.0
            elif u<0.7: k=ease((u-0.45)/0.25); x,y,sc=lerp(430,520,k),lerp(1490,1150,k),lerp(1,1.3,k)
            else:       k=ease((u-0.7)/0.3); x,y,sc=lerp(520,560,k),lerp(1150,1650,k),lerp(1.3,2.4,k)
            return (x-tip[0], y-tip[1], 0, tip, sc)
        if key=='usa':    # hand puts cash, pulls back
            back=ease(max(0,t-dur*0.6)/0.5)
            return (180*(1-e)-150*back, 10*sn(t*6), 0, (180,1500))
        return (0, 220*(1-e)+10*sn(t*8), 4*sn(t*6), (550,1700))   # italy: knife sawing
    if shot=='b' and key=='thai':
        k=max(0,1-t/0.4); tip=(470,1180)
        return (560-tip[0]+18*k*sn(t*70), 1650-tip[1]+12*k*sn(t*55), 0, tip, 2.4)
    if shot=='b':
        k=max(0,1-t/0.4); return (18*k*sn(t*70), -30*ease(t/0.15)+12*k*sn(t*55), 0, (540,1600))
    if shot=='c':    # local's arm wags / points
        return (14*sn(t*7), 8*sn(t*14), 5*sn(t*7), (1150,1100))
    if shot=='d':
        if key=='thai':   # fork pushes rice onto spoon, repeated
            p=(t*1.8)%1; push=sn(p*math.pi)
            return (90*push-20, -25*push, 4*push, (150,1960))
        if key=='usa':    # writing zigzag
            w=min(1,t/0.4); return (w*(30*sn(t*22)+ -60*(t/dur)), w*(8*sn(t*44)), 2*sn(t*22), (1150,1950))
        r=22; return (r*math.cos(t*9), r*sn(t*9)*0.6, 6*sn(t*9), (980,1960))   # italy twirl
def comp(bg, hl, M_bg, hm):
    dx,dy,ang,piv=hm[:4]; scl=hm[4] if len(hm)>4 else 1.0
    R=cv2.getRotationMatrix2D(piv, ang, scl); R[0,2]+=dx; R[1,2]+=dy
    h=cv2.warpAffine(hl, R, (W,H), flags=cv2.INTER_LINEAR, borderValue=(0,0,0,0))
    h=cv2.warpAffine(h, M_bg, (W,H), borderValue=(0,0,0,0))
    b=cv2.warpAffine(bg, M_bg, (W,H), borderMode=cv2.BORDER_REPLICATE)
    a=h[:,:,3:4].astype(np.uint16)
    return ((b.astype(np.uint16)*(255-a)+h[:,:,:3].astype(np.uint16)*a)//255).astype(np.uint8)
def shot2(path, key, shot, bgim, hlim, dur, ovs, drift=0.04, shake_at=None):
    p=enc_open(path+'.tmp.mp4'); n=int(round(dur*FPS))
    bg=np.array(bgim.convert('RGB'))[:,:,::-1].copy()
    hl=np.array(hlim)[:,:,[2,1,0,3]].copy()
    hf=hlim.copy(); dd=ImageDraw.Draw(hf)
    tx,ty=(470,1180) if shot=='b' else (430,1280)
    poly(dd,ell_pts(tx+8,ty-12,46,34),(140,80,40),6); dd.ellipse([tx-20,ty-40,tx+10,ty-20],fill=(255,252,240)); dd.ellipse([tx+14,ty-10,tx+40,ty+8],fill=(255,252,240))
    dd.line([(tx-10,ty-30),(tx+30,ty-20)],fill=(60,140,60),width=8)
    hl_food=np.array(hf)[:,:,[2,1,0,3]].copy()
    for i in range(n):
        t=i/FPS; s=1+drift*(i/n); dx=dy=0
        if shake_at is not None and 0<=t-shake_at<0.3:
            k=1-(t-shake_at)/0.3; dx,dy=14*k*math.sin(t*90),10*k*math.cos(t*77)
        M=np.float32([[s,0,W/2*(1-s)+dx],[0,s,H*0.45*(1-s)+dy]])
        use=hl
        if key=='thai' and (shot=='b' or (shot=='a' and t/dur>0.38)): use=hl_food
        fr=comp(bg,use,M,motion(key,shot,t,dur))
        act=[o for o in ovs if o[3]<=t<o[4]]
        if act:
            pim=Image.fromarray(fr[:,:,::-1]).convert('RGBA')
            for img,cx,cy,ti,to in act: paste_scaled(pim,img,cx,cy,pop((t-ti)/0.35)*ease((t-ti)/0.18))
            fr=np.array(pim.convert('RGB'))[:,:,::-1]
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
    p.stdin.close(); assert p.wait()==0; os.replace(path+'.tmp.mp4',path)

def redo(key, vdir, only=None):
    c=C[key]; o=f'/home/claude/v2_{key}'; k=key+'_'
    V={n: wav_read(f'{vdir}/{n}.wav') for n in [k+'a',k+'b',k+'c',k+'d']}
    L=lambda n: len(V[n])/SR
    sc={s: c['scene'](s) for s in ('start','ng','talk','ok')}
    ng,ok=stamp('それ、NG！',(210,30,40),8),stamp('正解！',(40,150,70),-6)
    bub=bubble(c['bubble'][0],c['bubble'][1],c['bubfont']); pv=pov_tag(c['pov'])
    subs=lambda n,t0,y:[(caption(s),W/2,y,a,b) for s,a,b in chunks(LINES[n][1],L(n),t0)]
    da=L(k+'a')+0.5; db=max(1.8,L(k+'b')+0.7); dc=L(k+'c')+1.0; dd=L(k+'d')+0.9; tok=L(k+'d')*0.45+0.25
    jobs={'a':(sc['start'],da,[(pv,W/2,190,0.05,99)]+subs(k+'a',0.25,1120),{}),
          'b':(sc['ng'],db,[(pv,W/2,190,0,99),(ng,W/2,1000,0.15,99)],{'shake_at':0.15}),
          'c':(sc['talk'],dc,[(bub,W/2,1100,0.2,99)],{'drift':0.06}),
          'd':(sc['ok'],dd,subs(k+'d',0.25,1350)+[(ok,W/2,900,tok,99)],{})}
    for sh,(im,dur,ovs,kw) in jobs.items():
        if only and sh not in only: continue
        shot2(f'{o}/{sh}.mp4',key,sh,im[0],im[1],dur,ovs,**kw)
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-i',f'{o}/list.txt','-i',f'{o}/a3.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',f'/home/claude/final3_{key}.mp4'],check=True)
if __name__=='__main__':
    redo(sys.argv[1],'/mnt/user-data/uploads/youtube/sekai/voice')
