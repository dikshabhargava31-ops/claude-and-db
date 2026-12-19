"""Object library for the purple style: literal props drawn at 3x and cached (neon purple + white only)."""
from purple_core import *

def star_pts(cx, cy, ro, ri, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n); rr = ro if i % 2 == 0 else ri
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts

def o_ytcard(t='2:47:10', w=440, h=250):
    def fn(d, W_, H_):
        d.rect([4, 4, W_ - 4, H_ - 4], fill=(28, 14, 52, 235), outline=(255, 255, 255, 110), w=2, r=20)
        d.circ(W_ / 2, H_ / 2 - 10, 42, fill=P)
        d.poly([(W_ / 2 - 12, H_ / 2 - 32), (W_ / 2 - 12, H_ / 2 + 12), (W_ / 2 + 24, H_ / 2 - 10)], fill=WH)
        d.rect([24, H_ - 34, W_ - 24, H_ - 28], fill=(255, 255, 255, 70), r=3)
        d.rect([24, H_ - 34, W_ * 0.62, H_ - 28], fill=P, r=3)
        d.text((W_ - 30, H_ - 54), t, 20, WH, f=lambda s: mont(s, 'Bold'), anchor='rm')
    return art(('yt', t, w, h), w, h, fn, glow=6)

def o_person(size, fill=WH, key=''):
    return art(('person', size, fill, key), int(size * 0.9), int(size * 1.15),
               lambda d, w, h: person(d, w / 2, 4, size * 0.85, fill=fill))

def o_angry(size):
    def fn(d, w, h):
        person(d, w / 2, 4, size * 0.85, fill=None, outline=WH, w=4)
        hr = size * 0.17; cx = w / 2; cy = 4 + hr + 2
        d.line([(cx - hr * .6, cy - hr * .3), (cx - hr * .15, cy - hr * .05)], WH, 3)
        d.line([(cx + hr * .6, cy - hr * .3), (cx + hr * .15, cy - hr * .05)], WH, 3)
        d.arc([cx - hr * .4, cy + hr * .3, cx + hr * .4, cy + hr * .9], 200, 340, WH, 3)
        d.rect([cx + size * 0.12, 4 + size * 0.62, cx + size * 0.3, 4 + size * 0.75], fill=PL, r=3)
    return art(('angry', size), int(size * 0.9), int(size * 1.15), fn, glow=5)

def o_bolt(size):
    return art(('bolt', size), size, int(size * 1.4), lambda d, w, h: d.poly(
        [(w * .62, 0), (w * .1, h * .56), (w * .46, h * .56), (w * .3, h), (w * .92, h * .38), (w * .55, h * .38)], fill=WH), glow=10)

def o_clock(size, ang=0.0):
    def fn(d, w, h):
        d.circ(w / 2, h / 2, w / 2 - 4, fill=(30, 15, 56, 220), outline=P, w=6)
        for i in range(12):
            a = math.radians(i * 30); r1 = w / 2 - 14; r2 = w / 2 - (24 if i % 3 == 0 else 18)
            d.line([(w / 2 + r1 * math.cos(a), h / 2 + r1 * math.sin(a)), (w / 2 + r2 * math.cos(a), h / 2 + r2 * math.sin(a))], PL, 3)
    return art(('clock', size), size, size, fn, glow=8)

def clock_hands(c, x, y, size, t):
    d = ImageDraw.Draw(c)
    for L, sp, wd in ((size * 0.36, 6.0, 5), (size * 0.24, 0.5, 7)):
        a = t * sp - math.pi / 2
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=WH, width=wd)
    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=WH)

def o_stars(size, n=5, fill=P):
    def fn(d, w, h):
        for i in range(n):
            cx = h / 2 + i * h * 1.05
            d.poly(star_pts(cx, h / 2, h * .48, h * .2), fill=fill)
    return art(('stars', size, n, fill), int(size * (n * 1.05)), size, fn, glow=4)

