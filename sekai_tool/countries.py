import sys, os, math
from gen import *

SKIN_T = (232, 190, 150)   # tourist hands
def room(d, wall, sign_lines, signcol, floor=(205, 195, 175)):
    d.rectangle([0, 0, W, H], fill=wall)
    d.rectangle([0, 1150, W, H], fill=floor)
    rect(d, 60, 330, 600, 620, signcol)
    for i, s in enumerate(sign_lines):
        d.text((90, 390+i*80), s, font=F(54, BLD) if i else (F(66, THAI) if ord(s[0])>0xe00 and ord(s[0])<0xe80 else F(66)), fill=(255, 255, 255), anchor='lm')
    # lamp
    d.line([(820, 0), (820, 180)], fill=INK, width=6)
    poly(d, [(740, 260), (780, 180), (860, 180), (900, 260)], (245, 240, 220))
    d.ellipse([800, 250, 840, 290], fill=(255, 230, 120))

def table(d, col=(170, 110, 60)):
    poly(d, [(-40, 1250), (W+40, 1250), (W+40, H+40), (-40, H+40)], col, 8)

def thai_scene(state):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    room(d, (120, 190, 170), ['อาหารตามสั่ง', 'ガパオ  50バーツ', 'カオマンガイ 50バーツ'], (200, 60, 50))
    face = {'start': 'smile', 'ng': 'shock', 'talk': 'worried', 'ok': 'happy'}[state]
    person(d, 640, 560, (205, 150, 105), (40, 30, 30), (240, 240, 235), (60, 120, 70), face, glasses=False, hairstyle='bun')
    table(d, (190, 60, 60))
    ell(d, 540, 1560, 330, 140, (250, 250, 248))
    ell(d, 540, 1545, 250, 95, (255, 252, 240), 0)  # rice
    for i in range(14): d.ellipse([400+i*18, 1480+(i*37) % 60, 440+i*18, 1520+(i*37) % 60], fill=(140, 80, 40))
    ell(d, 680, 1490, 70, 45, (255, 240, 200)); d.ellipse([660, 1470, 700, 1510], fill=(250, 180, 40))
    hl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dh = ImageDraw.Draw(hl)
    if state in ('start', 'ng'):
        # fork going into mouth (pointing up toward viewer) and spoon idle
        spoon(dh, 880, 1900, 860, 1640)
        sleeve_hand(dh, 120, 1950, 330, 1500, (60, 70, 120), SKIN_T)
        fork(dh, 360, 1480, 470 if state == 'ng' else 430, 1180 if state == 'ng' else 1280)
    elif state == 'talk':
        spoon(dh, 880, 1900, 860, 1640); fork(dh, 300, 1900, 330, 1660)
        sleeve_hand(dh, 1150, 1100, 860, 1250, (60, 120, 70), (205, 150, 105))
        spoon(dh, 760, 1180, 700, 1300)
    else:
        sleeve_hand(dh, 150, 1960, 380, 1640, (60, 70, 120), SKIN_T)
        fork(dh, 400, 1620, 520, 1560)
        sleeve_hand(d, 980, 1960, 760, 1660, (60, 70, 120), SKIN_T)
        spoon(d, 740, 1640, 610, 1560)
    return im, hl

