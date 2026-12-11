import sys, math, subprocess, os
sys.path.insert(0, '/home/claude')
from countries import *
import foley as FO
from anim import comp, enc_open
VD = '/mnt/user-data/uploads/youtube/sekai/voice'

def lerp(a, b, k): return a + (b - a) * k
def seg(t, a, b): return ease((t - a) / max(1e-3, b - a))

def chunk_times(key, t0):
    n = key; L = len(VOX[n]) / SR
    return chunks(LINES[n][1], L, t0)

def motion(key, shot, t, tm):
    sn = math.sin
    if shot == 'a':
        if key == 'thai':
            tip = (430, 1280); st, lift0, mouth = tm['stab'], tm['lift'], tm['mouth']
            if t < st:
                k = seg(t, 0, st); x, y, sc = 430, lerp(1250, 1490, k), 1.0
            elif t < lift0:
                j = sn(min(1, (t - st) / 0.25) * math.pi); x, y, sc = 430, 1490 + 25 * j, 1.0
            elif t < mouth:
                k = seg(t, lift0, mouth); x = lerp(430, 560, k); y = lerp(1490, 1150, min(1, k * 1.6)) if k < 0.62 else lerp(1150, 1950, (k - 0.62) / 0.38); sc = lerp(1.0, 3.0, k ** 1.5)
            else:
                x, y, sc = 560, 1950, 3.0
            return (x - tip[0], y - tip[1], 0, tip, sc)
        if key == 'usa':
            e = seg(t, 0, 0.5); put = seg(t, tm['pay'], tm['pay'] + 0.35); back = seg(t, tm['leave'], tm['leave'] + 0.7)
            return (lerp(-150, 60, e) + 650 * put * (1 - back) - 300 * back, 20 * put * (1 - back), 0, (180, 1500))
        # italy: idle until "ナイフで切ろう", then saw
        e = seg(t, 0, 0.5); saw = 1 if t >= tm['saw'] else 0
        return (saw * 35 * sn((t - tm['saw']) * 22), lerp(220, 0, e) + 6 * sn(t * 3), 0, (550, 1700))
    if shot == 'b':
        k = max(0, 1 - t / 0.4)
        if key == 'thai':
            tip = (470, 1180); return (560 - tip[0] + 18 * k * sn(t * 70), 1950 - tip[1] + 12 * k * sn(t * 55), 0, tip, 3.0)
        return (18 * k * sn(t * 70), -30 * seg(t, 0, 0.15) + 12 * k * sn(t * 55), 0, (540, 1600))
    if shot == 'c':
        return (14 * sn(t * 7), 8 * sn(t * 14), 5 * sn(t * 7), (1150, 1100))
    # d
    if key == 'thai':
        a = tm['act']; p = max(0, t - a) * 1.6 % 1; push = sn(p * math.pi) if t > a else 0
        return (90 * push - 20, -25 * push, 4 * push, (150, 1960))
    if key == 'usa':
        a, b = tm['w0'], tm['w1']; k = min(1, max(0, (t - a) / (b - a)))
        wr = 1 if a <= t <= b else 0
        return (lerp(-150, 0, k) + wr * 6 * sn(t * 40), wr * 8 * sn(t * 44), 0, (1150, 1950))
    a = tm['act']; tw = 1 if t > a else 0
    return (tw * 22 * math.cos((t - a) * 9), tw * 13 * sn((t - a) * 9), tw * 6 * sn((t - a) * 9), (980, 1960))