def o_bubble(txt, size=30, w=None, fill=WH, col=PD, tail='l'):
    f = mont(size, 'ExtraBold'); tw = int(f.getlength(txt)); w = w or tw + size * 2; h = int(size * 2.6)
    def fn(d, W_, H_):
        d.rect([2, 2, W_ - 2, H_ - size * 0.8], fill=fill, r=size * 0.6)
        tx = W_ * 0.22 if tail == 'l' else W_ * 0.78
        d.poly([(tx - size * .4, H_ - size * .9), (tx + size * .4, H_ - size * .9), (tx - (size * .5 if tail == 'l' else -size * .5), H_ - 2)], fill=fill)
        d.text((W_ / 2, (H_ - size * 0.8) / 2), txt, size, col, f=lambda s: mont(s, 'ExtraBold'))
    return art(('bubble', txt, size, w, fill, col, tail), int(w), h, fn)

def o_gavel(size):
    def fn(d, w, h):
        d.rect([w * .1, h * .82, w * .9, h * .94], fill=PL, r=6)
        d.line([(w * .3, h * .7), (w * .72, h * .28)], WH, w * .07)
        d.poly([(w * .45, h * .1), (w * .8, h * .45), (w * .92, h * .33), (w * .57, h * -.02 + 4)], fill=P)
    return art(('gavel', size), size, size, fn, glow=6)

def o_mic(size):
    def fn(d, w, h):
        d.rect([w * .38, h * .1, w * .62, h * .55], fill=P, r=w * .12)
        d.arc([w * .28, h * .25, w * .72, h * .68], 0, 180, WH, 5)
        d.line([(w * .5, h * .68), (w * .5, h * .86)], WH, 5); d.line([(w * .36, h * .88), (w * .64, h * .88)], WH, 5)
    return art(('mic', size), size, size, fn, glow=8)

def o_store(size, label='BUSINESS'):
    def fn(d, w, h):
        d.rect([w * .12, h * .38, w * .88, h * .96], fill=(30, 15, 56, 230), outline=WH, w=4, r=4)
        n = 6; sw = (w * .84) / n
        for i in range(n):
            d.rect([w * .08 + i * sw, h * .2, w * .08 + (i + 1) * sw, h * .38], fill=P if i % 2 == 0 else WH)
            d.chord([w * .08 + i * sw, h * .3, w * .08 + (i + 1) * sw, h * .46], 0, 180, fill=P if i % 2 == 0 else WH)
        d.rect([w * .42, h * .62, w * .58, h * .96], fill=PL, r=3)
        d.rect([w * .2, h * .54, w * .36, h * .72], fill=(255, 255, 255, 60), outline=WH, w=2)
        d.rect([w * .64, h * .54, w * .8, h * .72], fill=(255, 255, 255, 60), outline=WH, w=2)
        if label:
            d.rect([w * .22, h * .02, w * .78, h * .16], fill=WH, r=6)
            d.text((w * .5, h * .09), label, h * .085, PD)
    return art(('store', size, label), size, size, fn, glow=8)

def o_notes(size, label=None):
    def fn(d, w, h):
        for i, (dx, dy, rot) in enumerate(((10, 14, 0), (5, 7, 0), (0, 0, 0))):
            d.rect([w * .18 + dx, h * .08 + dy, w * .78 + dx, h * .9 + dy], fill=PAPER if i == 2 else (220, 210, 240), r=6)
        for j in range(6):
            y = h * .22 + j * h * .1
            d.line([(w * .26, y), (w * (.7 if j % 3 else .55), y)], INKP if j else P, 4)
        if label: d.text((w * .48, h * .82), label, h * .07, INKP)
    return art(('notes', size, label), size, size, fn, glow=5)

def o_doc(w, h, lines=6, title=None, key=''):
    def fn(d, W_, H_):
        d.rect([3, 3, W_ - 3, H_ - 3], fill=PAPER, r=8)
        y0 = 30
        if title: d.text((W_ / 2, 34), title, 22, INKP); y0 = 70
        for j in range(lines):
            y = y0 + j * (H_ - y0 - 30) / max(lines, 1)
            d.line([(28, y), (W_ - (28 if j % 3 else 90), y)], (190, 170, 220), 5)
    return art(('doc', w, h, lines, title, key), w, h, fn)

def o_stamp(txt, size=44, col=P):
    f = blk(size); tw = int(f.getlength(txt))
    def fn(d, w, h):
        d.rect([5, 5, w - 5, h - 5], outline=col, w=6, r=10)
        d.text((w / 2, h / 2), txt, size, col)
    return art(('stamp', txt, size, col), tw + size * 2, int(size * 2), fn, glow=6)

