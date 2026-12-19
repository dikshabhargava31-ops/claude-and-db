"""Teacher vs Teacher, purple long-form style (EDITING_STYLE_GUIDE): virtual study room, Sir keyed in front,
layouts R / L / C / C2 / F with 0.6 s eased moves and an iris into full-screen graphics, literal objects in
neon purple + white, word-synced, designed SFX. Timeline = render2's v3 timeline (raw take, pause cuts only)."""
import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import uniform_filter, gaussian_filter
sys.argv, _argv = ['x'], sys.argv
import render2 as r
sys.argv = _argv
W, H, FPS = r.W, r.H, r.FPS
TOTAL, T, O, raw_time, Reader = r.TOTAL, r.T, r.O, r.raw_time, r.Reader
text_img, put, font, mont = r.text_img, r.put, r.font, r.mont
ease, ramp = r.ease, r.ramp

P = (176, 102, 255)      # neon purple
PD = (109, 40, 217)      # deep violet
PM = (147, 51, 234)
PL = (233, 213, 255)     # lavender
WH = (255, 255, 255)
SW = (236, 232, 246)     # soft white
PAPER = (246, 242, 252)
INKP = (90, 40, 170)     # purple ink on paper
def play(size): return font('PlayfairDisplay-Italic.ttf', size, 'Medium Italic')
def cav(size): return font('Caveat.ttf', size, 'Bold')
def blk(size): return mont(size, 'Black')

def eback(x):
    x = min(max(x, 0), 1); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def einout(x):
    x = min(max(x, 0), 1); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2

# ---------------------------------------------------------------- supersampled drawing
class SD:
    def __init__(s, im, k=3): s.d = ImageDraw.Draw(im); s.k = k; s.im = im
    def _b(s, b): return [v * s.k for v in b]
    def rect(s, b, fill=None, outline=None, w=0, r=0):
        if r: s.d.rounded_rectangle(s._b(b), radius=r * s.k, fill=fill, outline=outline, width=int(w * s.k))
        else: s.d.rectangle(s._b(b), fill=fill, outline=outline, width=int(w * s.k))
    def ell(s, b, fill=None, outline=None, w=0): s.d.ellipse(s._b(b), fill=fill, outline=outline, width=int(w * s.k))
    def circ(s, x, y, rr, **kw): s.ell([x - rr, y - rr, x + rr, y + rr], **kw)
    def line(s, pts, fill=WH, w=4, caps=True):
        q = [(x * s.k, y * s.k) for x, y in pts]
        s.d.line(q, fill=fill, width=int(w * s.k), joint='curve')
        if caps:
            for x, y in (q[0], q[-1]):
                rr = w * s.k / 2; s.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=fill)
    def poly(s, pts, fill=None, outline=None, w=0):
        s.d.polygon([(x * s.k, y * s.k) for x, y in pts], fill=fill, outline=outline, width=int(w * s.k) if w else 1)
    def arc(s, b, a0, a1, fill=WH, w=4): s.d.arc(s._b(b), a0, a1, fill=fill, width=int(w * s.k))
    def pie(s, b, a0, a1, fill): s.d.pieslice(s._b(b), a0, a1, fill=fill)
    def chord(s, b, a0, a1, fill=None, outline=None, w=0): s.d.chord(s._b(b), a0, a1, fill=fill, outline=outline, width=int(w * s.k))
    def text(s, xy, txt, size, fill=WH, f=None, anchor='mm'):
        f = f or blk
        s.d.text((xy[0] * s.k, xy[1] * s.k), txt, font=f(int(size * s.k)), fill=fill, anchor=anchor)

_art = {}
def art(key, w, h, fn, glow=0):
    """Cached RGBA image w x h drawn by fn(SD, w, h) at 3x, optional purple glow."""
    if key in _art: return _art[key]
    pad = glow * 3 if glow else 0
    im = Image.new('RGBA', ((w + 2 * pad) * 3, (h + 2 * pad) * 3), (0, 0, 0, 0))
    sd = SD(im); sd.ox = pad
    if pad:
        sub = Image.new('RGBA', (w * 3, h * 3), (0, 0, 0, 0)); fn(SD(sub), w, h); im.alpha_composite(sub, (pad * 3, pad * 3))
    else:
        fn(sd, w, h)
    im = im.resize((w + 2 * pad, h + 2 * pad), Image.LANCZOS)
    if glow:
        a = im.getchannel('A').filter(ImageFilter.GaussianBlur(glow))
        g = Image.new('RGBA', im.size, P + (0,)); g.putalpha(a.point(lambda v: int(v * 0.6)))
        g.alpha_composite(im); im = g
    _art[key] = im
    return im