def usa_scene(state):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    room(d, (235, 210, 160), ['DINER', 'BURGER  $14', 'COFFEE  $3'], (40, 80, 150))
    face = {'start': 'smile', 'ng': 'shock', 'talk': 'worried', 'ok': 'happy'}[state]
    person(d, 620, 560, (235, 195, 165), (210, 160, 60), (230, 70, 70), (250, 250, 250), face, glasses=True, hairstyle='short')
    table(d, (90, 150, 190))
    # receipt holder
    rect(d, 300, 1380, 780, 1880, (255, 255, 252))
    for i, (a, b) in enumerate([('Burger', '14.00'), ('Coffee', '3.00'), ('Subtotal', '17.00')]):
        d.text((340, 1440+i*70), a, font=F(40, BLD), fill=INK, anchor='lm'); d.text((740, 1440+i*70), b, font=F(40, BLD), fill=INK, anchor='rm')
    d.text((340, 1680), 'TIP', font=F(46), fill=(200, 40, 40), anchor='lm'); d.line([(470, 1700), (740, 1700)], fill=INK, width=4)
    hl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dh = ImageDraw.Draw(hl)
    if state == 'ok':
        sleeve_hand(dh, 1150, 1950, 860, 1720, (60, 70, 120), SKIN_T)
        dh.line([(830, 1740), (760, 1680)], fill=INK, width=18)
    elif state in ('start', 'ng'):
        # exact cash, hand leaving
        if state == 'ng': rect(d, 820, 1500, 1040, 1620, (150, 200, 140)); d.text((930, 1560), '$17', font=F(50), fill=(30, 80, 30), anchor='mm')
        sleeve_hand(dh, -100, 1700, 180 if state == 'start' else 60, 1500, (60, 70, 120), SKIN_T)
    else:
        rect(d, 820, 1500, 1040, 1620, (150, 200, 140)); d.text((930, 1560), '$17', font=F(50), fill=(30, 80, 30), anchor='mm')
    return im, hl

def italy_scene(state):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    room(d, (240, 225, 200), ['TRATTORIA', 'Spaghetti €12', 'Caffè €1.5'], (40, 120, 70))
    face = {'start': 'smile', 'ng': 'angry', 'talk': 'angry', 'ok': 'happy'}[state]
    person(d, 640, 560, (225, 180, 140), (70, 50, 40), (250, 250, 250), (180, 50, 50), face, glasses=True, hairstyle='curly')
    # checkered table
    table(d, (250, 250, 245))
    for r in range(8):
        for cc in range(12):
            if (r+cc) % 2 == 0:
                d.rectangle([cc*95-20, 1250+r*90, cc*95+75, 1340+r*90], fill=(200, 50, 50))
    ell(d, 540, 1580, 330, 150, (255, 255, 255))
    for i in range(9):
        d.arc([330+i*12, 1480+i*6, 750-i*12, 1700-i*8], 180+i*7, 520-i*5, fill=(240, 200, 90), width=12)
    for x, y in [(470, 1540), (600, 1600), (540, 1520), (650, 1550)]: d.ellipse([x-22, y-22, x+22, y+22], fill=(200, 40, 30))
    hl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dh = ImageDraw.Draw(hl)
    if state in ('start', 'ng'):
        sleeve_hand(dh, 120, 1960, 330, 1660, (60, 70, 120), SKIN_T); fork(dh, 380, 1640, 470, 1560)
        sleeve_hand(dh, 980, 1960, 780, 1640, (60, 70, 120), SKIN_T)
        knife(dh, 760, 1620, 560 if state == 'ng' else 640, 1560)
    elif state == 'talk':
        knife(dh, 880, 1880, 990, 1700); fork(dh, 200, 1880, 120, 1700)
        sleeve_hand(dh, 1150, 1100, 870, 1250, (250, 250, 250), (225, 180, 140))
    else:
        sleeve_hand(dh, 980, 1960, 700, 1620, (60, 70, 120), SKIN_T)
        fork(dh, 680, 1600, 560, 1530)
        for i in range(4): dh.ellipse([520-i*6, 1480-i*14, 600+i*6, 1540+i*4], outline=(240, 200, 90), width=10)
        knife(d, 880, 1880, 990, 1700)
    return im, hl

# ---- card art ----
def art_spoon_main(d):
    ell(d, 540, 900, 260, 120, (255, 255, 255)); spoon(d, 760, 1120, 600, 840); d.text((420, 900), '★', font=F(90), fill=(240, 180, 30), anchor='mm')
def art_fork_push(d):
    spoon(d, 760, 1100, 640, 880); fork(d, 260, 900, 470, 880)
    d.line([(420, 1000), (600, 1000)], fill=(230, 120, 30), width=16); d.polygon([(600, 975), (650, 1000), (600, 1025)], fill=(230, 120, 30))
    d.text((360, 1080), '× 口に入れない', font=F(46), fill=(200, 40, 40), anchor='mm')