def o_box(size):
    def fn(d, w, h):
        d.poly([(w * .1, h * .35), (w * .5, h * .5), (w * .5, h * .95), (w * .1, h * .8)], fill=PD)
        d.poly([(w * .9, h * .35), (w * .5, h * .5), (w * .5, h * .95), (w * .9, h * .8)], fill=PM)
        d.poly([(w * .1, h * .35), (w * .5, h * .2), (w * .9, h * .35), (w * .5, h * .5)], fill=P)
        d.text((w * .5, h * .66), '?', h * .32, WH)
    return art(('box', size), size, size, fn, glow=10)

def o_hook(size):
    def fn(d, w, h):
        d.line([(w * .5, 0), (w * .5, h * .5)], WH, 3)
        d.arc([w * .3, h * .38, w * .7, h * .78], 0, 200, WH, 7)
        d.line([(w * .3, h * .56), (w * .26, h * .48)], WH, 7)
        d.rect([w * .36, h * .7, w * .64, h * .96], fill=PAPER, r=4)
        for j in range(3): d.line([(w * .4, h * (.76 + j * .06)), (w * .6, h * (.76 + j * .06))], INKP, 3)
    return art(('hook', size), size, size, fn, glow=6)

def o_eye(size):
    def fn(d, w, h):
        d.chord([w * .05, h * .2, w * .95, h * 1.1], 200, 340, fill=WH)
        d.chord([w * .05, h * -.1, w * .95, h * .8], 20, 160, fill=WH)
        d.circ(w / 2, h / 2, h * .2, fill=P); d.circ(w / 2, h / 2, h * .09, fill=(20, 10, 40))
    return art(('eye', size), size, int(size * .62), fn, glow=6)

def o_hand(size):
    def fn(d, w, h):
        d.rect([w * .05, h * .4, w * .48, h * .66], fill=WH, r=h * .1)
        d.rect([w * .52, h * .4, w * .95, h * .66], fill=P, r=h * .1)
        d.ell([w * .34, h * .32, w * .66, h * .74], fill=PL)
    return art(('shake', size), size, int(size * .7), fn, glow=6)

def o_cap(size):
    def fn(d, w, h):
        d.poly([(w * .5, h * .1), (w * .98, h * .35), (w * .5, h * .6), (w * .02, h * .35)], fill=P)
        d.rect([w * .25, h * .45, w * .75, h * .72], fill=PD, r=6)
        d.line([(w * .85, h * .38), (w * .88, h * .8)], WH, 4); d.circ(w * .88, h * .84, 7, fill=WH)
    return art(('cap', size), size, int(size * .85), fn, glow=8)

def o_wallet(size):
    def fn(d, w, h):
        d.rect([w * .08, h * .25, w * .92, h * .85], fill=(40, 20, 70), outline=WH, w=4, r=12)
        d.rect([w * .6, h * .45, w * .95, h * .65], fill=P, r=8); d.circ(w * .7, h * .55, 6, fill=WH)
        d.line([(w * .2, h * .18), (w * .3, h * .08)], (255, 255, 255, 120), 3); d.line([(w * .4, h * .16), (w * .4, h * .04)], (255, 255, 255, 120), 3)
    return art(('wallet', size), size, size, fn, glow=6)

def o_cert(size, txt='CA'):
    def fn(d, w, h):
        d.rect([4, h * .1, w - 4, h * .9], fill=PAPER, outline=P, w=5, r=6)
        d.text((w / 2, h * .36), txt, h * .2, INKP)
        d.line([(w * .2, h * .58), (w * .8, h * .58)], (190, 170, 220), 4)
        d.circ(w * .76, h * .74, h * .1, fill=P); d.poly([(w * .72, h * .8), (w * .7, h * .95), (w * .76, h * .9), (w * .82, h * .95), (w * .8, h * .8)], fill=P)
    return art(('cert', size, txt), size, int(size * .75), fn, glow=8)