def person(d, cx, top, s, fill=WH, outline=None, w=0):
    hr = s * 0.2
    d.ell([cx - hr, top, cx + hr, top + 2 * hr], fill=fill, outline=outline, w=w)
    bt = top + 2 * hr + s * 0.05
    d.chord([cx - s * 0.42, bt, cx + s * 0.42, bt + s * 1.3], 180, 360, fill=fill, outline=outline, w=w)

def glass(w, h, active=False, r=24, alpha=1.0):
    def fn(d, w_, h_):
        m = 24
        for i in range(h_ - 2 * m):
            a = int((38 - 22 * i / (h_ - 2 * m)) * alpha)
            d.d.line([((m + 2) * 3, (m + i) * 3), ((w_ - m - 2) * 3, (m + i) * 3)], fill=(255, 255, 255, a), width=3)
        d.rect([m, m, w_ - m, h_ - m], outline=(P + (230,)) if active else (255, 255, 255, int(80 * alpha)), w=3 if active else 2, r=r)
    key = ('glass', w, h, active, r, alpha)
    if key not in _art:
        base = art(key + ('b',), w + 48, h + 48, fn)
        sh = Image.new('RGBA', base.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 110), [30, 40, base.width - 30, base.height - 14])
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        if active:
            gl = Image.new('RGBA', base.size, P + (0,)); m = base.getchannel('A').filter(ImageFilter.GaussianBlur(10))
            gl.putalpha(m.point(lambda v: int(v * 0.5))); sh.alpha_composite(gl)
        sh.alpha_composite(base); _art[key] = sh
    return _art[key]

def chip(txt, size=30, active=True, icon=None):
    key = ('chip', txt, size, active)
    if key in _art: return _art[key]
    f = mont(size, 'ExtraBold'); tw = int(f.getlength(txt)); h = int(size * 2.1); w = tw + int(size * 1.6)
    def fn(d, w_, h_):
        d.rect([3, 3, w_ - 3, h_ - 3], fill=(32, 16, 58, 225), outline=P if active else (255, 255, 255, 120), w=3, r=h_ / 2)
        d.text((w_ / 2, h_ / 2 + 1), txt, size, WH, f=lambda s: mont(s, 'ExtraBold'))
    return art(key, w, h, fn, glow=8 if active else 0)

