"""Teacher vs Teacher rebuild: Sir keyed from the raw green screen, centred over a
newspaper wall, with a reduced set of graphics. Output timeline matches the old edit.
Usage: python render.py <chunk_index> <n_chunks> [t0 t1]   (t0/t1 = test range in seconds)
"""
import json, math, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import uniform_filter

W, H, FPS = 1920, 1080, 25
TOTAL = 493.8
RED = (229, 36, 43)
WHITE = (245, 242, 236)
F = 'assets/fonts/'
SEGS = json.load(open('segs.json'))

# ---------------------------------------------------------------- fonts
_fc = {}
def font(name, size, var=None):
    k = (name, size, var)
    if k not in _fc:
        f = ImageFont.truetype(F + name, size)
        if var: f.set_variation_by_name(var)
        _fc[k] = f
    return _fc[k]
def mont(size, var='Bold'): return font('Montserrat.ttf', size, var)
def anton(size): return font('Anton-Regular.ttf', size)
def serif(size): return font('DMSerifDisplay-Regular.ttf', size)

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ramp(t, a, d=0.35): return ease((t - a) / d)

def raw_time(t):
    for s in SEGS:
        if s['e0'] <= t < s['e1']:
            return s['r0'] + t - s['e0']
    return None

# ---------------------------------------------------------------- background wall
def silhouette(d, cx, top, size, fill=None, outline=None, w=4):
    hr = size * 0.22
    d.ellipse([cx - hr, top, cx + hr, top + 2 * hr], fill=fill, outline=outline, width=w)
    bt = top + 2 * hr + size * 0.04
    d.chord([cx - size * 0.5, bt, cx + size * 0.5, bt + size * 1.5], 180, 360, fill=fill, outline=outline, width=w)