def o_coin(size):
    def fn(d, w, h):
        d.circ(w / 2, h / 2, w / 2 - 3, fill=P, outline=PL, w=4)
        d.circ(w / 2, h / 2, w / 2 - 12, outline=(255, 255, 255, 120), w=2)
        d.text((w / 2, h / 2 + 2), '₹', w * .5, WH, f=lambda s: font('DMSerifDisplay-Regular.ttf', s) if False else mont(s, 'Bold'))
    return art(('coin', size), size, size, fn, glow=6)

def o_book(size, halo=False):
    def fn(d, w, h):
        if halo: d.ell([w * .25, h * .02, w * .75, h * .18], outline=PL, w=6)
        d.poly([(w * .5, h * .35), (w * .05, h * .25), (w * .05, h * .85), (w * .5, h * .95)], fill=PAPER)
        d.poly([(w * .5, h * .35), (w * .95, h * .25), (w * .95, h * .85), (w * .5, h * .95)], fill=(225, 214, 245))
        for j in range(4):
            y = h * (.42 + j * .1)
            d.line([(w * .12, y - 6), (w * .42, y + 2)], (180, 160, 215), 3); d.line([(w * .58, y + 2), (w * .88, y - 6)], (180, 160, 215), 3)
        d.line([(w * .5, h * .35), (w * .5, h * .95)], P, 4)
    return art(('book', size, halo), size, size, fn, glow=8)

def o_briefcase(size, label='AUDIT'):
    def fn(d, w, h):
        d.rect([w * .36, h * .12, w * .64, h * .3], outline=WH, w=6, r=8)
        d.rect([w * .06, h * .26, w * .94, h * .9], fill=PD, outline=WH, w=4, r=14)
        d.rect([w * .2, h * .48, w * .8, h * .64], fill=WH, r=6); d.text((w * .5, h * .56), label, h * .1, PD)
    return art(('brief', size, label), size, size, fn, glow=8)

def o_jar(size, label='FEES'):
    def fn(d, w, h):
        d.rect([w * .3, h * .04, w * .7, h * .16], fill=PL, r=6)
        d.rect([w * .14, h * .16, w * .86, h * .96], fill=(255, 255, 255, 40), outline=WH, w=5, r=w * .16)
        for i, (x, y) in enumerate(((.35, .82), (.55, .84), (.45, .7), (.65, .72), (.32, .62), (.52, .58))):
            d.circ(w * x, h * y, w * .1, fill=P, outline=PL, w=2)
        d.rect([w * .22, h * .3, w * .78, h * .46], fill=WH, r=8); d.text((w * .5, h * .38), label, h * .1, PD)
    return art(('jar', size, label), size, size, fn, glow=10)

def o_camera(size, rec=False):
    def fn(d, w, h):
        d.rect([w * .08, h * .3, w * .7, h * .78], fill=(40, 20, 70), outline=WH, w=4, r=12)
        d.poly([(w * .7, h * .45), (w * .94, h * .32), (w * .94, h * .76), (w * .7, h * .63)], fill=P)
        d.circ(w * .25, h * .2, h * .11, outline=WH, w=4); d.circ(w * .5, h * .2, h * .11, outline=WH, w=4)
    return art(('cam', size), size, size, fn, glow=6)

def o_team(size):
    def fn(d, w, h):
        person(d, w * .27, h * .18, w * .32, fill=PL); person(d, w * .73, h * .18, w * .32, fill=PL)
        person(d, w * .5, h * .05, w * .4, fill=WH)
    return art(('team', size), size, size, fn, glow=6)

def o_printer(size):
    def fn(d, w, h):
        d.rect([w * .25, h * .08, w * .75, h * .36], fill=PAPER, r=4)
        d.rect([w * .08, h * .32, w * .92, h * .72], fill=PD, outline=WH, w=4, r=12)
        d.rect([w * .25, h * .6, w * .75, h * .95], fill=PAPER, r=4)
        for j in range(3): d.line([(w * .32, h * (.72 + j * .07)), (w * .68, h * (.72 + j * .07))], INKP, 3)
        d.circ(w * .8, h * .44, 5, fill=WH)
    return art(('printer', size), size, size, fn, glow=6)

def o_house(size):
    def fn(d, w, h):
        d.poly([(w * .5, h * .06), (w * .95, h * .46), (w * .05, h * .46)], fill=P)
        d.rect([w * .16, h * .44, w * .84, h * .94], fill=(40, 20, 70), outline=WH, w=4)
        d.rect([w * .42, h * .62, w * .58, h * .94], fill=PL)
        d.rect([w * .22, h * .54, w * .36, h * .68], fill=(255, 255, 255, 140))
    return art(('house', size), size, size, fn, glow=6)