def art_noodle(d):
    ell(d, 540, 960, 280, 130, (250, 240, 220))
    for i in range(6): d.arc([330+i*20, 860+i*8, 750-i*20, 1060-i*8], 190, 350, fill=(240, 210, 120), width=10)
    d.line([(620, 700), (520, 960)], fill=INK, width=14); d.line([(670, 700), (560, 960)], fill=INK, width=14)
    poly(d, [(760, 1000), (900, 940), (930, 980), (800, 1060)], (250, 250, 250)); ell(d, 820, 1010, 70, 45, (250, 250, 250)); d.text((870, 1110), 'レンゲ', font=F(36, BLD), fill=(90, 90, 90), anchor='mm')
def art_tip_part(d):
    rect(d, 340, 680, 740, 1150, (255, 255, 252)); d.text((540, 760), '$17.00', font=F(70), fill=INK, anchor='mm')
    d.text((540, 900), '+', font=F(90), fill=(200, 40, 40), anchor='mm'); d.text((540, 1040), 'TIP', font=F(90), fill=(200, 40, 40), anchor='mm')
def art_pct(d):
    d.text((540, 900), '15〜20%', font=F(170), fill=(30, 60, 160), anchor='mm'); d.text((540, 1070), '（お店やサービスで変わる）', font=F(44, BLD), fill=(90, 90, 90), anchor='mm')
def art_card(d):
    rect(d, 180, 680, 760, 1120, (255, 255, 252))
    d.text((220, 780), 'Subtotal   17.00', font=F(48, BLD), fill=INK, anchor='lm')
    d.text((220, 880), 'TIP', font=F(60), fill=(200, 40, 40), anchor='lm'); d.text((720, 880), '3.40', font=F(60), fill=(30, 60, 160), anchor='rm')
    d.text((220, 980), 'TOTAL      20.40', font=F(48, BLD), fill=INK, anchor='lm'); d.text((220, 1070), 'Signature ~~~', font=F(40, BLD), fill=(120, 120, 120), anchor='lm')
    rect(d, 700, 1040, 940, 1150, (150, 200, 140)); d.text((820, 1095), '現金OK', font=F(40), fill=(30, 80, 30), anchor='mm')
def art_nocut(d):
    ell(d, 540, 920, 280, 140, (255, 255, 255))
    for i in range(7): d.arc([330+i*14, 820+i*6, 750-i*14, 1020-i*8], 180+i*9, 520-i*6, fill=(240, 200, 90), width=11)
    knife(d, 760, 720, 420, 1060); d.line([(330, 700), (750, 1140)], fill=(210, 30, 30), width=26); d.line([(750, 700), (330, 1140)], fill=(210, 30, 30), width=26)
def art_twirl(d):
    fork(d, 540, 1150, 540, 860)
    for i in range(5): d.ellipse([470-i*6, 830-i*20, 610+i*6, 880-i*10], outline=(240, 200, 90), width=12)
    d.text((800, 900), 'くるくる', font=F(56), fill=(40, 120, 70), anchor='mm'); d.text((280, 1050), 'スプーン\nなしでOK', font=F(44), fill=(90, 90, 90), anchor='mm')
def art_capp(d):
    ell(d, 540, 950, 200, 170, (255, 255, 255)); ell(d, 540, 900, 160, 60, (225, 190, 150))
    d.text((540, 900), '♡', font=F(60), fill=(255, 255, 255), anchor='mm')
    d.text((300, 740), '朝', font=F(110), fill=(240, 160, 30), anchor='mm'); d.text((800, 740), '☀', font=F(110), fill=(240, 160, 30), anchor='mm')