def shot(path, key, sh, bgim, hlim, dur, ovs, tm, drift=0.04, shake_at=None, food_from=None, reveal=None):
    p = enc_open(path + '.tmp.mp4'); n = int(round(dur * FPS))
    bg = np.array(bgim.convert('RGB'))[:, :, ::-1].copy()
    hl = np.array(hlim)[:, :, [2, 1, 0, 3]].copy(); hl_food = hl
    if key == 'thai' and sh in ('a', 'b'):
        hf = hlim.copy(); dd = ImageDraw.Draw(hf); tx, ty = (470, 1180) if sh == 'b' else (430, 1280)
        poly(dd, ell_pts(tx + 8, ty - 12, 46, 34), (140, 80, 40), 6); dd.ellipse([tx - 20, ty - 40, tx + 10, ty - 20], fill=(255, 252, 240))
        dd.ellipse([tx + 14, ty - 10, tx + 40, ty + 8], fill=(255, 252, 240)); dd.line([(tx - 10, ty - 30), (tx + 30, ty - 20)], fill=(60, 140, 60), width=8)
        hl_food = np.array(hf)[:, :, [2, 1, 0, 3]].copy()
    for i in range(n):
        t = i / FPS; s = 1 + drift * (i / n); dx = dy = 0
        if shake_at is not None and 0 <= t - shake_at < 0.3:
            k = 1 - (t - shake_at) / 0.3; dx, dy = 14 * k * math.sin(t * 90), 10 * k * math.cos(t * 77)
        M = np.float32([[s, 0, W / 2 * (1 - s) + dx], [0, s, H * 0.45 * (1 - s) + dy]])
        b2 = bg
        if reveal:   # (rgba layer, x0, x1, t0, t1, alpha-mask) drawn in bg space before warp
            b2 = bg.copy()
            for lay, x0, x1, r0, r1 in reveal:
                k = min(1, max(0, (t - r0) / (r1 - r0)))
                if k <= 0: continue
                xc = int(lerp(x0, x1, k)); a = lay[:, :xc, 3:4].astype(np.uint16)
                b2[:, :xc] = ((b2[:, :xc].astype(np.uint16) * (255 - a) + lay[:, :xc, :3].astype(np.uint16) * a) // 255).astype(np.uint8)
        use = hl_food if (food_from is not None and t >= food_from) else hl
        fr = comp(b2, use, M, motion(key, sh, t, tm))
        act = [o for o in ovs if o[3] <= t < o[4]]
        if act:
            pim = Image.fromarray(fr[:, :, ::-1]).convert('RGBA')
            for img, cx, cy, ti, to in act: paste_scaled(pim, img, cx, cy, pop((t - ti) / 0.35) * ease((t - ti) / 0.18))
            fr = np.array(pim.convert('RGB'))[:, :, ::-1]
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(path + '.tmp.mp4', path)

def find(chs, s):
    for txt, a, b in chs:
        if s in txt: return a, b
    raise KeyError(s)

def build3(key):
    global VOX
    c = C[key]; o = f'/home/claude/v2_{key}'; k = key + '_'
    VOX = {n: wav_read(f'{VD}/{n}.wav') for n in [k + 'a', k + 'b', k + 'c', k + 'd', k + 'e0', k + 'e1', k + 'e2', 'end']}
    L = lambda n: len(VOX[n]) / SR
    sc = {s: c['scene'](s) for s in ('start', 'ng', 'talk', 'ok')}
    ng, ok = stamp('それ、NG！', (210, 30, 40), 8), stamp('正解！', (40, 150, 70), -6)
    bub = bubble(c['bubble'][0], c['bubble'][1], c['bubfont']); pv = pov_tag(c['pov'])
    subs = lambda n, t0, y: [(caption(s), W / 2, y, a, b) for s, a, b in chunks(LINES[n][1], L(n), t0)]
    ca = chunk_times(k + 'a', 0.25); cd = chunk_times(k + 'd', 0.25)
    da = L(k + 'a') + 0.6; db = max(1.8, L(k + 'b') + 0.7); dc = L(k + 'c') + 1.0; dd = L(k + 'd') + 1.0
    tok = cd[-1][1] + 0.1   # 正解 stamp when the action is named
    fx = []   # (time-in-video, sound)
    tmA, tmD = {}, {}; extra_a = []; reveal_d = None; food_from = None
    if key == 'thai':
        f0, f1 = find(ca, 'フォーク'); p0, p1 = find(ca, 'パクッ')
        tmA = dict(stab=f0, lift=f0 + 0.3, mouth=p0 + 0.1); food_from = f0 + 0.12
        fx += [(f0 + 0.05, FO.clink(0.9, 0.3)), (p0 + 0.1, FO.crunch(0.5)), (p0 + 0.35, FO.chew(2))]
        a0, _ = find(cd, 'スプーンに'); tmD = dict(act=a0)
        fx += [(da + db + dc + a0 + j / 1.6 + 0.15, FO.scrape(0.18, 0.3)) for j in range(int((dd - a0) * 1.6))]
    if key == 'usa':
        p0, _ = find(ca, 'ちょうど'); l0, _ = find(ca, '帰ろう')
        tmA = dict(pay=p0, leave=l0)
        cash = Image.new('RGBA', (240, 140), (0, 0, 0, 0)); cd_ = ImageDraw.Draw(cash); rect(cd_, 10, 10, 230, 130, (150, 200, 140)); cd_.text((120, 70), '$17', font=F(50), fill=(30, 80, 30), anchor='mm')
        extra_a = [(cash, 930, 1560, p0 + 0.3, 99)]
        fx += [(p0 + 0.3, FO.rustle(0.35)), (p0 + 0.3, FO.thud(0.15))]
        w0, _ = find(cd, 'チップ欄'); w1 = cd[-1][2]; tmD = dict(w0=w0, w1=w1)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((740, 1675), '3.40', font=F(52), fill=(30, 60, 160), anchor='rm')
        ld.text((340, 1790), 'TOTAL', font=F(40, BLD), fill=INK, anchor='lm'); ld.text((740, 1790), '20.40', font=F(52), fill=(30, 60, 160), anchor='rm')
        la = np.array(lay)[:, :, [2, 1, 0, 3]].copy()
        reveal_d = [(la, 600, 760, w0 + 0.2, w1)]
        fx += [(da + db + dc + w0 + 0.2, FO.scribble(0.35, w1 - w0))]
    if key == 'italy':
        s0, _ = find(ca, 'ナイフ'); tmA = dict(saw=s0)
        fx += [(s0 + 0.05, FO.scrape(0.3, da - s0 - 0.1))]
        a0, _ = find(cd, 'フォークだけ'); tmD = dict(act=a0)
        fx += [(da + db + dc + a0 + j * 0.35, FO.clink(1.0 + 0.04 * (j % 4), 0.16)) for j in range(int((dd - a0) / 0.35))]
    fx += [(da + 0.15, FO.clink(1.1, 0.25))] if key != 'thai' else []
    shot(f'{o}/a.mp4', key, 'a', *sc['start'], da, [(pv, W / 2, 190, 0.05, 99)] + subs(k + 'a', 0.25, 1120) + extra_a, tmA, food_from=food_from)
    shot(f'{o}/b.mp4', key, 'b', *sc['ng'], db, [(pv, W / 2, 190, 0, 99), (ng, W / 2, 1000, 0.15, 99)], {}, shake_at=0.15, food_from=0 if key == 'thai' else None)
    shot(f'{o}/c.mp4', key, 'c', *sc['talk'], dc, [(bub, W / 2, 1100, 0.2, 99)], {}, drift=0.06)
    shot(f'{o}/d.mp4', key, 'd', *sc['ok'], dd, subs(k + 'd', 0.25, 1350) + [(ok, W / 2, 900, tok, 99)], tmD, reveal=reveal_d)
    # cards (re-render: art changed)
    cards = [card_frame(c, c['no'], *x) for x in c['cards']]
    de = [L(f'{k}e{i}') + 0.8 for i in range(3)]
    for i in range(3):
        render_card_subs(f'{o}/e{i}.mp4', cards[i].convert('RGBA'), de[i], subs(f'{k}e{i}', 0.35, 1450))
    df = L('end') + 1.6
    B = da; Cc = B + db; D = Cc + dc; E = [D + dd, D + dd + de[0], D + dd + de[0] + de[1]]; Fs = E[2] + de[2]; T = Fs + df
    render_card(f'{o}/f.mp4', end_frame(c, c['no']), df, slide=False)
    with open(f'{o}/list.txt', 'w') as fh: fh.writelines(f"file '{s}.mp4'\n" for s in ['a', 'b', 'c', 'd', 'e0', 'e1', 'e2', 'f'])
    ev = [('ng', B + 0.15), ('pop', Cc + 0.2), ('ok', D + tok), ('ok', Fs + 0.2)] + [('swish', e) for e in E]
    make_audio(f'{o}/bgm.wav', T, ev, c['no'])
    mix = wav_read(f'{o}/bgm.wav') * 0.22; mix[:int(SR * Fs)] += FO.room(Fs)
    def put(w, at, g=1.0):
        i = int(at * SR); w = w[:max(0, len(mix) - i)]; mix[i:i + len(w)] += w * g
    for n, at in [(k + 'a', 0.25), (k + 'b', B + 0.35), (k + 'c', Cc + 0.3), (k + 'd', D + 0.25)] + [(f'{k}e{i}', E[i] + 0.35) for i in range(3)] + [('end', Fs + 0.3)]: put(VOX[n], at)
    put(FO.clink(1.0), 0.15)
    for at, w in fx: put(w, at)
    for e in E: put(FO.tick(0.2), e + 0.3)
    put(FO.thud(0.7), Fs + 0.15)
    mix = np.clip(mix / np.abs(mix).max() * 0.92, -1, 1)
    with wave.open(f'{o}/a4.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    names = {'thai': '01_タイ', 'usa': '02_アメリカ', 'italy': '03_イタリア'}
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-i', f'{o}/list.txt', '-i', f'{o}/a4.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'/mnt/user-data/outputs/せかいの食卓{names[key]}.mp4'], check=True)
    return dict(a=ca, d=cd, tmA=tmA, tmD=tmD, T=T)

if __name__ == '__main__':
    print(build3(sys.argv[1]))