_tt = {}
def title_img(words, size, kw=(), lead=None, lead_size=None, maxw=1700, color=WH):
    """One-line Montserrat Black title, keyword(s) purple; optional italic lead-in above."""
    key = (words, size, tuple(kw), lead, maxw)
    if key in _tt: return _tt[key]
    while blk(size).getlength(words) > maxw and size > 30: size -= 4
    f = blk(size); parts = words.split(' ')
    ims = []
    for p_ in parts:
        col = P if p_.strip('.,?!:') .upper() in [k.upper() for k in kw] else color
        im, pad = text_img(p_, f, col, glow=10 if col == P else 0)
        ims.append((im, pad))
    sp = f.getlength(' ')
    tw = int(sum(im.width - 2 * pd for im, pd in ims) + sp * (len(ims) - 1)) + 80
    asc, desc = f.getmetrics(); th = asc + desc
    ls = lead_size or int(size * 0.42)
    lh = int(ls * 1.5) if lead else 0
    out = Image.new('RGBA', (max(tw, int(play(ls).getlength(lead or '')) + 80), th + lh + 80), (0, 0, 0, 0))
    if lead:
        li, lp = text_img(lead, play(ls), SW); out.alpha_composite(li, ((out.width - li.width) // 2, 40 - lp))
    x = (out.width - tw) // 2 + 40
    for im, pd in ims:
        out.alpha_composite(im, (int(x - pd), 40 + lh - pd)); x += im.width - 2 * pd + sp
    _tt[key] = out
    return out

def shimmer(im, ph):
    """White highlight band sweeping across an image (ph 0..1)."""
    if ph <= 0 or ph >= 1: return im
    w, h = im.size
    xs = np.arange(w)[None, :] - (ph * 1.6 - 0.3) * w - np.arange(h)[:, None] * 0.4
    band = np.clip(1 - np.abs(xs) / (w * 0.08), 0, 1)
    a = np.asarray(im, np.float32)
    a[..., :3] = a[..., :3] + (255 - a[..., :3]) * band[..., None] * 0.85
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

# ---------------------------------------------------------------- animation helpers
def pop(c, im, x, y, lt, k, o=1.0, dur=0.42, anchor='c', back=True, fl=True, slide=0, rot=0, sc=1.0):
    if lt < k: return 0
    u = (lt - k) / dur
    a = ease(u) * o
    if a <= 0.01: return 0
    s = (0.92 + 0.08 * (eback(u) if back else ease(u))) * sc
    yy = y + (4 * math.sin((lt + x * 0.01) * 1.6) if fl else 0)
    xx = x + slide * (1 - ease(u))
    put(c, im, xx, yy, alpha=a, scale=s, anchor=anchor, rot=rot)
    return a

def slam(c, im, x, y, lt, k, o=1.0, rot=0):
    if lt < k: return
    u = (lt - k) / 0.2
    put(c, im, x, y, alpha=ease(u) * o, scale=1.5 - 0.5 * ease(u), anchor='c', rot=rot)

def fadeout(lt, dur, d=0.25): return 1 - ramp(lt, dur - d, d)

def xmark(size, col=WH):
    return art(('x', size, col), size, size, lambda d, w, h: (d.line([(w * .15, h * .15), (w * .85, h * .85)], col, w * .12),
                                                                d.line([(w * .85, h * .15), (w * .15, h * .85)], col, w * .12)))
def tick(size):
    def fn(d, w, h):
        d.circ(w / 2, h / 2, w / 2 - 2, fill=P)
        d.line([(w * .28, h * .52), (w * .44, h * .68), (w * .73, h * .34)], WH, w * .1)
    return art(('tick', size), size, size, fn, glow=6)

def qmark(size, col=P):
    return art(('q', size, col), size, int(size * 1.3), lambda d, w, h: d.text((w / 2, h / 2), '?', h * 0.95, col), glow=8)

def label(txt, size=30, col=WH, f=None, track=0):
    im, p = text_img(txt, (f or (lambda s: mont(s, 'Bold')))(size), col, track=track); return im

def italic(txt, size=40, col=SW):
    im, p = text_img(txt, play(size), col); return im

# ---------------------------------------------------------------- scenes, layouts, sfx
SCENES = []   # (t0, t1, layout, fn)
SFX = []      # (time, kind, pan)
def scene(t0, t1, layout):
    def deco(fn): SCENES.append([t0, t1, layout, fn]); return fn
    return deco
def cue(t, kind='tick', pan=0.0): SFX.append((t, kind, pan)); return t
def at(phrase, kind='tick', n=1, k=0, d=0.0, pan=0.0):
    t = T(phrase, n, k) + d
    if kind: cue(t, kind, pan)
    return t

ZX = {'R': 440, 'L': 1480}
LZ, RZ = 330, 1590
POS = {'R': (1390, 0.95), 'L': (550, 0.95), 'C': (960, 0.92), 'C2': (960, 0.85)}

def build_shots():
    SCENES.sort(key=lambda s: s[0])
    for a, b in zip(SCENES, SCENES[1:]):
        if b[0] < a[1]: a[1] = b[0]
    shots, t = [], 0.0
    for s0, s1, lay, fn in SCENES:
        if s0 > t + 0.05: shots.append((t, s0, 'C'))
        shots.append((s0, s1, lay)); t = s1
    if t < TOTAL: shots.append((t, TOTAL + 5, 'C'))
    merged = []
    for s in shots:
        if merged and merged[-1][2] == s[2]: merged[-1] = (merged[-1][0], s[1], s[2])
        else: merged.append(s)
    return merged

def lay_at(t, shots):
    for i, (s0, s1, l) in enumerate(shots):
        if s0 <= t < s1:
            if i + 1 < len(shots) and t > s1 - 0.3:
                return l, shots[i + 1][2], einout((t - (s1 - 0.3)) / 0.6)
            if i > 0 and t < s0 + 0.3:
                return shots[i - 1][2], l, einout((t - (s0 - 0.3)) / 0.6)
            return l, l, 1.0
    return 'C', 'C', 1.0

# ---------------------------------------------------------------- background room
def build_room(seed=11):
    RW, RH = 2240, 1240
    rnd = random.Random(seed)
    y = np.linspace(0, 1, RH)[:, None, None]
    base = np.array([14, 8, 28], np.float32) * (1 - y) + np.array([30, 16, 50], np.float32) * y
    img = Image.fromarray(np.repeat(base, RW, 1).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img)
    # window with city bokeh
    wx0, wx1, wy0, wy1 = 790, 1450, 150, 800
    win = Image.new('RGBA', (wx1 - wx0, wy1 - wy0), (0, 0, 0, 0))
    wa = np.zeros((wy1 - wy0, wx1 - wx0, 3), np.float32)
    yy = np.linspace(0, 1, wy1 - wy0)[:, None]
    wa[:] = (np.array([22, 12, 52]) * (1 - yy[..., None]) + np.array([70, 36, 120]) * yy[..., None])
    win = Image.fromarray(wa.astype(np.uint8)).convert('RGBA')
    bk = Image.new('RGBA', win.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(bk)
    for i in range(90):
        x = rnd.uniform(0, win.width); y_ = rnd.uniform(win.height * 0.35, win.height)
        rr = rnd.uniform(5, 26); col = rnd.choice([PL, P, WH, (150, 110, 230), (200, 160, 255)])
        bd.ellipse([x - rr, y_ - rr, x + rr, y_ + rr], fill=col + (int(rnd.uniform(60, 190)),))
    for i in range(14):   # far building silhouettes
        bx = rnd.uniform(-40, win.width); bw = rnd.uniform(50, 120); bh = rnd.uniform(120, 330)
        bd.rectangle([bx, win.height - bh, bx + bw, win.height], fill=(16, 8, 34, 200))
    bk = bk.filter(ImageFilter.GaussianBlur(5)); win.alpha_composite(bk)
    img.alpha_composite(win, (wx0, wy0))
    fr = (10, 5, 20, 255)
    d.rectangle([wx0 - 18, wy0 - 18, wx1 + 18, wy0], fill=fr); d.rectangle([wx0 - 18, wy1, wx1 + 18, wy1 + 26], fill=fr)
    d.rectangle([wx0 - 18, wy0, wx0, wy1], fill=fr); d.rectangle([wx1, wy0, wx1 + 18, wy1], fill=fr)
    d.rectangle([(wx0 + wx1) // 2 - 7, wy0, (wx0 + wx1) // 2 + 7, wy1], fill=fr)
    d.rectangle([wx0, wy0 + 260, wx1, wy0 + 272], fill=fr)
    # bookshelves both sides
    for sx0, sx1 in ((0, 680), (1560, RW)):
        d.rectangle([sx0, 60, sx1, RH], fill=(12, 7, 22, 255))
        for sy in range(80, RH - 100, 200):
            x = sx0 + 24
            while x < sx1 - 40:
                bw = rnd.randint(16, 40); bh = rnd.randint(120, 172)
                if rnd.random() < 0.08: x += rnd.randint(20, 60); continue
                v = rnd.uniform(0.25, 0.75)
                col = (int(60 + 80 * v), int(30 + 40 * v), int(90 + 110 * v), 255)
                lean = rnd.random() < 0.06
                if lean:
                    d.polygon([(x, sy + 186), (x + bw, sy + 186), (x + bw + 30, sy + 186 - bh), (x + 30, sy + 186 - bh)], fill=col); x += 34
                else:
                    d.rectangle([x, sy + 186 - bh, x + bw, sy + 186], fill=col)
                    d.rectangle([x + 3, sy + 186 - bh + 14, x + bw - 3, sy + 186 - bh + 18], fill=(230, 210, 255, 90))
                x += bw + rnd.randint(1, 4)
            d.rectangle([sx0, sy + 186, sx1, sy + 200], fill=(40, 22, 66, 255))
    d.rectangle([0, RH - 190, RW, RH], fill=(18, 10, 32, 255))
    arr = np.asarray(img.convert('RGB'), np.float32)
    yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    for lx, ly, rad, st in ((720, 640, 260, 0.55), (1520, 640, 260, 0.55), (1120, 380, 520, 0.25)):
        g = np.exp(-((xx - lx) ** 2 + (yy - ly) ** 2) / (2 * rad ** 2))[..., None]
        arr = arr + g * np.array(P, np.float32) * st
    room = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
    return np.asarray(room, np.float32)

ROOM = FSROOM = VIG = SHADE_L = SHADE_R = None
def prep():
    global ROOM, FSROOM, VIG, SHADE_L, SHADE_R
    ROOM = build_room()
    fs = Image.fromarray(ROOM.astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))
    a = np.asarray(fs, np.float32) * 0.42
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    g = np.exp(-((xx - a.shape[1] / 2) ** 2 / (2 * 620 ** 2) + (yy - a.shape[0] / 2) ** 2 / (2 * 380 ** 2)))[..., None]
    FSROOM = a + g * np.array(P, np.float32) * 0.16
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    VIG = (1 - 0.45 * np.clip((rr - 0.55) / 0.85, 0, 1) ** 1.6)[..., None]
    x = np.linspace(0, 1, W)[None, :, None]
    SHADE_L = 1 - 0.5 * np.clip(1 - x / 0.5, 0, 1)        # darken left half (graphics left)
    SHADE_R = 1 - 0.5 * np.clip((x - 0.5) / 0.5, 0, 1)

def room_at(t, fs=False):
    src = FSROOM if fs else ROOM
    ox = int(160 + 40 * math.sin(2 * math.pi * t / 40)); oy = 80
    return src[oy:oy + H, ox:ox + W].copy()

# ---------------------------------------------------------------- Sir
CX0, CX1, HEADX = 240, 1400, 782
def key_at(rgb, s):
    kw, kh = int((CX1 - CX0) * s), int(1080 * s)
    im = Image.fromarray(rgb[:, CX0:CX1]).resize((kw, kh), Image.BILINEAR)
    a = np.asarray(im, np.float32)
    rr, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = np.maximum(rr, b)
    al = np.clip(1 - (g - mx - 14) / (46 - 14), 0, 1)
    al = uniform_filter(al, 3)
    fg = np.stack([rr, np.minimum(g, mx * 1.03 + 3), b], -1)
    fg = (fg - 128) * 1.06 + 128 + np.array([2, -1, 3], np.float32)
    return fg, al

def comp_sir(bg, frame, cx, s, rim=1.0):
    fg, al = key_at(frame, s)
    kh, kw = al.shape
    x0 = int(round(cx - (HEADX - CX0) * s)); y0 = H - kh
    sx0, sx1 = max(0, -x0), min(kw, W - x0)
    if sx1 <= sx0: return bg
    fg, al = fg[:, sx0:sx1], al[:, sx0:sx1]; x0 = max(0, x0)
    reg = bg[y0:y0 + kh, x0:x0 + fg.shape[1]]
    if rim > 0:
        small = al[::4, ::4]
        bl = gaussian_filter(small, 4)
        bl = np.repeat(np.repeat(bl, 4, 0), 4, 1)[:al.shape[0], :al.shape[1]]
        glow = np.clip(bl * 2.0 - al, 0, 1) * 0.5 * rim
        reg += glow[..., None] * np.array(P, np.float32)
    reg[:] = fg * al[..., None] + reg * (1 - al[..., None])
    return bg

# ---------------------------------------------------------------- particles
def particles(c, t, x0, x1, n=34, seed=5):
    rnd = random.Random(seed); d = ImageDraw.Draw(c)
    for i in range(n):
        x = rnd.uniform(x0, x1) + 14 * math.sin(t * 0.5 + i)
        sp = rnd.uniform(14, 40); y = (rnd.uniform(0, H) - sp * t) % H
        rr = rnd.uniform(1.2, 3.2); a = int(rnd.uniform(50, 150) * (0.6 + 0.4 * math.sin(t * 1.3 + i)))
        col = rnd.choice([P, PL, WH])
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (a,))

# ---------------------------------------------------------------- render
def scene_canvas(t, full):
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); any_ = False
    for s0, s1, lay, fn in SCENES:
        if not (s0 - 0.01 <= t < s1): continue
        if (lay == 'F') != full: continue
        lt, dur = t - s0, s1 - s0
        a = min(ramp(lt, 0.15 if full else 0.3, 0.35), fadeout(lt, dur))
        if a <= 0.01: continue
        tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        fn(tmp, lt, dur, ZX.get(lay, 960))
        if a < 0.999: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * a)))
        cv.alpha_composite(tmp); any_ = True
    return cv if any_ else None