def o_mega(size):
    def fn(d, w, h):
        d.poly([(w * .2, h * .38), (w * .75, h * .1), (w * .75, h * .9), (w * .2, h * .62)], fill=P)
        d.rect([w * .08, h * .36, w * .24, h * .64], fill=WH, r=6)
        d.line([(w * .3, h * .62), (w * .36, h * .86)], WH, 7)
        for i in range(3): d.arc([w * (.7 - i * .02), h * (.3 - i * .1), w * (.95 + i * .04), h * (.7 + i * .1)], -40, 40, PL, 4)
    return art(('mega', size), size, size, fn, glow=8)

def o_lock(size, open_=False):
    def fn(d, w, h):
        if open_: d.arc([w * .28, h * .02, w * .72, h * .55], 180, 330, WH, 8)
        else: d.arc([w * .28, h * .08, w * .72, h * .55], 180, 360, WH, 8)
        d.rect([w * .18, h * .4, w * .82, h * .95], fill=P, r=12)
        d.circ(w * .5, h * .62, w * .07, fill=WH); d.rect([w * .47, h * .62, w * .53, h * .8], fill=WH)
    return art(('lock', size, open_), size, size, fn, glow=8)

def o_door(size, openness=1.0):
    def fn(d, w, h):
        d.rect([w * .2, h * .05, w * .8, h * .98], fill=(255, 255, 255, 230))
        dw = w * .6 * (1 - 0.75 * openness)
        d.poly([(w * .2, h * .05), (w * .2 + dw, h * (.05 + .06 * openness)), (w * .2 + dw, h * (.98 - .06 * openness)), (w * .2, h * .98)], fill=PD)
        d.rect([w * .16, h * .02, w * .84, h * .05], fill=WH)
    return art(('door', size, round(openness, 2)), size, size, fn, glow=14)

def o_bulb(size):
    def fn(d, w, h):
        d.circ(w * .5, h * .4, w * .3, fill=PL)
        d.rect([w * .38, h * .68, w * .62, h * .86], fill=WH, r=4)
        for a in range(0, 360, 45):
            r1, r2 = w * .38, w * .46
            d.line([(w * .5 + r1 * math.cos(math.radians(a)), h * .4 + r1 * math.sin(math.radians(a))),
                    (w * .5 + r2 * math.cos(math.radians(a)), h * .4 + r2 * math.sin(math.radians(a)))], P, 4)
    return art(('bulb', size), size, size, fn, glow=12)

def o_steps(size):
    def fn(d, w, h):
        d.rect([w * .12, h * .05, w * .88, h * .95], fill=PAPER, r=8)
        for i in range(4):
            y = h * (.78 - i * .18); x = w * (.2 + i * .14)
            d.rect([x, y, x + w * .2, y + h * .1], fill=P if i == 3 else (200, 180, 235), r=3)
            d.text((x + w * .1, y + h * .05), str(i + 1), h * .07, WH)
    return art(('steps', size), size, size, fn, glow=6)

def o_crowd(w, h, n=14, fill=PL, seed=1):
    def fn(d, W_, H_):
        rnd = random.Random(seed)
        cols = int(math.ceil(n / 2))
        for i in range(n):
            row = i // cols; col = i % cols
            x = W_ * (col + 0.5 + 0.5 * row) / (cols + 0.5); s = H_ * .42
            person(d, x, H_ * .05 + row * H_ * .45, s, fill=fill if (i * 7) % 5 else WH)
    return art(('crowd', w, h, n, fill, seed), w, h, fn)

def o_magnifier(size):
    def fn(d, w, h):
        d.circ(w * .4, h * .4, w * .3, fill=(255, 255, 255, 40), outline=WH, w=8)
        d.line([(w * .62, h * .62), (w * .92, h * .92)], P, w * .1)
    return art(('mag', size), size, size, fn, glow=8)