C = {
 'thai': dict(no=1, scene=thai_scene, series='せかいの食卓', country_en='THAILAND / タイ', flagtxt='🇹🇭 タイ'.replace('🇹🇭 ', ''), accent=(200, 50, 50), cardbg=(255, 244, 230),
    pov='POV：タイの食堂で、はじめてのガパオ', cap_ng='フォークで…パクッ', bubble=('ใช้ช้อนนะคะ', '（スプーンで食べてね〜）'), bubfont=F(80, THAI), cap_ok='フォークは「押す」だけ',
    cards=[('SPOON = MAIN', '主役はスプーン', 'ごはんはスプーンで口へ', art_spoon_main, '右手スプーン・左手フォークが基本スタイル'),
           ('FORK = PUSH', 'フォークは押す係', 'スプーンに乗せるだけ', art_fork_push, 'フォークを口に運ぶのはマナー違反とされがち'),
           ('NOODLE = 箸', '麺ならお箸もOK', 'クイッティアオは箸＋レンゲ', art_noodle, '汁麺の屋台ではお箸が置いてあることが多い')],
    stamp_big='タイ', stamp_small='SPOON FIRST', next='次は ▶ アメリカ'),
 'usa': dict(no=2, scene=usa_scene, series='せかいの食卓', country_en='U.S.A. / アメリカ', flagtxt='アメリカ', accent=(30, 60, 160), cardbg=(232, 240, 255),
    pov='POV：アメリカで、はじめてのお会計', cap_ng='ちょうど払って…帰る', bubble=('Was everything okay…?', '（何か問題ありました…？）'), bubfont=F(54), cap_ok='伝票のTIP欄に書く',
    cards=[('TIP = 給料の一部', 'チップは料金の一部', '「気持ち」じゃなくほぼ必須', art_tip_part, 'レストランの店員さんの大事な収入になっている'),
           ('15-20%', '目安は15〜20%', '税抜き金額 × 15〜20%', art_pct, '最近は会計端末に18・20・22%と出ることも'),
           ('CARD = 記入', 'カードならTIP欄へ', '金額を書いてサイン', art_card, '現金ならテーブルに置いて帰ればOK')],
    stamp_big='USA', stamp_small='TIP 15-20%', next='次は ▶ イタリア'),
 'italy': dict(no=3, scene=italy_scene, series='せかいの食卓', country_en='ITALY / イタリア', flagtxt='イタリア', accent=(40, 120, 70), cardbg=(236, 248, 236),
    pov='POV：イタリアで初スパゲッティ', cap_ng='長いからナイフで切ろう', bubble=('No! Non si taglia!', '（ダメ！パスタは切らないの！）'), bubfont=F(66), cap_ok='フォークだけで、くるくる',
    cards=[('PASTA ≠ CUT', 'パスタは切らない', '長さも味のうち', art_nocut, '子ども向け以外で切るのはかなり珍しい'),
           ('FORK ONLY', 'フォークだけで巻く', 'お皿のふちで少しずつ', art_twirl, 'スプーンを添えるのはイタリアでは少数派'),
           ('CAPPUCCINO = 朝', 'カプチーノは朝だけ', '食後はエスプレッソ', art_capp, '昼・夜の食後に頼むと「観光客っぽい」と思われがち')],
    stamp_big='ITALIA', stamp_small='NON SI TAGLIA', next='次の国は…？'),
}