def talk_frame(t, frame, A, B, u):
    def par(l):
        return POS.get(l, POS['C'])
    pa, pb = par(A if A != 'F' else B), par(B if B != 'F' else A)
    cx = pa[0] + (pb[0] - pa[0]) * u; s = pa[1] + (pb[1] - pa[1]) * u
    s *= 1 + 0.005 * math.sin(2 * math.pi * t / 7)
    bg = room_at(t)
    wl = (1 if A == 'R' else 0) * (1 - u) + (1 if B == 'R' else 0) * u
    wr = (1 if A == 'L' else 0) * (1 - u) + (1 if B == 'L' else 0) * u
    if wl > 0: bg *= 1 - wl * (1 - SHADE_L)
    if wr > 0: bg *= 1 - wr * (1 - SHADE_R)
    cv = scene_canvas(t, False)
    side = A if u < 0.5 else B
    pc = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if side == 'R': particles(pc, t, 60, 820)
    elif side == 'L': particles(pc, t, 1100, 1860)
    elif side == 'C2': particles(pc, t, 40, 620, 18); particles(pc, t, 1300, 1880, 18, 9)
    pc_a = np.asarray(pc, np.float32); al = pc_a[..., 3:4] / 255; bg = bg * (1 - al) + pc_a[..., :3] * al
    if cv is not None:
        ca = np.asarray(cv, np.float32); al = ca[..., 3:4] / 255
        bg = bg * (1 - al) + ca[..., :3] * al
    if frame is not None:
        bg = comp_sir(bg, frame, cx, s)
    return bg, (cx, H - 1080 * s + 230 * s)