def o_finger(size):
    def fn(d, w, h):
        d.rect([w * .1, h * .4, w * .55, h * .8], fill=WH, r=h * .12)
        d.rect([w * .45, h * .42, w * .95, h * .54], fill=WH, r=h * .06)
        for j in range(3): d.rect([w * .2, h * (.56 + j * .08), w * .5, h * (.62 + j * .08)], fill=PL, r=4)
    return art(('finger', size), size, size, fn, glow=6)

def o_shield(size):
    def fn(d, w, h):
        d.poly([(w * .5, h * .04), (w * .92, h * .18), (w * .86, h * .6), (w * .5, h * .96), (w * .14, h * .6), (w * .08, h * .18)], fill=P)
        d.line([(w * .3, h * .5), (w * .45, h * .65), (w * .72, h * .35)], WH, 8)
    return art(('shield', size), size, size, fn, glow=8)

def o_thumb(w, h, txt='!!'):
    def fn(d, W_, H_):
        d.rect([3, 3, W_ - 3, H_ - 3], fill=(36, 18, 64), outline=WH, w=3, r=12)
        person(d, W_ * .28, H_ * .2, H_ * .55, fill=PL); person(d, W_ * .72, H_ * .2, H_ * .55, fill=PL)
        d.rect([W_ * .1, H_ * .62, W_ * .9, H_ * .86], fill=(10, 5, 20), r=6)
        d.text((W_ / 2, H_ * .74), '#@%! ' * 2, H_ * .13, P)
    return art(('thumb', w, h, txt), w, h, fn, glow=6)

def o_mask(size):
    def fn(d, w, h):
        d.chord([w * .1, h * -.2, w * .9, h * .95], 0, 180, fill=WH)
        d.rect([w * .1, h * .05, w * .9, h * .38], fill=WH, r=w * .1)
        d.ell([w * .25, h * .3, w * .42, h * .42], fill=(20, 10, 40)); d.ell([w * .58, h * .3, w * .75, h * .42], fill=(20, 10, 40))
        d.arc([w * .3, h * .5, w * .7, h * .8], 20, 160, P, 6)
    return art(('mask', size), size, size, fn, glow=8)

def o_moneybag(size):
    def fn(d, w, h):
        d.ell([w * .12, h * .3, w * .88, h * .98], fill=P)
        d.poly([(w * .36, h * .12), (w * .64, h * .12), (w * .58, h * .34), (w * .42, h * .34)], fill=PD)
        d.text((w * .5, h * .66), '₹', h * .32, WH, f=lambda s: mont(s, 'Bold'))
    return art(('bag', size), size, size, fn, glow=8)

def o_frame(size, fill_amt=1.0):
    def fn(d, w, h):
        d.rect([4, 4, w - 4, h - 4], fill=(30, 15, 56), outline=PL, w=10, r=4)
        person(d, w / 2, h * .2, h * .62, fill=WH)
        d.poly([(w * .36, h * .2), (w * .42, h * .08), (w * .5, h * .16), (w * .58, h * .08), (w * .64, h * .2)], fill=P)
    return art(('frame', size), size, int(size * 1.2), fn, glow=8)

def o_phone(w, h, inner=None):
    def fn(d, W_, H_):
        d.rect([3, 3, W_ - 3, H_ - 3], fill=(20, 10, 40), outline=WH, w=5, r=26)
        d.rect([W_ * .38, 14, W_ * .62, 22], fill=(255, 255, 255, 120), r=4)
        if inner: inner(d, W_, H_)
    return art(('phone', w, h, inner.__name__ if inner else ''), w, h, fn, glow=8)

def o_envelope(size):
    def fn(d, w, h):
        d.rect([4, h * .2, w - 4, h * .88], fill=PAPER, r=8)
        d.poly([(4, h * .22), (w / 2, h * .58), (w - 4, h * .22)], fill=(215, 200, 240))
        d.circ(w * .8, h * .78, h * .14, fill=P); d.text((w * .8, h * .79), '₹', h * .16, WH, f=lambda s: mont(s, 'Bold'))
    return art(('env', size), size, size, fn, glow=6)

def o_thumbs(size, up=True):
    def fn(d, w, h):
        d.rect([w * .1, h * .45, w * .3, h * .92], fill=WH, r=6)
        d.rect([w * .34, h * .45, w * .85, h * .92], fill=P if up else PD, r=14)
        d.rect([w * .4, h * .1, w * .6, h * .55], fill=P if up else PD, r=10)
    im = art(('thumbs', size, up), size, size, fn, glow=6)
    return im if up else im.rotate(180)

