import sys, os, math, random, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BLK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
THAI = '/usr/share/fonts/opentype/tlwg/Loma-Bold.otf'
INK = (40, 32, 30)
def F(sz, f=BLK): return ImageFont.truetype(f, sz, index=0) if f.endswith('ttc') else ImageFont.truetype(f, sz)

rng = random.Random(3)
def wob(pts, a=3):
    return [(x + rng.uniform(-a, a), y + rng.uniform(-a, a)) for x, y in pts]
def ell_pts(cx, cy, rx, ry, n=40):
    return [(cx + rx*math.cos(t), cy + ry*math.sin(t)) for t in [i*2*math.pi/n for i in range(n)]]
def poly(d, pts, fill, w=7, a=3):
    p = wob(pts, a); d.polygon(p, fill=fill); d.line(p + [p[0]], fill=INK, width=w, joint='curve')
def ell(d, cx, cy, rx, ry, fill, w=7): poly(d, ell_pts(cx, cy, rx, ry), fill, w, 2)
def rect(d, x0, y0, x1, y1, fill, w=7): poly(d, [(x0,y0),(x1,y0),(x1,y1),(x0,y1)], fill, w, 3)

def text_c(d, xy, s, font, fill=INK, stroke=0, sf=None, anchor='mm', spacing=10):
    d.multiline_text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf, align='center', spacing=spacing)

# ---------- characters ----------
def person(d, cx, top, skin, hair, shirt, apron=None, face='smile', glasses=True, scale=1.0, hairstyle='bun'):
    s = scale
    # body
    poly(d, [(cx-190*s, top+700*s), (cx-150*s, top+330*s), (cx+150*s, top+330*s), (cx+190*s, top+700*s)], shirt)
    if apron: poly(d, [(cx-130*s, top+700*s), (cx-110*s, top+470*s), (cx+110*s, top+470*s), (cx+130*s, top+700*s)], apron)
    ell(d, cx, top+190*s, 165*s, 185*s, skin)  # head
    if hairstyle == 'bun':
        ell(d, cx, top+20*s, 150*s, 75*s, hair); ell(d, cx, top-50*s, 75*s, 55*s, hair)
    elif hairstyle == 'short':
        poly(d, [(cx-165*s, top+170*s), (cx-150*s, top+30*s), (cx, top-20*s), (cx+150*s, top+30*s), (cx+165*s, top+170*s), (cx+110*s, top+80*s), (cx-110*s, top+80*s)], hair)
    elif hairstyle == 'curly':
        for i in range(-3, 4):
            ell(d, cx+i*45*s, top+30*s - (abs(i) < 3)*15*s, 50*s, 50*s, hair)
    # cheeks
    d.ellipse([cx-125*s, top+230*s, cx-75*s, top+265*s], fill=(240, 150, 150))
    d.ellipse([cx+75*s, top+230*s, cx+125*s, top+265*s], fill=(240, 150, 150))
    ey = top+175*s
    for ex in (cx-62*s, cx+62*s):
        if face in ('smile', 'shock', 'angry', 'worried'):
            r = 30*s if face == 'shock' else 22*s
            d.ellipse([ex-r, ey-r, ex+r, ey+r], fill=(255, 255, 255), outline=INK, width=5)
            pr = 11*s if face != 'shock' else 9*s
            d.ellipse([ex-pr, ey-pr+3, ex+pr, ey+pr+3], fill=INK)
        elif face == 'happy':
            d.arc([ex-26*s, ey-18*s, ex+26*s, ey+22*s], 200, 340, fill=INK, width=7)
        if glasses:
            d.ellipse([ex-46*s, ey-46*s, ex+46*s, ey+46*s], outline=(190, 140, 40), width=8)
    if glasses: d.line([(cx-16*s, ey), (cx+16*s, ey)], fill=(190, 140, 40), width=7)
    if face == 'angry':
        d.line([(cx-100*s, ey-60*s), (cx-30*s, ey-35*s)], fill=INK, width=9)
        d.line([(cx+100*s, ey-60*s), (cx+30*s, ey-35*s)], fill=INK, width=9)
    if face == 'worried':
        d.line([(cx-100*s, ey-40*s), (cx-30*s, ey-62*s)], fill=INK, width=8)
        d.line([(cx+100*s, ey-40*s), (cx+30*s, ey-62*s)], fill=INK, width=8)
    my = top+275*s
    if face in ('smile',): d.arc([cx-40*s, my-30*s, cx+40*s, my+20*s], 20, 160, fill=INK, width=7)
    elif face == 'happy': d.chord([cx-50*s, my-35*s, cx+50*s, my+40*s], 0, 180, fill=(170, 50, 50), outline=INK, width=6)
    elif face == 'shock': d.ellipse([cx-24*s, my-20*s, cx+24*s, my+30*s], fill=(120, 40, 40), outline=INK, width=6)
    elif face in ('angry', 'worried'): d.arc([cx-40*s, my-5*s, cx+40*s, my+45*s], 200, 340, fill=INK, width=7)
    d.ellipse([cx-14*s, top+215*s, cx+14*s, top+240*s], fill=tuple(max(0, c-35) for c in skin))