def build(key, outdir, stills_only=False):
    c = C[key]; os.makedirs(outdir, exist_ok=True)
    sc = {s: c['scene'](s).convert('RGBA') for s in ('start', 'ng', 'talk', 'ok')}
    ng, ok = stamp('それ、NG！', (210, 30, 40), 8), stamp('正解！', (40, 150, 70), -6)
    bub = bubble(c['bubble'][0], c['bubble'][1], c['bubfont'])
    cards = [card_frame(c, c['no'], *x) for x in c['cards']]
    end = end_frame(c, c['no'])
    if stills_only:
        f = sc['ng'].copy(); f.alpha_composite(pov_tag(c['pov']), (0, 120)); f.alpha_composite(ng.resize((ng.width*9//10, ng.height*9//10)), (90, 900)); f.convert('RGB').save(f'{outdir}/s_ng.jpg')
        f = sc['talk'].copy(); f.alpha_composite(bub, (90, 1000)); f.convert('RGB').save(f'{outdir}/s_talk.jpg')
        f = sc['ok'].copy(); f.alpha_composite(ok, (120, 1000)); f.convert('RGB').save(f'{outdir}/s_ok.jpg')
        cards[1].save(f'{outdir}/s_card.jpg'); end.save(f'{outdir}/s_end.jpg'); return
    shots = []; ev = []; T = 0
    def add_shot(name, fn, dur, evs=()):
        nonlocal T; fn(f'{outdir}/{name}.mp4'); shots.append(f'{name}.mp4')
        for k, a in evs: ev.append((k, T+a))
        T += dur
    pv = pov_tag(c['pov'])
    add_shot('a', lambda p: render_shot(p, sc['start'], 2.6, [(pv, W/2, 190, 0.1, 9), (caption(c['cap_ng']), W/2, 1120, 1.0, 9)]), 2.6, [('pop', 0.1), ('pop', 1.0)])
    add_shot('b', lambda p: render_shot(p, sc['ng'], 2.2, [(pv, W/2, 190, 0, 9), (ng, W/2, 1000, 0.3, 9)], shake_at=0.3), 2.2, [('ng', 0.3)])
    add_shot('c', lambda p: render_shot(p, sc['talk'], 3.2, [(bub, W/2, 1100, 0.2, 9)], drift=0.06), 3.2, [('pop', 0.2)])
    add_shot('d', lambda p: render_shot(p, sc['ok'], 3.0, [(caption(c['cap_ok']), W/2, 1120, 0.2, 9), (ok, W/2, 900, 1.0, 9)]), 3.0, [('pop', 0.2), ('ok', 1.0)])
    for i, cd in enumerate(cards):
        add_shot(f'e{i}', lambda p, cd=cd: render_card(p, cd, 3.4), 3.4, [('swish', 0.0)])
    add_shot('f', lambda p: render_card(p, end, 3.0, slide=False), 3.0, [('ok', 0.3)])
    with open(f'{outdir}/list.txt', 'w') as fh: fh.writelines(f"file '{s}'\n" for s in shots)
    make_audio(f'{outdir}/a.wav', T, ev, c['no'])
    return T

if __name__ == '__main__':
    key = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else 'full'
    out = f'/home/claude/out_{key}'
    if mode == 'still': build(key, out, True)
    else:
        build(key, out)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-i', f'{out}/list.txt', '-i', f'{out}/a.wav', '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', f'/home/claude/final/{key}.mp4'], check=True)

# ================= v2: with voices =================
import json, re
LINES = json.load(open('/home/claude/lines.json'))
def wav_read(p):
    with wave.open(p) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)/32768
    if ch == 2: a = a.reshape(-1, 2).mean(1)
    if sr != SR: a = np.interp(np.arange(int(len(a)*SR/sr))*sr/SR, np.arange(len(a)), a)
    return a
def chunks(text, dur, t0):
    parts = [p for p in re.split(r'(?<=[、。！？…])', text) if p.strip()]
    tot = sum(len(p) for p in parts); out = []; t = t0
    for p in parts:
        d = dur*len(p)/tot; out.append((p.rstrip('、。'), t, t+d)); t += d
    return out

def build2(key, outdir, vdir):
    c = C[key]; os.makedirs(outdir, exist_ok=True)
    V = {k: wav_read(f'{vdir}/{k}.wav') for k in [f'{key}_a', f'{key}_b', f'{key}_c', f'{key}_d', f'{key}_e0', f'{key}_e1', f'{key}_e2', 'end']}
    L = lambda k: len(V[k])/SR
    sc = {s: c['scene'](s).convert('RGBA') for s in ('start', 'ng', 'talk', 'ok')}
    ng, ok = stamp('それ、NG！', (210, 30, 40), 8), stamp('正解！', (40, 150, 70), -6)
    bub = bubble(c['bubble'][0], c['bubble'][1], c['bubfont'])
    cards = [card_frame(c, c['no'], *x) for x in c['cards']]
    end = end_frame(c, c['no'])
    shots, ev, voc = [], [], []; T = 0.0
    def subs(k, t0, y):
        return [(caption(s), W/2, y, a, b) for s, a, b in chunks(LINES[k][1], L(k), t0)]
    pv = pov_tag(c['pov'])
    def shot(name, base, dur, ovs, evs=(), vo=(), **kw):
        nonlocal T
        render_shot(f'{outdir}/{name}.mp4', base, dur, ovs, **kw); shots.append(f'{name}.mp4')
        ev.extend((k, T+a) for k, a in evs); voc.extend((v, T+a) for v, a in vo); T += dur
    def cshot(name, img, dur, k):
        nonlocal T
        # card + subtitles under card
        base = img.convert('RGBA'); p = f'{outdir}/{name}.mp4'
        render_card_subs(p, base, dur, subs(k, 0.35, 1450)); shots.append(f'{name}.mp4')
        ev.append(('swish', T)); voc.append((k, T+0.35)); T += dur
    k = f'{key}_'
    da = L(k+'a')+0.5
    shot('a', sc['start'], da, [(pv, W/2, 190, 0.05, 99)] + subs(k+'a', 0.25, 1120), [('pop', 0.05)], [(k+'a', 0.25)])
    db = max(1.8, L(k+'b')+0.7)
    shot('b', sc['ng'], db, [(pv, W/2, 190, 0, 99), (ng, W/2, 1000, 0.15, 99)], [('ng', 0.15)], [(k+'b', 0.35)], shake_at=0.15)
    dc = L(k+'c')+1.0
    shot('c', sc['talk'], dc, [(bub, W/2, 1100, 0.2, 99)], [('pop', 0.2)], [(k+'c', 0.3)], drift=0.06)
    dd = L(k+'d')+0.9; tok = L(k+'d')*0.45+0.25
    shot('d', sc['ok'], dd, subs(k+'d', 0.25, 1350) + [(ok, W/2, 900, tok, 99)], [('ok', tok)], [(k+'d', 0.25)])
    for i in range(3): cshot(f'e{i}', cards[i], L(f'{k}e{i}')+0.8, f'{k}e{i}')
    de = L('end')+1.6
    render_card(f'{outdir}/f.mp4', end, de, slide=False); shots.append('f.mp4'); ev.append(('ok', T+0.2)); voc.append(('end', T+0.3)); T += de
    with open(f'{outdir}/list.txt', 'w') as fh: fh.writelines(f"file '{s}'\n" for s in shots)
    make_audio(f'{outdir}/bgm.wav', T, ev, c['no'])
    bg = wav_read(f'{outdir}/bgm.wav')*0.35
    for v, at in voc:
        i = int(at*SR); w = V[v][:len(bg)-i]; bg[i:i+len(w)] += w*1.0
    bg = np.clip(bg/max(1e-6, np.abs(bg).max())*0.9, -1, 1)
    with wave.open(f'{outdir}/a.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((bg*32767).astype(np.int16).tobytes())
    return T

def render_card_subs(path, base, dur, ovs):
    p = enc_open(path + '.tmp.mp4'); n = int(dur*FPS); b = np.array(base.convert('RGB'))[:, :, ::-1]
    for i in range(n):
        t = i/FPS; off = int((1-ease(t/0.3))*W*0.6); s = 1 + 0.02*(i/n)
        M = np.float32([[s, 0, W/2*(1-s)+off], [0, s, H/2*(1-s)]])
        fr = cv2.warpAffine(b, M, (W, H), borderValue=(30, 26, 26))
        act = [o for o in ovs if o[3] <= t < o[4]]
        if act:
            pim = Image.fromarray(fr[:, :, ::-1]).convert('RGBA')
            for img, cx, cy, ti, to in act: paste_scaled(pim, img, cx, cy, pop((t-ti)/0.25)*ease((t-ti)/0.12))
            fr = np.array(pim.convert('RGB'))[:, :, ::-1]
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(path + '.tmp.mp4', path)