def o_gift(size):
    def fn(d, w, h):
        d.rect([w * .1, h * .4, w * .9, h * .95], fill=P, r=8); d.rect([w * .05, h * .28, w * .95, h * .44], fill=PM, r=6)
        d.rect([w * .44, h * .28, w * .56, h * .95], fill=WH)
        d.ell([w * .26, h * .08, w * .5, h * .3], outline=WH, w=6); d.ell([w * .5, h * .08, w * .74, h * .3], outline=WH, w=6)
    return art(('gift', size), size, size, fn, glow=8)

def o_building(size, letter='A'):
    def fn(d, w, h):
        d.poly([(w * .5, h * .05), (w * .95, h * .3), (w * .05, h * .3)], fill=P)
        d.rect([w * .1, h * .3, w * .9, h * .9], fill=(40, 20, 70), outline=WH, w=3)
        for i in range(4): d.rect([w * (.18 + i * .18), h * .36, w * (.26 + i * .18), h * .84], fill=PL)
        d.rect([w * .05, h * .9, w * .95, h * .97], fill=WH)
        d.circ(w * .5, h * .2, h * .06, fill=WH); d.text((w * .5, h * .2), letter, h * .08, PD)
    return art(('bld', size, letter), size, size, fn, glow=6)

def o_gauge(size):
    def fn(d, w, h):
        d.arc([w * .08, h * .12, w * .92, h * .96], 180, 360, (255, 255, 255, 80), 18)
    return art(('gauge', size), size, int(size * .6), fn)

def o_ban(size):
    def fn(d, w, h):
        d.circ(w / 2, h / 2, w / 2 - 8, outline=WH, w=14)
        d.line([(w * .2, h * .2), (w * .8, h * .8)], WH, 14)
    return art(('ban', size), size, size, fn, glow=10)

def o_key(size):
    def fn(d, w, h):
        d.circ(w * .28, h * .5, h * .28, outline=WH, w=10)
        d.line([(w * .5, h * .5), (w * .92, h * .5)], WH, 10)
        d.line([(w * .78, h * .5), (w * .78, h * .72)], WH, 8); d.line([(w * .88, h * .5), (w * .88, h * .68)], WH, 8)
    return art(('key', size), size, int(size * .55), fn, glow=10)

def o_piece(size, side='L', label='', active=True):
    """Jigsaw piece with a knob on the right (L) or a socket on the left (R)."""
    def fn(d, w, h):
        col = P if active else (90, 60, 140)
        d.rect([w * .12, h * .1, w * .88, h * .9], fill=col, r=12)
        if side == 'L': d.circ(w * .94, h * .5, h * .13, fill=col)
        else: d.circ(w * .06, h * .5, h * .14, fill=(0, 0, 0, 0))
        if label: d.text((w * .5, h * .5), label, h * .16, WH)
    im = art(('piece', size, side, label, active), size, int(size * .8), fn, glow=10)
    if side == 'R':
        im = im.copy(); a = np.array(im)
        yy, xx = np.mgrid[0:im.height, 0:im.width]
        cx = im.width * .06 + 0; m = (xx - (im.width - size) / 2 - size * .06) ** 2 + (yy - im.height / 2) ** 2 < (im.height * .14) ** 2
        a[m, 3] = 0; im = Image.fromarray(a)
    return im

def o_calendar(size, txt='EXAM'):
    def fn(d, w, h):
        d.rect([w * .08, h * .14, w * .92, h * .94], fill=PAPER, r=10)
        d.rect([w * .08, h * .14, w * .92, h * .34], fill=P, r=10)
        d.text((w * .5, h * .24), txt, h * .11, WH)
        for i in range(3):
            for j in range(4):
                d.rect([w * (.16 + j * .19), h * (.42 + i * .16), w * (.28 + j * .19), h * (.52 + i * .16)], fill=(200, 180, 235) if (i, j) != (2, 3) else P, r=3)
        d.line([(w * .3, h * .06), (w * .3, h * .2)], WH, 6); d.line([(w * .7, h * .06), (w * .7, h * .2)], WH, 6)
    return art(('cal', size, txt), size, size, fn, glow=6)