def sleeve_hand(d, x0, y0, x1, y1, sleeve, skin, w=95):
    ang = math.atan2(y1-y0, x1-x0); nx, ny = -math.sin(ang)*w, math.cos(ang)*w
    poly(d, [(x0-nx, y0-ny), (x0+nx, y0+ny), (x1+nx*0.8, y1+ny*0.8), (x1-nx*0.8, y1-ny*0.8)], sleeve)
    ell(d, x1+math.cos(ang)*40, y1+math.sin(ang)*40, 70, 60, skin)

def spoon(d, x0, y0, x1, y1):
    d.line([(x0, y0), (x1, y1)], fill=INK, width=22); d.line([(x0, y0), (x1, y1)], fill=(200, 205, 215), width=12)
    ell(d, x1, y1, 38, 52, (210, 215, 225), 6)
def fork(d, x0, y0, x1, y1):
    d.line([(x0, y0), (x1, y1)], fill=INK, width=20); d.line([(x0, y0), (x1, y1)], fill=(200, 205, 215), width=10)
    ang = math.atan2(y1-y0, x1-x0); px, py = -math.sin(ang), math.cos(ang)
    for k in (-1.5, -.5, .5, 1.5):
        bx, by = x1+px*k*14, y1+py*k*14
        d.line([(bx, by), (bx+math.cos(ang)*55, by+math.sin(ang)*55)], fill=INK, width=9)
def knife(d, x0, y0, x1, y1):
    d.line([(x0, y0), (x1, y1)], fill=INK, width=24); d.line([(x0, y0), (x1, y1)], fill=(215, 220, 228), width=14)

# ---------- shared widgets ----------
def stamp(txt, col, ang):
    f = F(150); im = Image.new('RGBA', (900, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 880, 300], 26, fill=(255, 255, 255, 240), outline=col, width=22)
    text_c(d, (450, 160), txt, f, fill=col)
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)