def clipping(w, h, kicker, head, seed, photo=False, accent=RED):
    rnd = random.Random(seed)
    im = Image.new('RGBA', (w, h), (232, 226, 212, 255))
    d = ImageDraw.Draw(im)
    pad = int(w * 0.07)
    d.text((pad, pad), kicker, font=mont(max(12, w // 32), 'SemiBold'), fill=(90, 80, 70))
    d.line([pad, pad + w // 18, w - pad, pad + w // 18], fill=(60, 50, 45), width=2)
    y = pad + w // 14
    fs = max(18, w // 11)
    words, line = head.split(), ''
    lines = []
    for wd in words:
        if serif(fs).getlength(line + ' ' + wd) > w - 2 * pad and line:
            lines.append(line); line = wd
        else:
            line = (line + ' ' + wd).strip()
    lines.append(line)
    for ln in lines:
        d.text((pad, y), ln, font=serif(fs), fill=(25, 22, 20)); y += int(fs * 1.08)
    d.line([pad, y + 6, w - pad * 1.5, y + 6], fill=accent, width=max(3, w // 90))
    y += 26
    if photo:
        ph = int(h * 0.3)
        d.rectangle([pad, y, w - pad, y + ph], fill=(60, 58, 56))
        for i in range(5):
            silhouette(d, pad + (i + 0.5) * (w - 2 * pad) / 5, y + ph * 0.25, ph * 0.6, fill=(35, 33, 32))
        y += ph + 14
    while y < h - pad:
        cols = 3
        cw = (w - 2 * pad - 20 * (cols - 1)) / cols
        for c in range(cols):
            x = pad + c * (cw + 20)
            d.rectangle([x, y, x + cw * rnd.uniform(0.6, 1), y + 5], fill=(150, 145, 135))
        y += 14
    return im

def polaroid(w, seed):
    rnd = random.Random(seed)
    im = Image.new('RGBA', (w, int(w * 1.15)), (236, 233, 226, 255))
    d = ImageDraw.Draw(im)
    m = int(w * 0.06)
    d.rectangle([m, m, w - m, w - m], fill=(70, 68, 66))
    for i in range(rnd.randint(2, 4)):
        silhouette(d, rnd.uniform(m + w * 0.15, w - m - w * 0.15), rnd.uniform(w * 0.25, w * 0.45), w * 0.4,
                   fill=(rnd.randint(30, 50),) * 3)
    return im

def build_wall():
    BW, BH = 2040, 1148
    rng = np.random.default_rng(3)
    base = np.zeros((BH, BW, 3), np.float32) + np.array([22, 22, 23], np.float32)
    n = rng.normal(0, 1, (BH // 8, BW // 8)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 30) + 128).clip(0, 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC),
                   np.float32) - 128
    base += n[..., None] * 0.18
    im = Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert('RGBA')
    items = [
        ('c', 120, 120, 470, 330, 'CA EDUCATION · OPINION', 'War of words on CA YouTube', -4, True),
        ('p', 1640, 90, 300, 0, '', '', 6, False),
        ('c', 1560, 520, 420, 330, 'CA EDUCATION · REPORT', 'Students caught in the middle', 5, False),
        ('c', 60, 560, 430, 300, 'CA EDUCATION · INQUIRY', 'Paid reviews: who is buying?', 3, False),
        ('p', 420, 790, 290, 0, '', '', -7, False),
        ('p', 1300, 820, 280, 0, '', '', 4, False),
        ('c', 640, 60, 380, 250, 'CA EDUCATION · NEWS', 'Legal notices fly', 2, False),
        ('p', 1110, 70, 260, 0, '', '', -5, False),
    ]
    pins = []
    for k, (kind, x, y, w, h, kick, head, rot, photo) in enumerate(items):
        el = clipping(w, h, kick, head, k, photo, accent=(90, 86, 80)) if kind == 'c' else polaroid(w, k)
        el = el.rotate(rot, expand=True, resample=Image.BICUBIC)
        sh = Image.new('RGBA', el.size, (0, 0, 0, 0))
        sh.putalpha(el.getchannel('A').point(lambda a: int(a * 0.7)))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        im.alpha_composite(sh, (x + 10, y + 14))
        im.alpha_composite(el, (x, y))
        pins.append((x + el.size[0] // 2, y + 18))
    d = ImageDraw.Draw(im)
    for a, b in [(0, 6), (6, 7), (2, 5), (3, 4), (0, 3)]:
        d.line([pins[a], pins[b]], fill=(95, 92, 88), width=3)
    for p in pins:
        d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=(150, 146, 140))
    im = im.convert('RGB').filter(ImageFilter.GaussianBlur(3.5))
    a = np.asarray(im, np.float32) * 0.36
    # warm-red glow behind the speaker + vignette
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    cx, cy = BW / 2, BH * 0.42
    r = np.sqrt(((xx - cx) / (BW * 0.42)) ** 2 + ((yy - cy) / (BH * 0.55)) ** 2)
    glow = np.exp(-r ** 2 * 1.6)
    a += glow[..., None] * np.array([22, 21, 20], np.float32)
    vig = np.clip(1.15 - 0.55 * np.sqrt(((xx - BW / 2) / (BW / 2)) ** 2 + ((yy - BH / 2) / (BH / 2)) ** 2), 0.35, 1)
    a *= vig[..., None]
    return a.clip(0, 255).astype(np.float32)

WALL = None
FSBG = None
def wall_at(t):
    ox = int(60 + 50 * math.sin(t / 23.0))
    oy = int(34 + 24 * math.sin(t / 31.0 + 1))
    return WALL[oy:oy + H, ox:ox + W]

# ---------------------------------------------------------------- drawing helpers
_cache = {}
def text_img(txt, fnt, fill, glow=0, track=0):
    k = (txt, id(fnt), fill, glow, track)
    if k in _cache: return _cache[k]
    if track:
        widths = [fnt.getlength(c) + track for c in txt]
        tw = int(sum(widths)) + 4
    else:
        tw = int(fnt.getlength(txt)) + 4
    asc, desc = fnt.getmetrics()
    pad = glow * 3 + 6
    im = Image.new('RGBA', (tw + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if track:
        x = pad
        for c, w_ in zip(txt, widths):
            d.text((x, pad), c, font=fnt, fill=fill); x += w_
    else:
        d.text((pad, pad), txt, font=fnt, fill=fill)
    if glow:
        g = im.filter(ImageFilter.GaussianBlur(glow))
        g.putalpha(g.getchannel('A').point(lambda a: int(a * 0.55)))
        g.alpha_composite(im); im = g
    _cache[k] = (im, pad)
    return im, pad

def put(canvas, im, x, y, alpha=1.0, scale=1.0, anchor='lt', rot=0):
    if alpha <= 0.01: return
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if abs(scale - 1) > 0.002:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda a: int(a * alpha)))
    if anchor == 'c': x, y = x - im.width // 2, y - im.height // 2
    elif anchor == 'lc': y = y - im.height // 2
    canvas.alpha_composite(im, (int(x), int(y)))

def fit_font(txt, maxw, start, mk=anton):
    s = start
    while s > 40 and mk(s).getlength(txt) > maxw: s -= 4
    return mk(s)

def inr(n):
    s = str(int(n))
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ','.join(parts + [tail])

def shape_layer(fn, size=(W, H)):
    im = Image.new('RGBA', size, (0, 0, 0, 0)); fn(ImageDraw.Draw(im), im); return im

# ---------------------------------------------------------------- graphics
G = []  # (start, end, layer, fn(canvas, lt, dur))
def add(s, e, layer):
    def deco(fn): G.append((s, e, layer, fn)); return fn
    return deco

LX = 110  # left text column
def keyword(lead_t, kw_t, end, lead, word, color=RED, y=430):
    lead_t = max(lead_t, kw_t - 1.6)
    @add(lead_t, end, 'front')
    def _(c, lt, dur):
        out = 1 - ramp(lt, dur - 0.35)
        li, p = text_img(lead, mont(34, 'SemiBold'), WHITE)
        put(c, li, LX - p, y - 52 - p + 14 * (1 - ramp(lt, 0)), alpha=ramp(lt, 0) * out * 0.9)
        k = kw_t - lead_t
        wi, p = text_img(word, fit_font(word, 600, 150), color, glow=16)
        a = ramp(lt, k, 0.25) * out
        put(c, wi, LX - p, y - p, alpha=a, scale=1.0 + 0.08 * (1 - ease((lt - k) / 0.3)))

def bg_fs(c, lt, dur, light=False):
    pass

# --- 1. newspaper headlines full screen (no Sir)
@add(0.0, 12.4, 'full')
def news(c, lt, dur):
    heads = [(0.4, 'CA EDUCATION · OPINION', 'Teacher vs teacher: war of words on CA YouTube', 110, 80, -3),
             (5.7, 'CA EDUCATION · INQUIRY', 'Paid review allegations surface', 1000, 330, 2),
             (9.6, 'CA EDUCATION · LEGAL', 'Personal jibes. Now, legal notices.', 300, 640, -1)]
    for i, (st, k, h, x, y, rot) in enumerate(heads):
        key = ('clip', i)
        if key not in _cache:
            el = clipping(760, 330, k, h, 50 + i)
            sh = Image.new('RGBA', (el.width + 60, el.height + 60), (0, 0, 0, 0))
            sh2 = Image.new('RGBA', el.size, (0, 0, 0, 170)); sh.alpha_composite(sh2, (30, 40))
            sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.alpha_composite(el, (30, 30))
            _cache[key] = sh.rotate(rot, expand=True, resample=Image.BICUBIC)
        a = ramp(lt, st, 0.3)
        sc = 1.18 - 0.18 * ease((lt - st) / 0.3)
        put(c, _cache[key], x + 380, y + 165, alpha=a, scale=sc, anchor='c')

# --- 2. teacher vs teacher silhouettes beside Sir
@add(15.8, 18.6, 'behind')
def sil(c, lt, dur):
    a = ramp(lt, 0) * (1 - ramp(lt, dur - 0.35))
    if 'sil' not in _cache:
        def dr(d, im):
            silhouette(d, 330, 330, 420, fill=(12, 10, 10), outline=RED, w=5)
            silhouette(d, 1590, 330, 420, fill=(12, 10, 10), outline=RED, w=5)
        im = shape_layer(dr)
        for x in (330, 1590):
            ti, p = text_img('TEACHER', mont(30, 'Bold'), WHITE, track=6)
            im.alpha_composite(ti, (x - ti.width // 2, 800))
        _cache['sil'] = im
    put(c, _cache['sil'], 0, 30 * (1 - ramp(lt, 0, 0.5)), alpha=a)

# --- 3. FREE CONTENT IS ALSO BUSINESS (full screen)
@add(23.2, 29.4, 'full')
def freebiz(c, lt, dur):
    gi, p = text_img('BUSINESS', anton(330), (120, 30, 34))
    put(c, gi, W / 2, H / 2 + 20, alpha=0.35 * ramp(lt, 0.2, 0.8), anchor='c', scale=1 + 0.03 * lt / dur)
    ti, p = text_img('FREE CONTENT IS ALSO', mont(46, 'ExtraBold'), WHITE, track=3)
    put(c, ti, W / 2, 200, alpha=ramp(lt, 0.1), anchor='c')
    if 'fb' not in _cache:
        def dr(d, im):
            d.ellipse([480, 360, 860, 740], fill=RED)
            silhouette(d, 670, 400, 420, fill=(8, 8, 8))
            d.rounded_rectangle([1060, 440, 1460, 680], radius=14, fill=(30, 30, 32), outline=(90, 90, 95), width=6)
            d.rectangle([1020, 680, 1500, 700], fill=(90, 90, 95))
            d.polygon([(1235, 505), (1235, 565), (1285, 535)], fill=WHITE)
        _cache['fb'] = shape_layer(dr)
        li, p = text_img('FREE LECTURE', mont(34, 'Bold'), WHITE, track=2)
        _cache['fb'].alpha_composite(li, (1260 - li.width // 2, 590))
    put(c, _cache['fb'], 0, 30 * (1 - ramp(lt, 0.2, 0.5)), alpha=ramp(lt, 0.2, 0.5))
    tag, p = text_img(' ₹ BUSINESS ', anton(64), WHITE)
    if 'tag' not in _cache:
        bg = Image.new('RGBA', tag.size, (0, 0, 0, 0)); ImageDraw.Draw(bg).rounded_rectangle(
            [p - 6, p + 6, tag.width - p + 6, tag.height - p], radius=8, fill=RED)
        bg.alpha_composite(tag); _cache['tag'] = bg
    k = 4.2
    put(c, _cache['tag'], 1400, 450, alpha=ramp(lt, k, 0.15), scale=1.4 - 0.4 * ease((lt - k) / 0.2), anchor='c', rot=10)

keyword(31.0, 32.0, 35.8, 'the problem is', 'NOT BUSINESS')

# --- agenda / part cards / learned (inserted cards)
def card_list(title, items, step):
    def fn(c, lt, dur):
        ti, p = text_img(title, mont(30, 'Bold'), RED, track=8)
        put(c, ti, 560 - p, 300 - p, alpha=ramp(lt, 0.1))
        for i, it in enumerate(items):
            st = 0.5 + i * step
            ni, p = text_img('0%d' % (i + 1), mont(40, 'Bold'), RED)
            ii, p2 = text_img(it, mont(44, 'SemiBold'), WHITE)
            a = ramp(lt, st)
            y = 380 + i * 82 + 18 * (1 - a)
            put(c, ni, 560 - p, y - p, alpha=a)
            put(c, ii, 650 - p2, y - p2, alpha=a)
    return fn
add(37.21, 43.6, 'full')(card_list('TODAY WE FIND OUT', ['What this fight is really about', 'Why “dhanda” is not an insult',
    'What is actually wrong', 'The paid PR no one talks about', 'What it means for you, the student'], 1.0))
add(453.83, 460.55, 'full')(card_list('TODAY WE LEARNED', ['Business is not the problem', 'Free is not a trap',
    'Language and paid PR are the problem', 'The student is the centre'], 1.2))

def part(s, e, n, title):
    @add(s, e, 'full')
    def _(c, lt, dur):
        pi, p = text_img('PART 0%d' % n, mont(30, 'Bold'), RED, track=10)
        put(c, pi, W / 2, 470, alpha=ramp(lt, 0.05), anchor='c')
        ti, p = text_img(title, mont(66, 'Bold'), WHITE)
        put(c, ti, W / 2, 545 + 16 * (1 - ramp(lt, 0.15, 0.5)), alpha=ramp(lt, 0.15, 0.5), anchor='c')
        lw = int(220 * ease((lt - 0.3) / 0.6))
        if lw > 2:
            ImageDraw.Draw(c).rectangle([W / 2 - lw / 2, 618, W / 2 + lw / 2, 621], fill=RED)
part(43.6, 46.09, 1, 'What is this fight really about?')
part(99.67, 102.23, 2, 'Is “dhanda” an insult?')
part(160.14, 162.62, 3, 'Every teacher’s superpower')
part(221.92, 223.52, 4, 'What’s wrong #1: Language')
part(255.29, 257.89, 5, 'What’s wrong #2: Paid PR')
part(377.12, 379.68, 6, 'The student is the centre')

# --- WE DON'T DO BUSINESS / THEY DO (full screen)
@add(51.5, 61.2, 'full')
def sides(c, lt, dur):
    if 'sides' not in _cache:
        def dr(d, im):
            d.ellipse([360, 360, 760, 760], fill=RED)
            silhouette(d, 560, 400, 440, fill=(8, 8, 8))
            silhouette(d, 1360, 400, 440, fill=(8, 8, 8), outline=(120, 120, 120), w=3)
        _cache['sides'] = shape_layer(dr)
    put(c, _cache['sides'], 0, 0, alpha=ramp(lt, 0, 0.4))
    q1, p = text_img('“WE DON’T DO BUSINESS”', anton(66), WHITE)
    put(c, q1, 560, 280, alpha=ramp(lt, 0.4), anchor='c')
    q2, p = text_img('“THEY DO”', anton(66), RED)
    put(c, q2, 1360, 280, alpha=ramp(lt, 2.0), anchor='c')
    k = 7.0
    tr, p = text_img('FREE NOTES = TRAP?', anton(72), WHITE)
    put(c, tr, 1360, 930, alpha=ramp(lt, k, 0.2), scale=1.3 - 0.3 * ease((lt - k) / 0.25), anchor='c', rot=-4)

keyword(63.8, 65.2, 68.2, 'my opinion: both are', 'HALF TRUE', WHITE)

# --- FUNNEL (full screen)
@add(71.6, 81.8, 'full')
def funnel(c, lt, dur):
    gi, p = text_img('FUNNEL', anton(300), (110, 28, 32))
    put(c, gi, W / 2, H / 2, alpha=0.4 * ramp(lt, 0.2, 0.8), anchor='c')
    names = ['FREE VIDEO', 'VIEWS', 'TRUST', 'COURSE']
    times = [0.6, 3.9, 5.9, 7.9]
    xs = [360, 760, 1160, 1560]
    d = ImageDraw.Draw(c)
    for i in range(3):
        f = ease((lt - times[i + 1] + 0.4) / 0.4)
        if f > 0: d.line([xs[i] + 95, 540, xs[i] + 95 + (400 - 190) * f, 540], fill=(200, 200, 200), width=4)
    for i, (n, t0, x) in enumerate(zip(names, times, xs)):
        a = ramp(lt, t0, 0.3)
        if a <= 0: continue
        last = i == len(names) - 1 or lt < times[i + 1]
        r = int(95 * (0.7 + 0.3 * a))
        d.ellipse([x - r, 540 - r, x + r, 540 + r], fill=RED if last else (20, 20, 20), outline=(230, 230, 230), width=3)
        ti, p = text_img(n, mont(28, 'Bold'), WHITE)
        put(c, ti, x, 540, alpha=a, anchor='c')

keyword(118.9, 120.5, 123.2, 'a CA who charges fees runs a', 'PROFESSION', WHITE)

# --- FEES diagram (full screen)
@add(125.6, 131.9, 'full')
def fees(c, lt, dur):
    d = ImageDraw.Draw(c)
    cx, cy = 960, 560
    nodes = [('EDITOR', 600, 330), ('TEAM SALARY', 1320, 330), ('NOTES PRINTING', 600, 790), ('STUDIO & RENT', 1320, 790)]
    for i, (n, x, y) in enumerate(nodes):
        a = ramp(lt, 0.6 + i * 1.0, 0.3)
        if a <= 0: continue
        fl = ease((lt - 4.4) / 0.4)
        if fl > 0: d.line([x, y, x + (cx - x) * fl, y + (cy - y) * fl], fill=(200, 200, 200), width=4)
        r = 108
        d.ellipse([x - r, y - r, x + r, y + r], fill=RED)
        ti, p = text_img(n, mont(24 if len(n) > 10 else 28, 'Bold'), WHITE)
        put(c, ti, x, y, alpha=a, anchor='c')
    a = ramp(lt, 4.4, 0.3)
    if a > 0:
        r = 125
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(12, 12, 12), outline=WHITE, width=4)
        ti, p = text_img('FEES', anton(80), WHITE)
        put(c, ti, cx, cy, alpha=a, anchor='c')

keyword(136.8, 138.4, 141.6, 'and this video too is', 'MARKETING', WHITE)
keyword(152.2, 153.8, 157.8, 'business doesn’t erase', 'CONTRIBUTION', WHITE)

# --- teacher superpowers list (replaces classroom clips)
@add(166.3, 185.2, 'front')
def powers(c, lt, dur):
    items = [('ACCESSIBLE', 0.2), ('CONCEPTS', 4.8), ('EXAM STEPS', 9.7), ('MOTIVATION', 14.5)]
    out = 1 - ramp(lt, dur - 0.35)
    for i, (n, st) in enumerate(items):
        a = ramp(lt, st)
        if a <= 0: continue
        cur = i == len(items) - 1 or lt < items[i + 1][1]
        ni, p = text_img('0%d' % (i + 1), mont(30, 'Bold'), RED)
        ti, p2 = text_img(n, anton(84), WHITE if cur else (150, 150, 150))
        y = 270 + i * 130
        put(c, ni, LX - p, y + 28 - p, alpha=a * out)
        put(c, ti, LX + 60 - p2, y - p2 + 14 * (1 - a), alpha=a * out * (1 if cur else 0.6))

# --- 1,00,000+ students helped
@add(194.2, 201.0, 'front')
def students(c, lt, dur):
    out = 1 - ramp(lt, dur - 0.35)
    v = 100000 * ease(lt / 1.4)
    ni, p = text_img(inr(round(v / 100) * 100) + ('+' if lt > 1.4 else ''), anton(140), RED, glow=14)
    put(c, ni, LX - p, 380 - p, alpha=ramp(lt, 0) * out)
    li, p = text_img('STUDENTS HELPED', mont(30, 'Bold'), WHITE, track=6)
    put(c, li, LX - p, 560 - p, alpha=ramp(lt, 0.3) * out)

keyword(219.0, 220.2, 221.92, 'then what is', 'WRONG?')

# --- LANGUAGE behind Sir
@add(223.52, 236.2, 'behind')
def language(c, lt, dur):
    gi, p = text_img('LANGUAGE', anton(300), RED)
    a = ramp(lt, 0, 0.6) * (1 - ramp(lt, dur - 0.5, 0.5)) * 0.55
    put(c, gi, W / 2, 560, alpha=a, anchor='c', scale=1 + 0.04 * lt / dur)

keyword(257.9, 260.0, 263.3, 'free lectures aren’t the problem.', 'PAID PR')

# --- reviews / views / toppers: PAID (full screen)
@add(263.3, 279.5, 'full')
def paid(c, lt, dur):
    gi, p = text_img('PAID PR', anton(300), (110, 28, 32))
    put(c, gi, W / 2, 560, alpha=0.35 * ramp(lt, 0.2, 0.8), anchor='c')
    d = ImageDraw.Draw(c)
    cols = [('REVIEWS', 560), ('VIEWS', 960), ('TOPPERS', 1360)]
    for i, (n, x) in enumerate(cols):
        a = ramp(lt, 0.3 + 0.5 * i)
        if a <= 0: continue
        d.ellipse([x - 75, 230, x + 75, 380], fill=(12, 12, 12), outline=(200, 200, 200), width=3)
        ti, p = text_img(n, mont(24, 'Bold'), WHITE)
        put(c, ti, x, 305, alpha=a, anchor='c')
        for j in range(3):
            y = 450 + j * 95
            d.rounded_rectangle([x - 150, y, x + 150, y + 64], radius=32, fill=(235, 232, 226))
        for j in range(3):
            st, p = text_img('★ ★ ★ ★ ★', ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 34), RED)
            put(c, st, x, 482 + j * 95, alpha=a, anchor='c')
        k = 6.2 + 2.6 * i
        stamp = _cache.get('stamp')
        if stamp is None:
            t_, p = text_img(' ₹ PAID ', anton(78), RED)
            stamp = Image.new('RGBA', t_.size, (0, 0, 0, 0))
            ImageDraw.Draw(stamp).rounded_rectangle([p - 4, p + 6, t_.width - p + 4, t_.height - p], radius=10,
                                                     fill=(245, 242, 236), outline=RED, width=7)
            stamp.alpha_composite(t_); _cache['stamp'] = stamp
        put(c, stamp, x, 590, alpha=ramp(lt, k, 0.12), scale=1.5 - 0.5 * ease((lt - k) / 0.18), anchor='c', rot=12)

# --- VIEWS counter
@add(279.7, 289.6, 'front')
def views(c, lt, dur):
    out = 1 - ramp(lt, dur - 0.35)
    li, p = text_img('VIEWS', mont(30, 'Bold'), WHITE, track=8)
    put(c, li, LX - p, 360 - p, alpha=ramp(lt, 0) * out)
    v = 254447 + (1840000 - 254447) * ease((lt - 1.0) / 3.0)
    ni, p = text_img(inr(v), anton(130), RED, glow=12)
    put(c, ni, LX - p, 400 - p, alpha=ramp(lt, 0.1) * out)
    if lt > 4.5:
        tg, p = text_img(' PAID ADS ', mont(28, 'ExtraBold'), WHITE)
        if 'adtag' not in _cache:
            b = Image.new('RGBA', tg.size, (0, 0, 0, 0))
            ImageDraw.Draw(b).rounded_rectangle([p - 4, p, tg.width - p + 4, tg.height - p + 2], radius=6, fill=RED)
            b.alpha_composite(tg); _cache['adtag'] = b
        put(c, _cache['adtag'], LX - 6, 580, alpha=ramp(lt, 4.5, 0.2) * out)

# --- TOPPER AIR 1 card + OUR STUDENT stamps
@add(293.7, 304.6, 'front')
def topper(c, lt, dur):
    out = 1 - ramp(lt, dur - 0.35)
    if 'topper' not in _cache:
        def dr(d, im):
            d.rounded_rectangle([0, 0, 360, 480], radius=16, fill=(28, 20, 20), outline=(120, 40, 40), width=3)
            silhouette(d, 180, 110, 240, fill=(60, 45, 45))
        im = shape_layer(dr, (361, 481))
        t1, p = text_img('TOPPER', mont(30, 'Bold'), RED, track=6); im.alpha_composite(t1, (180 - t1.width // 2, 30 - p))
        t2, p = text_img('AIR 1', mont(34, 'Bold'), WHITE, track=3); im.alpha_composite(t2, (180 - t2.width // 2, 410 - p))
        _cache['topper'] = im
    a = ramp(lt, 0) * out
    put(c, _cache['topper'], LX, 300 + 20 * (1 - ramp(lt, 0, 0.5)), alpha=a)
    for i, (k, dx, dy, r) in enumerate([(5.3, 0, 150, 8), (6.8, 20, 260, -6), (8.3, -10, 370, 4)]):
        st, p = text_img(' OUR STUDENT ', anton(54), RED)
        if ('os', i) not in _cache:
            b = Image.new('RGBA', st.size, (0, 0, 0, 0))
            ImageDraw.Draw(b).rounded_rectangle([p - 4, p + 6, st.width - p + 4, st.height - p], radius=6, outline=RED, width=6)
            b.alpha_composite(st); _cache[('os', i)] = b
        put(c, _cache[('os', i)], LX + 180 + dx, 300 + dy, alpha=ramp(lt, k, 0.12) * out,
            scale=1.5 - 0.5 * ease((lt - k) / 0.18), anchor='c', rot=r)

keyword(312.3, 313.4, 317.7, 'business is the truth.', 'PR IS A LIE')

# --- REAL vs BOUGHT bars
@add(321.2, 330.6, 'front')
def bars(c, lt, dur):
    out = 1 - ramp(lt, dur - 0.35)
    d = ImageDraw.Draw(c)
    base = 820
    h1 = 200 * ease((lt - 0.3) / 0.8)
    h2 = 200 * ease((lt - 0.6) / 0.8) + 330 * ease((lt - 5.8) / 0.6)
    col = lambda rgb: tuple(int(v * out) for v in rgb)
    if out < 0.02: return
    for x, h, fill, lab in [(LX + 20, h1, (225, 225, 225), 'REAL'), (LX + 230, h2, RED, 'BOUGHT')]:
        if h > 1: d.rounded_rectangle([x, base - h, x + 150, base], radius=8, fill=col(fill))
        ti, p = text_img(lab, mont(30, 'Bold'), fill if lab == 'BOUGHT' else WHITE, track=4)
        put(c, ti, x + 75, base + 40, alpha=ramp(lt, 0.2) * out, anchor='c')

# --- TRUST breaking (full screen)
@add(349.6, 361.3, 'full')
def trust(c, lt, dur):
    k = 8.8
    br = ease((lt - k) / 0.6)
    gi, p = text_img('TRUST', anton(380), (150, 36, 40))
    a = 0.45 * ramp(lt, 0.2, 0.8)
    if br <= 0:
        put(c, gi, W / 2, 500, alpha=a, anchor='c')
    else:
        lw = gi.width // 2
        put(c, gi.crop((0, 0, lw, gi.height)), W / 2 - lw - 14 * br, 500 - gi.height // 2, alpha=a, rot=0)
        put(c, gi.crop((lw, 0, gi.width, gi.height)), W / 2 + 14 * br, 500 - gi.height // 2, alpha=a)
    d = ImageDraw.Draw(c)
    # pen
    if 'pen' not in _cache:
        def dr(d2, im):
            d2.rectangle([0, 20, 500, 70], fill=(18, 18, 18))
            d2.polygon([(500, 20), (580, 45), (500, 70)], fill=(18, 18, 18))
            d2.rectangle([150, 20, 175, 70], fill=(230, 230, 230))
        _cache['pen'] = shape_layer(dr, (600, 90))
    pen = _cache['pen']
    if br <= 0:
        put(c, pen, W / 2 - 290 + 40 * (1 - ramp(lt, 0.3, 0.6)), 470, alpha=ramp(lt, 0.3, 0.6))
    else:
        l = pen.crop((0, 0, 300, 90)); r = pen.crop((300, 0, 600, 90))
        put(c, l, W / 2 - 290 - 60 * br, 470 + 30 * br, rot=8 * br)
        put(c, r, W / 2 + 10 + 60 * br, 470 + 30 * br, rot=-8 * br)
        pts = [(W / 2, 260), (W / 2 + 18, 360), (W / 2 - 14, 460), (W / 2 + 16, 560), (W / 2 - 10, 700)]
        n = int(1 + 4 * br)
        d.line(pts[:n + 1], fill=RED, width=6)
    ti, p = text_img('EVERY TEACHER STARTS DOUBTING', anton(64), RED)
    put(c, ti, W / 2, 860, alpha=ramp(lt, k + 0.5), anchor='c')

keyword(369.9, 371.5, 374.2, 'paid reviews must', 'STOP')

# --- revision formats
@add(403.9, 409.4, 'front')
def formats(c, lt, dur):
    out = 1 - ramp(lt, dur - 0.35)
    d = ImageDraw.Draw(c)
    for i, n in enumerate(['FULL REVISION', 'ONE SHOT', 'MARATHON']):
        a = ramp(lt, 0.1 + 0.7 * i) * out
        if a <= 0: continue
        y = 330 + i * 140
        x = LX + 30 * (1 - a)
        cardk = ('fmt', i)
        if cardk not in _cache:
            im = Image.new('RGBA', (480, 110), (0, 0, 0, 0))
            dd = ImageDraw.Draw(im)
            dd.rounded_rectangle([0, 0, 479, 109], radius=14, fill=(26, 22, 22), outline=(110, 40, 40), width=3)
            dd.ellipse([24, 30, 74, 80], fill=RED); dd.polygon([(42, 42), (42, 68), (64, 55)], fill=WHITE)
            ti, p = text_img(n, mont(36, 'Bold'), WHITE); im.alpha_composite(ti, (100 - p, 55 - ti.height // 2))
            _cache[cardk] = im
        put(c, _cache[cardk], x, y, alpha=a)

keyword(412.9, 414.5, 416.9, 'the teacher they trusted is busy', 'FIGHTING')
keyword(450.4, 452.0, 453.83, 'when the student becomes a CA,', 'WE ALL WIN', WHITE)
keyword(469.0, 470.3, 474.9, 'save this video and tell me in the', 'COMMENTS', WHITE)
keyword(477.8, 479.4, 483.2, 'why India still has no', 'BIG 4?', WHITE)

@add(486.1, TOTAL + 1, 'full')
def endcard(c, lt, dur):
    ti, p = text_img('CA MAHENDRA SIR', mont(28, 'Bold'), RED, track=10)
    put(c, ti, W / 2, 480, alpha=ramp(lt, 0.2), anchor='c')
    t2, p = text_img('See you in the next video', mont(64, 'Bold'), WHITE)
    put(c, t2, W / 2, 560 + 16 * (1 - ramp(lt, 0.4, 0.5)), alpha=ramp(lt, 0.4, 0.5), anchor='c')

# ---------------------------------------------------------------- Sir
SX, SY, SS = 256, 108, 0.9
SW, SH = int(1920 * SS), int(1080 * SS)
CX0, CX1 = 240, 1400  # source columns that can hold Sir
KW = int((CX1 - CX0) * SS)
def key_sir(rgb):
    im = Image.fromarray(rgb[:, CX0:CX1]).resize((KW, SH), Image.BILINEAR)
    a = np.asarray(im, np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = np.maximum(r, b)
    dd = g - mx
    al = np.clip(1 - (dd - 14) / (46 - 14), 0, 1)
    al = uniform_filter(al, 3)
    g2 = np.minimum(g, mx * 1.03 + 3)
    fg = np.stack([r, g2, b], -1)
    # gentle grade: a touch of contrast and warmth
    fg = (fg - 128) * 1.06 + 128 + np.array([3, 0, -3], np.float32)
    return fg, al

class Reader:
    def __init__(self, start_frame):
        self.cur = start_frame
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.3f' % (start_frame / FPS), '-i', 'raw/proxy1080.mp4',
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        self.last = None
    def get(self, idx):
        while self.cur <= idx:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3); self.cur += 1
        return self.last

# ---------------------------------------------------------------- main
def render(f0, f1, out):
    global WALL, FSBG
    WALL = build_wall()
    fsb = Image.fromarray(WALL[60:60 + H, 60:60 + W].astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    FSBG = np.asarray(fsb, np.float32) * 0.55
    first_raw = None
    for fi in range(f0, f1):
        rt = raw_time(fi / FPS)
        if rt is not None: first_raw = int(round(rt * FPS)); break
    rd = Reader(max(0, (first_raw or 0) - 2))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H),
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                            '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    cuts = [s['o0'] for s in globals().get('SEG2', [])[1:]]
    hold, XD = None, 0.17                     # dissolve Sir across each cut so the joins don't jump
    for fi in range(f0, f1):
        t = fi / FPS
        rt = raw_time(t)
        frame = rd.get(int(round(rt * FPS))) if rt is not None else None
        act = [(s, e, l, fn) for (s, e, l, fn) in G if s <= t < e]
        full = [x for x in act if x[2] == 'full']
        fa = 0.0
        for s, e, l, fn in full:
            u_ = max(0.0, min(1, (t - s) / 0.6, (e - t) / 0.6)); fa = max(fa, u_ * u_ * (3 - 2 * u_))   # 0.6 s eased dissolve
        if frame is None: fa = 1.0
        img = None
        if fa < 1:
            bg = wall_at(t).copy()
            beh = [x for x in act if x[2] == 'behind']
            if beh:
                cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                for s, e, l, fn in beh: fn(cv, t - s, e - s)
                ca = np.asarray(cv, np.float32); al = ca[..., 3:4] / 255
                bg = bg * (1 - al) + ca[..., :3] * al
            fg, al = key_sir(frame)
            dc = [t - c_ for c_ in cuts if 0 <= t - c_ < XD]
            if dc and hold is not None:
                w_ = ease(dc[0] / XD)
                fg = hold[0] * (1 - w_) + fg * w_; al = hold[1] * (1 - w_) + al * w_
            elif not dc:
                hold = (fg, al)
            x0 = SX + int(CX0 * SS)
            reg = bg[SY:SY + SH, x0:x0 + KW]
            reg[:] = fg * al[..., None] + reg * (1 - al[..., None])
            front = [x for x in act if x[2] == 'front']
            if front:
                cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                for s, e, l, fn in front: fn(cv, t - s, e - s)
                ca = np.asarray(cv, np.float32); al2 = ca[..., 3:4] / 255
                bg = bg * (1 - al2) + ca[..., :3] * al2
            img = bg
        if fa > 0:
            cv = Image.fromarray(FSBG.astype(np.uint8)).convert('RGBA')
            for s, e, l, fn in full: fn(cv, t - s, e - s)
            fs = np.asarray(cv.convert('RGB'), np.float32)
            img = fs if img is None else img * (1 - fa) + fs * fa
        # fade in from black at start, fade out at end
        g = min(1, t / 0.4, (TOTAL - t) / 0.8)
        enc.stdin.write((img * max(g, 0)).clip(0, 255).astype(np.uint8).tobytes())
        if fi % 250 == 0: print(out, fi, flush=True)
    enc.stdin.close(); enc.wait(); rd.p.kill()

def stills(times):
    import os
    os.makedirs('renders/stills', exist_ok=True)
    for t in times:
        f = int(t * FPS)
        render_frames = []
        render(f, f + 1, 'renders/stills/_tmp.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'renders/stills/_tmp.mp4', '-frames:v', '1',
                        'renders/stills/t%06.1f.png' % t])

if __name__ == '__main__' and sys.argv[1] == 'stills':
    stills([float(x) for x in sys.argv[2:]]); sys.exit()
if __name__ == '__main__':
    k, n = int(sys.argv[1]), int(sys.argv[2])
    total = int(TOTAL * FPS)
    if len(sys.argv) > 3:
        a, b = int(float(sys.argv[3]) * FPS), int(float(sys.argv[4]) * FPS)
        render(a, b, 'renders/test_%s.mp4' % sys.argv[3])
    else:
        per = math.ceil(total / n)
        render(k * per, min(total, (k + 1) * per), 'renders/part%d.mp4' % k)