def full_frame(t):
    bg = room_at(t, fs=True)
    pc = Image.new('RGBA', (W, H), (0, 0, 0, 0)); particles(pc, t, 0, W, 50, 3)
    cv = scene_canvas(t, True)
    if cv is not None: pc.alpha_composite(cv)
    ca = np.asarray(pc, np.float32); al = ca[..., 3:4] / 255
    return bg * (1 - al) + ca[..., :3] * al

GRID = None
def render(f0, f1, out):
    global GRID
    prep(); shots = build_shots()
    GRID = np.mgrid[0:H, 0:W].astype(np.float32)
    first = None
    for fi in range(f0, f1):
        rt = raw_time(fi / FPS)
        if rt is not None: first = int(round(rt * FPS)); break
    rd = Reader(max(0, (first or 0) - 2))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H),
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                            '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        t = fi / FPS
        rt = raw_time(t)
        frame = rd.get(int(round(rt * FPS))) if rt is not None else None
        A, B, u = lay_at(t, shots)
        if A == 'F' and B == 'F':
            img = full_frame(t)
        elif A != 'F' and B != 'F':
            img, _ = talk_frame(t, frame, A, B, u)
        else:
            tk, (hx, hy) = talk_frame(t, frame, A, B, u)
            fs = full_frame(t)
            rmax = 2300.0
            rad = rmax * (1 - u) if B == 'F' else rmax * u
            dist = np.sqrt((GRID[1] - hx) ** 2 + (GRID[0] - hy) ** 2)
            m = np.clip((rad - dist) / 30 + 0.5, 0, 1)[..., None]
            img = tk * m + fs * (1 - m)
            ring = np.clip(1 - np.abs(dist - rad) / 6, 0, 1)[..., None] * (0 < rad < rmax - 10)
            img = img * (1 - ring * 0.8) + np.array(P, np.float32) * ring * 0.8
        img = img * VIG
        g = min(1, t / 0.3, (TOTAL - t) / 0.8)
        enc.stdin.write((img * max(g, 0)).clip(0, 255).astype(np.uint8).tobytes())
        if fi % 250 == 0: print(out, fi, flush=True)
    enc.stdin.close(); enc.wait(); rd.p.kill()

def main(argv):
    import os
    os.makedirs('renders/pstills', exist_ok=True)
    if argv[1] == 'stills':
        for t in [float(x) for x in argv[2:]]:
            f = int(t * FPS)
            render(f, f + 1, 'renders/pstills/_tmp.mp4')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'renders/pstills/_tmp.mp4', '-frames:v', '1',
                            'renders/pstills/t%06.1f.png' % t])
        return
    k, n = int(argv[1]), int(argv[2])
    total = int(TOTAL * FPS); per = math.ceil(total / n)
    render(k * per, min(total, (k + 1) * per), 'renders/ppart%d.mp4' % k)