def bubble(main, sub, mainfont):
    im = Image.new('RGBA', (900, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for i in range(24):
        t = i*2*math.pi/24; r = 1.0 if i % 2 == 0 else 0.86
        pts.append((450+420*r*math.cos(t), 180+170*r*math.sin(t)))
    d.polygon(pts, fill=(255, 225, 60)); d.line(pts+[pts[0]], fill=INK, width=8)
    text_c(d, (450, 150), main, mainfont, fill=(200, 30, 40))
    text_c(d, (450, 235), sub, F(44, BLD))
    return im

def pov_tag(s):
    f = F(52); im = Image.new('RGBA', (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tw = d.textlength(s, font=f)
    d.rounded_rectangle([40, 20, 40+tw+60, 120], 18, fill=(25, 25, 30, 235))
    d.text((70, 70), s, font=f, fill='white', anchor='lm'); return im

def caption(s):
    f = F(58); im = Image.new('RGBA', (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tw = d.textlength(s, font=f); x0 = (W-tw)/2-36
    d.rounded_rectangle([x0, 20, x0+tw+72, 125], 16, fill=(20, 20, 24, 235))
    d.text((W/2, 72), s, font=f, fill='white', anchor='mm'); return im

# ---------- explainer cards ----------
def card_frame(c, no, led, title, foot, art, srcline):
    im = Image.new('RGB', (W, H), (26, 26, 30)); d = ImageDraw.Draw(im)
    # header badge
    d.rounded_rectangle([90, 150, 990, 290], 14, fill=(250, 248, 240))
    d.ellipse([110, 165, 220, 275], outline=c['accent'], width=7)
    text_c(d, (165, 220), f'No.\n{no:02d}', F(26, BLD), fill=c['accent'], spacing=0)
    d.text((245, 200), c['series'], font=F(46), fill=INK, anchor='lm')
    d.text((245, 255), c['country_en'], font=F(26, BLD), fill=(120, 120, 120), anchor='lm')
    d.text((970, 220), c['flagtxt'], font=F(30, BLD), fill=c['accent'], anchor='rm')
    # LED
    d.rounded_rectangle([150, 320, 930, 430], 10, fill=(10, 10, 12))
    fl = F(64, BLD); tw = d.textlength(led, font=fl); x = 540-tw/2
    for i, ch in enumerate(led):
        col = (255, 170, 40) if i < len(led)//2 else (90, 170, 255)
        d.text((x, 375), ch, font=fl, fill=col, anchor='lm'); x += d.textlength(ch, font=fl)
    # card
    d.rounded_rectangle([70, 470, 1010, 1320], 30, fill=c['cardbg'], outline=(255, 255, 255), width=8)
    text_c(d, (540, 560), title, F(74))
    art(d)
    text_c(d, (540, 1245), foot, F(54), fill=c['accent'])
    if srcline:
        d.rectangle([110, 1600, 970, 1720], fill=(250, 248, 240)); d.rectangle([110, 1600, 124, 1720], fill=c['accent'])
        d.text((150, 1635), 'MEMO', font=F(26, BLD), fill=(130, 130, 130), anchor='lm')
        d.text((150, 1683), srcline, font=F(36, BLD), fill=INK, anchor='lm')
    return im

def end_frame(c, no):
    im = Image.new('RGB', (W, H), (238, 236, 228)); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(225, 222, 212), width=2)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(225, 222, 212), width=2)
    d.rounded_rectangle([200, 260, 880, 940], 30, fill=(252, 250, 244), outline=(200, 200, 200), width=4)
    d.text((540, 330), f'スタンプラリー  No.{no:02d}', font=F(34, BLD), fill=(90, 90, 90), anchor='mm')
    sc = c['accent']
    d.ellipse([300, 400, 780, 880], outline=sc, width=14); d.ellipse([340, 440, 740, 840], outline=sc, width=6)
    text_c(d, (540, 600), c['stamp_big'], F(120), fill=sc)
    text_c(d, (540, 730), c['stamp_small'], F(40, BLD), fill=sc)
    d.rounded_rectangle([110, 1040, 970, 1330], 24, fill='white', outline=(40, 60, 140), width=8)
    text_c(d, (540, 1120), c['series'], F(78))
    text_c(d, (540, 1200), '日本の「ふつう」は、海外の「ふつう」じゃない。', F(34, BLD), fill=(90, 90, 90))
    d.rectangle([118, 1255, 962, 1322], fill=(40, 60, 140))
    d.text((150, 1289), c['next'], font=F(34, BLD), fill='white', anchor='lm')
    d.text((930, 1289), 'フォローで次の国へ ▶', font=F(34, BLD), fill='white', anchor='rm')
    return im

# ---------- render helpers ----------
def enc_open(path):
    return subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)

def ease(t): t = max(0, min(1, t)); return 1-(1-t)**3
def pop(t):  # overshoot scale
    t = max(0, min(1, t)); return 1 + 0.25*math.sin(t*math.pi) * (1-t) if t < 1 else 1

def paste_scaled(frame, ov, cx, cy, sc):
    if sc <= 0.01: return
    o = ov.resize((max(1, int(ov.width*sc)), max(1, int(ov.height*sc))), Image.BILINEAR)
    frame.alpha_composite(o, (int(cx-o.width/2), int(cy-o.height/2)))

def render_shot(path, base, dur, overlays, drift=0.04, shake_at=None):
    """overlays: list of (img, cx, cy, t_in, t_out)"""
    p = enc_open(path + '.tmp.mp4'); n = int(dur*FPS)
    b = np.array(base.convert('RGB'))[:, :, ::-1]
    for i in range(n):
        t = i/FPS; s = 1 + drift*(i/n)
        dx = dy = 0
        if shake_at is not None and 0 <= t-shake_at < 0.3:
            k = 1-(t-shake_at)/0.3; dx, dy = 14*k*math.sin(t*90), 10*k*math.cos(t*77)
        M = np.float32([[s, 0, W/2*(1-s)+dx], [0, s, H*0.45*(1-s)+dy]])
        fr = cv2.warpAffine(b, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        act = [o for o in overlays if o[3] <= t < o[4]]
        if act:
            pim = Image.fromarray(fr[:, :, ::-1]).convert('RGBA')
            for img, cx, cy, ti, to in act:
                sc = pop((t-ti)/0.35) * ease((t-ti)/0.18)
                paste_scaled(pim, img, cx, cy, sc)
            fr = np.array(pim.convert('RGB'))[:, :, ::-1]
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
        if i == 0 and t == 0: pass
    p.stdin.close(); assert p.wait() == 0; os.replace(path + '.tmp.mp4', path)

def render_card(path, img, dur, slide=True):
    p = enc_open(path + '.tmp.mp4'); n = int(dur*FPS); b = np.array(img.convert('RGB'))[:, :, ::-1]
    for i in range(n):
        t = i/FPS; off = int((1-ease(t/0.3))*W*0.6) if slide else 0
        s = 1 + 0.02*(i/n)
        M = np.float32([[s, 0, W/2*(1-s)+off], [0, s, H/2*(1-s)]])
        fr = cv2.warpAffine(b, M, (W, H), borderValue=(30, 26, 26))
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(path + '.tmp.mp4', path)

# ---------- audio ----------
SR = 44100
def tone(f, dur, vol=0.3, decay=6, kind='pluck'):
    t = np.arange(int(SR*dur))/SR
    if kind == 'pluck': w = (np.sin(2*np.pi*f*t) + 0.3*np.sin(4*np.pi*f*t)) * np.exp(-decay*t)
    elif kind == 'buzz': w = np.sign(np.sin(2*np.pi*f*t)) * 0.5 * np.exp(-3*t)
    elif kind == 'pop':
        fr = f*np.exp(-12*t); w = np.sin(2*np.pi*np.cumsum(fr)/SR) * np.exp(-18*t)
    return w*vol
def add(buf, w, at):
    i = int(at*SR); j = min(len(buf), i+len(w)); buf[i:j] += w[:j-i]
def make_audio(path, total, events, seed):
    r = random.Random(seed); buf = np.zeros(int(SR*(total+1)))
    beat = 60/112; scale = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3]
    bass = [130.8, 110.0, 146.8, 98.0]
    mel = [r.choice(scale) for _ in range(16)]
    k = 0; t = 0.0
    while t < total:
        bar = int(t/(beat*4)) % 4
        if k % 2 == 0: add(buf, tone(bass[bar], beat*1.8, 0.22, 3), t)
        if r.random() < 0.8: add(buf, tone(mel[k % 16]*(2 if k % 8 == 7 else 1), beat, 0.11, 7), t)
        n = np.random.default_rng(k).normal(size=int(SR*0.04)) * np.exp(-np.arange(int(SR*0.04))/300) * 0.05
        add(buf, n, t + beat/2)
        t += beat/2; k += 1
    for kind, at in events:
        if kind == 'ng': add(buf, tone(140, 0.45, 0.35, kind='buzz'), at)
        if kind == 'ok': add(buf, tone(880, 0.6, 0.3, 4), at); add(buf, tone(1318, 0.6, 0.25, 4), at+0.09)
        if kind == 'pop': add(buf, tone(900, 0.18, 0.4, kind='pop'), at)
        if kind == 'swish':
            nn = np.random.default_rng(1).normal(size=int(SR*0.25)); env = np.sin(np.linspace(0, np.pi, len(nn)))
            add(buf, np.convolve(nn, np.ones(30)/30, 'same')*env*0.25, at)
    fade = int(SR*1.0); buf[int(SR*total)-fade:int(SR*total)] *= np.linspace(1, 0, fade)
    buf = buf[:int(SR*total)]; buf = np.clip(buf/ max(1e-6, np.abs(buf).max())*0.85, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf*32767).astype(np.int16).tobytes())