def o_glove(size, flip=False):
    def fn(d, w, h):
        d.ell([w * .1, h * .1, w * .82, h * .72], fill=P)
        d.ell([w * .02, h * .3, w * .32, h * .62], fill=PM)
        d.rect([w * .3, h * .62, w * .72, h * .92], fill=WH, r=8)
    im = art(('glove', size), size, size, fn, glow=8)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def o_trophy(size):
    def fn(d, w, h):
        d.chord([w * .2, h * -.2, w * .8, h * .62], 0, 180, fill=P)
        d.arc([w * .06, h * .1, w * .34, h * .44], 90, 270, WH, 6); d.arc([w * .66, h * .1, w * .94, h * .44], 270, 90, WH, 6)
        d.rect([w * .44, h * .55, w * .56, h * .78], fill=PL)
        d.rect([w * .28, h * .78, w * .72, h * .92], fill=WH, r=4)
        d.poly(star_pts(w * .5, h * .2, h * .1, h * .045), fill=WH)
    return art(('trophy', size), size, size, fn, glow=12)

def o_scale_base(size):
    def fn(d, w, h):
        d.poly([(w * .5, h * .2), (w * .42, h * .92), (w * .58, h * .92)], fill=PL)
        d.rect([w * .3, h * .9, w * .7, h * .97], fill=WH, r=4)
    return art(('scalebase', size), size, size, fn)

def draw_balance(c, x, y, size, ang, left='', right='', lcol=P, rcol=P, img_l=None, img_r=None):
    """Balance scale with a tilting beam (ang in degrees, + = right side down)."""
    put(c, o_scale_base(size), x, y + size * 0.1, anchor='c')
    d = ImageDraw.Draw(c)
    a = math.radians(ang); L = size * 0.46
    x1, y1 = x - L * math.cos(a), y - size * 0.3 - L * math.sin(a)
    x2, y2 = x + L * math.cos(a), y - size * 0.3 + L * math.sin(a)
    d.line([(x1, y1), (x2, y2)], fill=WH, width=8)
    d.ellipse([x - 10, y - size * .3 - 10, x + 10, y - size * .3 + 10], fill=P)
    for px, py, lab, col, im in ((x1, y1, left, lcol, img_l), (x2, y2, right, rcol, img_r)):
        d.line([(px, py), (px - 50, py + 90)], fill=(255, 255, 255, 160), width=3); d.line([(px, py), (px + 50, py + 90)], fill=(255, 255, 255, 160), width=3)
        d.chord([px - 70, py + 60, px + 70, py + 120], 0, 180, fill=col + (255,))
        if im is not None: put(c, im, px, py + 50, anchor='c')
        if lab:
            li = label(lab, 26, WH, f=lambda s: mont(s, 'ExtraBold')); put(c, li, px, py + 140, anchor='c')

def draw_funnel(c, x, y, w, h, lt):
    def fn(d, W_, H_):
        d.poly([(4, 4), (W_ - 4, 4), (W_ * .6, H_ * .62), (W_ * .6, H_ - 4), (W_ * .4, H_ - 4), (W_ * .4, H_ * .62)],
               fill=(176, 102, 255, 70), outline=WH, w=4)
        d.ell([4, -14, W_ - 4, 22], outline=WH, w=4)
    put(c, art(('funnel', w, h), w, h, fn, glow=10), x, y, anchor='c')
    d = ImageDraw.Draw(c); rnd = random.Random(4)
    for i in range(16):
        ph = (lt * 0.5 + i / 16) % 1
        px = x + (rnd.uniform(-0.4, 0.4) * w) * (1 - min(1, ph / 0.62)) ; py = y - h / 2 + ph * h
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(PL if i % 3 else WH) + (200,))

def ring_people(c, cx, cy, R, n, lt, size=70, fill=PL, k=0):
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n + lt * 0.08
        im = o_person(size, fill)
        pop(c, im, cx + R * math.cos(a), cy + R * math.sin(a), lt, k + 0.08 * i, fl=False)

def counter_img(v, size=90, col=WH):
    im, p = text_img(v, blk(size), col); return im

def inr(n): return r.inr(n)
