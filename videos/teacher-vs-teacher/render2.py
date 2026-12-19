"""Teacher vs Teacher rebuild: Sir keyed from the raw green screen, centred over a
newspaper wall, with a reduced set of graphics. Output timeline matches the old edit.
Usage: python render.py <chunk_index> <n_chunks> [t0 t1]   (t0/t1 = test range in seconds)
"""
import json, math, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import uniform_filter

W, H, FPS = 1920, 1080, 25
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

def raw_time_old(t):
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

# ---------------------------------------------------------------- v3 timeline: raw recording, small pauses cut, no inserted cards
import re
SEG2, _o = [], 0.0
for _r0, _r1 in json.load(open('segs_tight.json')):   # built by pausecut.py: long silences shortened to ~0.3 s
    SEG2.append({'o0': _o, 'o1': _o + _r1 - _r0, 'r0': _r0}); _o += _r1 - _r0
TOTAL = round(_o + 3.0, 2)

def raw_time(t):
    for s in SEG2:
        if s['o0'] <= t < s['o1']:
            return s['r0'] + t - s['o0']
    return None

def O(r):
    for s in SEG2:
        L = s['o1'] - s['o0']
        if r < s['r0']:
            return s['o0']
        if r < s['r0'] + L:
            return s['o0'] + r - s['r0']
    return SEG2[-1]['o1']

_W = json.load(open('script/words.json'))
_N = [re.sub(r'[^a-z0-9]', '', w['text'].lower()) for w in _W]
def T(phrase, n=1, k=0, end=False):
    """Output time of word k of the n-th occurrence of `phrase` in the transcript."""
    toks = [re.sub(r'[^a-z0-9]', '', x.lower()) for x in phrase.split()]
    c = 0
    for i in range(len(_N) - len(toks) + 1):
        if _N[i:i + len(toks)] == toks:
            c += 1
            if c == n:
                w = _W[i + k]
                return O(w['end'] if end else w['start'])
    raise KeyError(phrase)

# ---------------------------------------------------------------- graphics (each: start, end, layer, fn, side)
# Full-screen graphics: white paper only for the emotional beats, dark wall for explainers.
LIGHT_FS = {'biz_dhanda', 'seva', 'confused', 'trust', 'quit', 'fighting'}
def set_mode(light):
    global INK, PALE, GREYT, DISC, CARD
    if light: INK, PALE, GREYT, DISC, CARD = (22, 22, 24), (236, 196, 194), (150, 148, 146), (22, 22, 24), (255, 255, 255)
    else: INK, PALE, GREYT, DISC, CARD = (242, 239, 234), (72, 72, 76), (130, 128, 126), (14, 14, 15), (22, 22, 24)
set_mode(True)
G = []
DX = 1250          # right-side offset
LX = 90            # left text column
ZW = 540           # usable width of a side zone
def add(s, e, layer, side='L'):
    def deco(fn): G.append((s, e, layer, fn, side)); return fn
    return deco

def outa(lt, dur): return 1 - ramp(lt, dur - 0.35)

def wrap(txt, fnt, maxw):
    lines, cur = [], ''
    for w_ in txt.split():
        t2 = (cur + ' ' + w_).strip()
        if fnt.getlength(t2) > maxw and cur:
            lines.append(cur); cur = w_
        else:
            cur = t2
    lines.append(cur)
    return lines

_pf = {}
def play(size):
    """Lead-in line font: upright Montserrat SemiBold (no italics), sized to match the old serif's visual size."""
    return mont(int(size * 0.82), 'SemiBold')

HOT = (232, 30, 40)      # red highlight block: white type sits on it, so red never has to read against the wall
def scrim(c, x0, y0, x1, y1, o):
    """Soft dark wash behind a text block so the busy wall doesn't fight the type."""
    k = ('scrim', x1 - x0, y1 - y0)
    if k not in _cache:
        w, h = x1 - x0 + 240, y1 - y0 + 240
        im = Image.new('L', (w, h), 0)
        ImageDraw.Draw(im).rounded_rectangle([120, 120, w - 120, h - 120], radius=60, fill=150)
        im = im.filter(ImageFilter.GaussianBlur(60))
        s = Image.new('RGBA', (w, h), (6, 6, 7, 0)); s.putalpha(im); _cache[k] = s
    put(c, _cache[k], x0 - 120, y0 - 120, alpha=o)

def bwrap(txt, fnt, maxw):
    """Wrap into the fewest lines, then even them out so no word sits alone on the last line."""
    n = len(wrap(txt, fnt, maxw)); w = maxw
    while w > 120 and len(wrap(txt, fnt, w - 10)) == n: w -= 10
    return wrap(txt, fnt, w)

def lead_lines(c, lead, lt, x, ybot, o, size=72, maxw=ZW + 40):
    """Lead-in line, words rising in one after another. Returns the top y."""
    f = play(size); ls = bwrap(lead, f, maxw); lh = int(size * 1.04)
    top = ybot - lh * len(ls)
    n = 0
    for j, ln in enumerate(ls):
        xx = x
        for wd in ln.split():
            a = ramp(lt, 0.05 * n, 0.3) * o; n += 1
            wi, p = text_img(wd, f, WHITE)
            put(c, wi, xx - p, top + j * lh - p + 16 * (1 - a), alpha=a)
            xx += f.getlength(wd + ' ')
    return top

def hot_word(c, word, fnt, x, y, lt, k, o, color):
    """Keyword: white on a red block that wipes in (red), or white with a red underline (white)."""
    wi, p = text_img(word, fnt, WHITE)
    tw, th = wi.width - 2 * p, wi.height - 2 * p
    bb = fnt.getbbox(word)
    cap_top, cap_bot = y + bb[1], y + bb[3]     # the letters' real top and bottom
    a = ramp(lt, k, 0.22) * o
    if color == RED:
        f = ease((lt - k) / 0.28)
        if f > 0.01:
            ImageDraw.Draw(c).rounded_rectangle([x - 18, cap_top - 16, x - 18 + (tw + 36) * f, cap_bot + 16],
                                                radius=12, fill=HOT + (int(255 * o),))
        a = ramp(lt, k + 0.12, 0.2) * o
    sc = 1.0 + 0.06 * (1 - ease((lt - k) / 0.3))
    put(c, wi, x - p, y - p, alpha=a, scale=sc)
    if color != RED:
        sw = int(tw * ease((lt - k - 0.15) / 0.35))
        if sw > 4:
            ImageDraw.Draw(c).rectangle([x, cap_bot + 14, x + sw, cap_bot + 22], fill=HOT + (int(255 * o),))
    return cap_bot + 30

def keyword(lead_t, kw_t, end, lead, word, color=RED, side='L', y=440):
    lead_t = min(lead_t, kw_t)
    lead_t = max(lead_t, kw_t - 1.8)
    @add(lead_t, end, 'front', side)
    def _(c, lt, dur):
        o = outa(lt, dur)
        k = kw_t - lead_t
        fnt = fit_font(word, ZW - 40, 150)
        asc = fnt.getmetrics()[0]
        top = y - (len(bwrap(lead, play(72), ZW + 40)) * 75 if lead else 0) - 20
        scrim(c, LX - 30, top, LX + ZW + 10, y + asc + 40, ramp(lt, 0, 0.4) * o)
        if lead:   # the lead's last line ends a fixed 26 px above the keyword's letters (or its red block)
            lead_lines(c, lead, lt, LX, y + fnt.getbbox(word)[1] - (16 if color == RED else 0) - 26 + 19, o * 0.96)
        hot_word(c, word, fnt, LX, y, lt, k, o, color)

def part(t, end, n, title, hl=None, side='L', y=380):
    @add(t, end, 'front', side)
    def _(c, lt, dur):
        o = outa(lt, dur)
        tf = mont(64, 'Black'); ls = wrap(title, tf, ZW); lh = 80
        scrim(c, LX - 30, y - 10, LX + ZW + 10, y + 100 + lh * len(ls) + 10, ramp(lt, 0, 0.4) * o)
        tg = tag_img('PART 0%d' % n, mont(34, 'ExtraBold'), WHITE, HOT)
        put(c, tg, LX - 22, y - 8 + 10 * (1 - ramp(lt, 0)), alpha=ramp(lt, 0) * o)
        for j, ln in enumerate(ls):
            x = LX
            for k_, wd in enumerate(ln.split()):
                a = ramp(lt, 0.2 + 0.07 * (j * 4 + k_), 0.35) * o
                yy = y + 96 + j * lh + 16 * (1 - a)
                wi, p = text_img(wd, tf, WHITE)
                if hl and hl.lower() in wd.lower() and a > 0.02:
                    ImageDraw.Draw(c).rounded_rectangle([x - 10, yy + 14, x + wi.width - 2 * p + 10, yy + lh + 4],
                                                        radius=10, fill=HOT + (int(255 * a),))
                put(c, wi, x - p, yy - p, alpha=a)
                x += tf.getlength(wd + ' ')

def stack(t0, end, items, side='L', y=300, size=78, num=True, tick=False):
    """items: [(text, time)] stacked; the newest is white, older ones dim."""
    @add(t0, end, 'front', side)
    def _(c, lt, dur):
        o = outa(lt, dur)
        scrim(c, LX - 30, y - 10, LX + ZW + 10, y + int(size * 1.45) * len(items), ramp(lt, 0, 0.4) * o)
        for i, (txt, ti_) in enumerate(items):
            st = ti_ - t0
            a = ramp(lt, st)
            if a <= 0: continue
            cur = i == len(items) - 1 or lt < items[i + 1][1] - t0
            yy = y + i * int(size * 1.45)
            x = LX
            if num:
                ni = tag_img('0%d' % (i + 1), mont(30, 'ExtraBold'), WHITE, HOT)
                put(c, ni, x - 14, yy + size * 0.22, alpha=a * o); x += 74
            if tick:
                d = ImageDraw.Draw(c)
                d.ellipse([x, yy + size * 0.18, x + 44, yy + size * 0.18 + 44], fill=RED + (int(255 * a * o),))
                d.line([(x + 11, yy + size * 0.18 + 23), (x + 19, yy + size * 0.18 + 31), (x + 33, yy + size * 0.18 + 14)],
                       fill=WHITE + (int(255 * a * o),), width=5)
                x += 64
            wi, p = text_img(txt, fit_font(txt, ZW - (x - LX), size), WHITE)
            put(c, wi, x - p, yy - p + 14 * (1 - a), alpha=a * o * (1 if cur else 0.55))

def news_card(t, end, kicker, head, side='L', y=300, rot=-2):
    @add(t, end, 'front', side)
    def _(c, lt, dur):
        key = ('nc', head)
        if key not in _cache:
            el = clipping(520, 250, kicker, head, hash(head) % 97)
            sh = Image.new('RGBA', (el.width + 60, el.height + 60), (0, 0, 0, 0))
            sh.alpha_composite(Image.new('RGBA', el.size, (0, 0, 0, 160)), (30, 42))
            sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(el, (30, 30))
            _cache[key] = sh.rotate(rot, expand=True, resample=Image.BICUBIC)
        im = _cache[key]
        a = ramp(lt, 0, 0.25) * outa(lt, dur)
        put(c, im, LX + 270, y + 150, alpha=a, scale=1.12 - 0.12 * ease(lt / 0.3), anchor='c')

def tag_img(txt, fnt, fg, bg, outline=None, key=None):
    k = ('tag', txt, fg, bg, outline)
    if k not in _cache:
        t_, p = text_img(' %s ' % txt, fnt, fg)
        b = Image.new('RGBA', t_.size, (0, 0, 0, 0))
        ImageDraw.Draw(b).rounded_rectangle([p - 4, p + 6, t_.width - p + 4, t_.height - p], radius=10,
                                             fill=bg, outline=outline, width=6 if outline else 0)
        b.alpha_composite(t_); _cache[k] = b
    return _cache[k]

def slam(c, im, x, y, lt, k, o, rot=0):
    put(c, im, x, y, alpha=ramp(lt, k, 0.12) * o, scale=1.45 - 0.45 * ease((lt - k) / 0.18), anchor='c', rot=rot)

# ================================================================ HOOK
@add(T('ca youtube') - 0.1, T('teacher versus teacher') - 0.05, 'front', 'R')
def ca_yt(c, lt, dur):
    o = outa(lt, dur) * ramp(lt, 0)
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([LX, 400, LX + 120, 484], radius=22, fill=RED + (int(255 * o),))
    d.polygon([(LX + 48, 420), (LX + 48, 464), (LX + 84, 442)], fill=WHITE + (int(255 * o),))
    ti, p = text_img('CA YOUTUBE', anton(84), WHITE)
    put(c, ti, LX + 145 - p, 392 - p, alpha=o)

_tv = T('teacher versus teacher'); _tv2 = T('teacher versus teacher', k=2)
keyword(_tv, _tv, T('ghante') - 0.05, '', 'TEACHER', WHITE, 'L')
keyword(T('versus'), _tv2, T('ghante') - 0.05, 'versus', 'TEACHER', WHITE, 'R')

@add(T('ghante'), T('paid reviews') - 0.05, 'front', 'R')
def hours(c, lt, dur):
    o = outa(lt, dur) * ramp(lt, 0)
    d = ImageDraw.Draw(c)
    cx, cy, r = LX + 90, 440, 80
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED + (int(255 * o),), width=7)
    a1 = lt * 6.0; a2 = lt * 0.5
    d.line([(cx, cy), (cx + 58 * math.sin(a1), cy - 58 * math.cos(a1))], fill=WHITE + (int(255 * o),), width=5)
    d.line([(cx, cy), (cx + 38 * math.sin(a2), cy - 38 * math.cos(a2))], fill=WHITE + (int(255 * o),), width=7)
    ti, p = text_img('HOURS-LONG', anton(70), WHITE); put(c, ti, LX + 200 - p, 375 - p, alpha=o)
    t2, p = text_img('VIDEOS', anton(70), WHITE); put(c, t2, LX + 200 - p, 445 - p, alpha=o)

news_card(T('paid reviews'), T('dhandhe wala') - 0.1, 'CA EDUCATION · INQUIRY', 'Paid review allegations surface', 'L')
keyword(T('ek doosre ko'), T('dhandhe wala'), T('legal case') - 0.1, 'calling each other', 'DHANDHE WALA', RED, 'R')
news_card(T('legal case'), T('kaun sahi') - 0.05, 'CA EDUCATION · LEGAL', 'Personal jibes. Now, legal notices.', 'L', rot=2)
keyword(T('kaun sahi'), T('kaun galat'), T('main is jhagde') + 1.2, 'who’s right,', 'WHO’S WRONG?', WHITE, 'R')

@add(T('hum sab business'), T('jo free lecture') - 0.1, 'full')
def allbiz(c, lt, dur):
    ti, p = text_img('we are all doing', play(84), INK)
    put(c, ti, W / 2, 360 + 14 * (1 - ramp(lt, 0.05)), alpha=ramp(lt, 0.05), anchor='c')
    k = 0.45
    bi, p = text_img('BUSINESS', anton(230), WHITE)
    bw, bh = bi.width - 2 * p, anton(230).getmetrics()[0]
    f = ease((lt - k) / 0.3)
    if f > 0.01:
        x0 = W / 2 - bw / 2 - 40
        ImageDraw.Draw(c).rounded_rectangle([x0, 470, x0 + (bw + 80) * f, 470 + bh * 0.86], radius=18, fill=HOT)
    put(c, bi, W / 2, 470 + bh * 0.43, alpha=ramp(lt, k + 0.12, 0.22), scale=1.06 - 0.06 * ease((lt - k) / 0.35), anchor='c')

_fl = T('jo free lecture', k=1)
stack(_fl, T('aur yeh koi confession') - 0.05,
      [('FREE LECTURES', _fl), ('FREE NOTES', T('jo free notes', k=1)), ('ME TOO', T('main bhi'))], 'R', y=330, size=70,
      num=False, tick=True)
keyword(T('problem business'), T('problem business', k=1), T('aur is video ke end') - 0.05, 'the problem is', 'NOT BUSINESS',
        RED, 'L')

# ================================================================ PART 1
part(T('ladai asal'), T('is jhagde ko dhyaan') + 1.6, 1, 'What is this fight really about?', side='R')

@add(T('ek taraf se'), T('aur beech mein') - 0.05, 'full')
def sides(c, lt, dur):
    if 'sides' not in _cache:
        def dr(d, im):
            d.ellipse([360, 380, 760, 780], fill=RED)
            silhouette(d, 560, 420, 440, fill=INK)
            silhouette(d, 1360, 420, 440, fill=INK)
        _cache['sides'] = shape_layer(dr)
    put(c, _cache['sides'], 0, 0, alpha=ramp(lt, 0, 0.4))
    s0 = T('ek taraf se')
    q1, p = text_img('“WE DON’T DO BUSINESS”', anton(66), INK)
    put(c, q1, 560, 300, alpha=ramp(lt, T('hum business nahi') - s0), anchor='c')
    q2 = tag_img('“THEY DO”', anton(66), WHITE, HOT)
    put(c, q2, 1360, 300, alpha=ramp(lt, T('business toh vo') - s0 + 0.4), anchor='c')
    k = T('trap') - s0
    tr = tag_img('FREE NOTES = TRAP?', anton(64), WHITE, HOT)
    slam(c, tr, 1360, 930, lt, k, 1, rot=-4)

@add(T('aur beech mein'), T('mera opinion') - 0.05, 'full')
def confused(c, lt, dur):
    li, p = text_img('and in the middle...', serif(60), GREYT)
    put(c, li, W / 2, 250, alpha=ramp(lt, 0), anchor='c')
    k = T('beech mein aap', k=2) - T('aur beech mein')
    yi, p = text_img('YOU.', anton(170), INK)
    put(c, yi, W / 2, 420, alpha=ramp(lt, k, 0.2), scale=1.1 - 0.1 * ease((lt - k) / 0.3), anchor='c')
    if 'stud' not in _cache:
        _cache['stud'] = shape_layer(lambda d, im: silhouette(d, 150, 20, 260, fill=(22, 22, 24)), (300, 300))
    put(c, _cache['stud'], W / 2, 700, alpha=ramp(lt, k + 0.2), anchor='c')
    rnd = random.Random(2)
    for i in range(6):
        ang = -2.6 + i * 0.42; a = ramp(lt, k + 0.4 + 0.12 * i, 0.25)
        qi, p = text_img('?', anton(70), RED)
        put(c, qi, W / 2 + 230 * math.cos(ang), 700 + 190 * math.sin(ang) + 6 * math.sin(lt * 3 + i), alpha=a, anchor='c')
keyword(T('mera opinion'), T('aadi sach'), T('free denne ka') + 0.8, 'my opinion: both are', 'HALF TRUE', RED, 'L')

@add(T('funnel') - 0.1, T('yeh hi model') + 1.2, 'full')
def funnel(c, lt, dur):
    s0 = T('funnel') - 0.1
    gi, p = text_img('FUNNEL', anton(300), PALE)
    put(c, gi, W / 2, 330, alpha=ramp(lt, 0.1, 0.6), anchor='c')
    names = ['FREE VIDEO', 'VIEWS', 'TRUST', 'ADMISSION']
    times = [T('free videos') - s0, T('se views') - s0 + 0.15, T('se trust') - s0 + 0.15, T('se admission') - s0 + 0.15]
    xs = [360, 760, 1160, 1560]
    d = ImageDraw.Draw(c)
    for i in range(3):
        f = ease((lt - times[i + 1] + 0.3) / 0.3)
        if f > 0: d.line([xs[i] + 105, 620, xs[i] + 105 + (400 - 210) * f, 620], fill=GREYT, width=4)
    for i, (n, t0, x) in enumerate(zip(names, times, xs)):
        a = ramp(lt, t0, 0.25)
        if a <= 0: continue
        last = i == len(names) - 1 or lt < times[i + 1]
        r = int(105 * (0.75 + 0.25 * a))
        d.ellipse([x - r, 620 - r, x + r, 620 + r], fill=RED if last else CARD, outline=RED if last else INK, width=3)
        ti, p = text_img(n, mont(26, 'Bold'), WHITE if last else INK)
        put(c, ti, x, 620, alpha=a, anchor='c')

keyword(T('dosre ko dhande') if False else T('dhande wala') - 1.0, T('dhande wala'), T('kyuki haumari') + 0.3,
        'teachers calling each other', 'DHANDE WALA?', RED, 'R')

# ================================================================ PART 2
part(T('part number 2'), T('aap ne ek shabd') + 0.2, 2, '“Dhanda” is not an insult', hl='dhanda', side='L')

# ---- green rupee notes for the "dhanda" moments
def note_img():
    if 'note' not in _cache:
        im = Image.new('RGBA', (300, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 299, 149], radius=10, fill=(46, 138, 84), outline=(26, 96, 56), width=3)
        d.rounded_rectangle([12, 12, 287, 137], radius=6, outline=(150, 210, 165), width=3)
        d.ellipse([196, 32, 282, 118], fill=(70, 168, 108), outline=(150, 210, 165), width=3)
        t1, p = text_img('₹500', anton(64), (236, 248, 238)); im.alpha_composite(t1, (24 - p, 36 - p))
        t2, p = text_img('₹', anton(52), (236, 248, 238)); im.alpha_composite(t2, (239 - t2.width // 2, 75 - t2.height // 2))
        sh = Image.new('RGBA', (340, 190), (0, 0, 0, 0))
        sh.alpha_composite(Image.new('RGBA', (300, 150), (0, 0, 0, 70)), (24, 28))
        sh = sh.filter(ImageFilter.GaussianBlur(8)); sh.alpha_composite(im, (20, 20))
        _cache['note'] = sh
    return _cache['note']

def money_rain(c, lt, t0, n=12, seed=3, area=(0, W), floor=1000):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(area[0] + 120, area[1] - 120); delay = t0 + rnd.uniform(0, 0.9)
        rot0 = rnd.uniform(-40, 40); spin = rnd.uniform(-25, 25); sc = rnd.uniform(0.55, 0.85)
        f = ease((lt - delay) / 1.1)
        if lt < delay: continue
        y = -120 + (floor - rnd.uniform(0, 160) + 120) * f
        put(c, note_img(), x, y, alpha=min(1, (lt - delay) / 0.15), scale=sc, anchor='c', rot=rot0 + spin * (1 - f))

@add(T('aap ne ek shabd'), T('teaching ek noble') - 0.05, 'full')
def biz_dhanda(c, lt, dur):
    s0 = T('aap ne ek shabd')
    bi, p = text_img('BUSINESS', anton(170), INK)
    put(c, bi, W / 2, 330, alpha=ramp(lt, min(0.3, T('sunao ka business', k=2) - s0)), anchor='c')
    k = T('dhanda') - s0
    eq, p = text_img('=', anton(110), GREYT)
    put(c, eq, W / 2, 470, alpha=ramp(lt, k - 0.3), anchor='c')
    money_rain(c, lt, k - 0.1, n=14)
    di, p = text_img('DHANDA', anton(230), RED)
    put(c, di, W / 2, 640, alpha=ramp(lt, k, 0.2), scale=1.12 - 0.12 * ease((lt - k) / 0.3), anchor='c')

keyword(T('teaching ek noble'), T('noble profession'), T('ab ek c.a.') - 0.05 if False else T('lines aapne') + 1.5,
        'teaching is a', 'NOBLE PROFESSION', WHITE, 'L')
keyword(T('kya wo sewa'), T('professional services'), T('toh teachers fees') - 0.05,
        'you’ll charge fees too. Seva? No:', 'PROFESSIONAL SERVICE', WHITE, 'R')
keyword(T('toh teachers fees'), T('dhanda kese'), T('studio current') - 0.05, 'so how is a teacher’s fee', 'DHANDA?', RED, 'L')

@add(T('studio current') - 0.1, T('toh mai seeda') - 0.05, 'full')
def fees(c, lt, dur):
    s0 = T('studio current') - 0.1
    d = ImageDraw.Draw(c)
    cx, cy = 960, 560
    nodes = [('STUDIO RENT', 600, 330, T('studio current')), ('EDITORS & TEAM', 1320, 330, T('editors aur team')),
             ('NOTES PRINTING', 600, 790, T('notes ke printing')), ('TEACHER’S HOME', 1320, 790, T('teacher ka apna ghar'))]
    kf = T('fees se chalta') - s0
    for n, x, y, tt in nodes:
        a = ramp(lt, tt - s0, 0.25)
        if a <= 0: continue
        fl = ease((lt - kf) / 0.4)
        if fl > 0: d.line([x, y, x + (cx - x) * fl, y + (cy - y) * fl], fill=GREYT, width=4)
        r = 112
        d.ellipse([x - r, y - r, x + r, y + r], fill=RED)
        for j, ln in enumerate(wrap(n, mont(26, 'Bold'), 180)):
            ti, p = text_img(ln, mont(26, 'Bold'), WHITE)
            put(c, ti, x, y - 16 + j * 32, alpha=a, anchor='c')
    a = ramp(lt, kf, 0.3)
    if a > 0:
        d.ellipse([cx - 125, cy - 125, cx + 125, cy + 125], fill=DISC, outline=INK, width=4)
        ti, p = text_img('FEES', anton(80), WHITE)
        put(c, ti, cx, cy, alpha=a, anchor='c')

keyword(T('bhi marketing') - 1.2, T('bhi marketing', k=1), T('jab koi khudgo') - 0.05, 'and this video too is', 'MARKETING',
        WHITE, 'R')

@add(T('sewa aur'), T('kyunki sewa') + 0.8, 'full')
def seva(c, lt, dur):
    s0 = T('sewa aur')
    t1 = tag_img('SEVA', anton(120), WHITE, DISC)
    put(c, t1, 560, 470, alpha=ramp(lt, 0, 0.25), anchor='c', scale=1.1 - 0.1 * ease(lt / 0.3))
    vs, p = text_img('vs', serif(80), GREYT); put(c, vs, W / 2, 470, alpha=ramp(lt, 0.3), anchor='c')
    k = T('dhanda bolta') - s0
    money_rain(c, lt, k - 0.1, n=9, seed=8, area=(1060, 1760), floor=900)
    t2 = tag_img('DHANDA', anton(120), WHITE, RED)
    slam(c, t2, 1360, 470, lt, k, 1, rot=-3)


# ================================================================ PART 3
part(T('part number 3') if False else T('ab aate hain part'), T('aaj jitni accessible') - 0.1, 3, 'Every teacher’s speciality',
     side='L')
keyword(T('aaj jitni accessible'), T('accessible'), T('koi concept') - 0.05, 'CA study has never been this', 'ACCESSIBLE',
        WHITE, 'R')
stack(T('koi concept'), T('concept wala teacher') - 0.05,
      [('CONCEPTS', T('koi concept')), ('EXAM STEPS', T('exam ke steps')), ('FREE NOTES', T('free notes deka')),
       ('MOTIVATION', T('koi motivation', k=1))], 'L', y=270, size=74)

@add(T('anuj jalota'), T('lekin iska matlab') - 0.05, 'front', 'R')
def anuj(c, lt, dur):
    o = outa(lt, dur) * ramp(lt, 0)
    x = LX + 30; y = 360
    nf = anton(76); ti, p = text_img('ANUJ JALOTA SIR', nf, WHITE)
    bb = nf.getbbox('ANUJ JALOTA SIR')
    put(c, ti, x - p, y - bb[1] - p + 10 * (1 - o), alpha=o)          # name letters start exactly at y
    yy = y + (bb[3] - bb[1]) + 24
    lf = mont(44, 'SemiBold')
    for j, ln in enumerate(('made CA study', 'simple for')):
        lb = lf.getbbox(ln); t2, p = text_img(ln, lf, WHITE)
        put(c, t2, x - p, yy - lb[1] - p, alpha=o * 0.95); yy += (lb[3] - lb[1]) + 16
    yy += 10
    t3 = tag_img('LAKHS OF STUDENTS', mont(40, 'ExtraBold'), WHITE, HOT)
    a3 = ramp(lt, T('lakhon students') - T('anuj jalota')) * o
    put(c, t3, x - 22, yy - 14, alpha=a3)                            # tag text lines up with the name above
    ImageDraw.Draw(c).rectangle([LX, y - 6, LX + 8, yy + t3.height - 14], fill=RED + (int(255 * o),))

keyword(T('blame mat karo') - 1.4, T('blame mat karo'), T('haar teacher apni') + 0.5, 'free lectures, free notes: don’t',
        'BLAME', RED, 'L')
keyword(T('galat kya hai') - 1.0, T('galat kya hai'), T('paheli cheez') - 0.05, 'then what is', 'WRONG?', RED, 'R')

# ================================================================ PART 4
part(T('paheli cheez'), T('as teachers camera') + 0.6, 4, 'Language that doesn’t suit a teacher', hl='language', side='L')

@add(T('language'), T('business karna galat nahi hai', 2 if False else 1) - 0.05, 'behind')
def language(c, lt, dur):
    gi, p = text_img('LANGUAGE', anton(300), (70, 70, 74))
    a = ramp(lt, 0, 0.6) * (1 - ramp(lt, dur - 0.5, 0.5)) * 0.85
    put(c, gi, W / 2, 560, alpha=a, anchor='c', scale=1 + 0.04 * lt / dur)

stack(T('taane', 2), T('business karna galat') - 0.05,
      [('TAUNTS', T('taane', 2)), ('PERSONAL COMMENTS', T('personal comments')), ('ABUSIVE THUMBNAILS', T('thumbnails') - 0.5)],
      'R', y=320, size=64, num=False)
keyword(T('views ke liye') - 0.2, T('views ke liye'), T('jo language apni') - 0.05, 'changing who you are for', 'VIEWS', RED,
        'L')

# ================================================================ PART 5
part(T('dosre cheez hai pr'), T('free lecture problem') + 0.9, 5, 'PR: why it’s wrong, and who loses', hl='pr', side='R')
keyword(T('free lecture problem'), T('paid reviews problem'), T('pr ka matlab') - 0.05, 'free lectures aren’t the problem.',
        'PAID REVIEWS', RED, 'L')

@add(T('aur ye 3'), T('reel mein') - 0.05, 'full')
def three(c, lt, dur):
    gi, p = text_img('PAID PR', anton(260), PALE)
    put(c, gi, W / 2, 250, alpha=ramp(lt, 0.1, 0.6), anchor='c')
    d = ImageDraw.Draw(c)
    for i, (n, x) in enumerate([('REVIEWS', 560), ('VIEWS', 960), ('TOPPERS', 1360)]):
        k = 0.3 + 0.25 * i if i else T('pahela reviews', k=1) - T('aur ye 3')
        a = ramp(lt, min(k, 0.8 + 0.25 * i))
        if a <= 0: continue
        d.ellipse([x - 120, 440, x + 120, 680], fill=RED if i == 0 and lt > k else DISC, outline=INK, width=3)
        ti, p = text_img(n, mont(32, 'Bold'), WHITE)
        put(c, ti, x, 560, alpha=a, anchor='c')

@add(T('honest reviews') - 0.2, T('aur student ko offers') - 0.05, 'full')
def reviews(c, lt, dur):
    gi, p = text_img('REVIEWS', anton(200), PALE)
    put(c, gi, W / 2, 175, alpha=ramp(lt, 0.1, 0.6), anchor='c')
    d = ImageDraw.Draw(c)
    star = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 52)
    for j in range(4):
        a = ramp(lt, 0.15 * j)
        y = 380 + j * 130
        d.rounded_rectangle([W / 2 - 280, y, W / 2 + 280, y + 96], radius=48, fill=(255, 255, 255, int(255 * a)),
                            outline=(210, 206, 200, int(255 * a)), width=2)
        si, p = text_img('★ ★ ★ ★ ★', star, RED)
        put(c, si, W / 2, y + 48, alpha=a, anchor='c')
    k = T('budget') - T('honest reviews') + 0.2
    slam(c, tag_img('₹ PAID', anton(130), RED, (255, 255, 255), RED), W / 2 + 230, 600, lt, k, 1, rot=12)

@add(T('5 star review'), T('dosre reviews') - 0.05, 'front', 'R')
def offer(c, lt, dur):
    o = outa(lt, dur)
    s0 = T('5 star review')
    slam(c, tag_img('5-STAR REVIEW', anton(70), WHITE, RED), LX + 260, 380, lt, 0, o, rot=-3)
    eq, p = text_img('=', anton(80), WHITE); put(c, eq, LX + 260, 490, alpha=ramp(lt, 0.6) * o, anchor='c')
    slam(c, tag_img('FREE NOTES', anton(80), (20, 20, 20), (245, 242, 236)), LX + 260, 600, lt, T('free notes milenge') - s0, o,
         rot=3)

@add(T('youtube ke apne rule'), T('aur fake engagement') + 0.4, 'front', 'L')
def views(c, lt, dur):
    o = outa(lt, dur)
    s0 = T('youtube ke apne rule')
    li, p = text_img('VIEWS', mont(30, 'Bold'), WHITE, track=8)
    put(c, li, LX - p, 360 - p, alpha=ramp(lt, 0) * o)
    k = T('ad ki tari') - s0
    v = 254447 + (1840000 - 254447) * ease((lt - k) / 2.5)
    ni, p = text_img(inr(v), anton(130), WHITE)
    put(c, ni, LX - p, 400 - p, alpha=ramp(lt, 0.1) * o)
    k2 = T('public view') - s0
    if lt > k2:
        put(c, tag_img('INCLUDES AD VIEWS', mont(28, 'ExtraBold'), WHITE, RED), LX - 6, 580, alpha=ramp(lt, k2, 0.2) * o)

keyword(T('aur fake engagement') + 0.2, T('aur fake engagement', k=1) + 0.1, T('toppers') - 0.05, 'so common that YouTube made a policy:',
        'FAKE ENGAGEMENT', RED, 'R')

@add(T('toppers'), T('to bachon ab') - 0.05, 'front', 'L')
def topper(c, lt, dur):
    o = outa(lt, dur)
    s0 = T('toppers')
    if 'topper' not in _cache:
        def dr(d, im):
            d.rounded_rectangle([0, 0, 340, 460], radius=16, fill=(30, 28, 28), outline=(110, 110, 110), width=3)
            silhouette(d, 170, 110, 230, fill=(70, 68, 68))
        im = shape_layer(dr, (341, 461))
        t1, p = text_img('TOPPER', mont(30, 'Bold'), RED, track=6); im.alpha_composite(t1, (170 - t1.width // 2, 30 - p))
        t2, p = text_img('AIR 1', mont(34, 'Bold'), WHITE, track=3); im.alpha_composite(t2, (170 - t2.width // 2, 395 - p))
        _cache['topper'] = im
    put(c, _cache['topper'], LX, 290 + 20 * (1 - ramp(lt, 0, 0.5)), alpha=ramp(lt, 0) * o)
    k = T('humara student') - s0
    for i, (dk, dx, dy, r) in enumerate([(0, 0, 160, 8), (0.35, 30, 270, -6), (0.7, -10, 380, 4)]):
        slam(c, tag_img('OUR STUDENT', anton(54), WHITE, HOT), LX + 175 + dx, 290 + dy, lt, k + dk, o, rot=r)

@add(T('marketing kahi'), T('business such') - 0.05, 'front', 'R')
def mkt_pr(c, lt, dur):
    o = outa(lt, dur)
    s0 = T('marketing kahi')
    for i, (head, sub, tt, col) in enumerate([('MARKETING', '“come, see for yourself”', 0, (40, 40, 42)),
                                             ('PR', '“others say he’s the best”', T('pr kahi') - s0, RED)]):
        a = ramp(lt, tt) * o
        if a <= 0: continue
        y = 300 + i * 210
        k = ('mk', i)
        if k not in _cache:
            im = Image.new('RGBA', (520, 180), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([0, 0, 519, 179], radius=16, fill=col)
            t1, p = text_img(head, anton(72), WHITE); im.alpha_composite(t1, (28 - p, 20 - p))
            t2, p = text_img(sub, mont(28, 'SemiBold'), WHITE); im.alpha_composite(t2, (30 - p, 118 - p))
            _cache[k] = im
        put(c, _cache[k], LX + 20 * (1 - a), y, alpha=a)

keyword(T('business such'), T('pr jhoot'), T('aur iss jhoot') + 0.3, 'business is the truth.', 'PR IS A LIE', RED, 'L')

@add(T('ek naya teacher'), T('dosre rahe') - 0.05, 'front', 'R')
def bars(c, lt, dur):
    o = outa(lt, dur)
    if o < 0.02: return
    s0 = T('ek naya teacher')
    d = ImageDraw.Draw(c)
    base = 760
    k = T('numbers khareede') - s0
    h1 = 200 * ease((lt - 0.3) / 0.8)
    h2 = 120 * ease((lt - 0.6) / 0.8) + 360 * ease((lt - k) / 0.6)
    for x, h, fill, lab in [(LX + 120, h1, (225, 225, 225), 'REAL'), (LX + 330, h2, RED, 'BOUGHT')]:
        if h > 1: d.rounded_rectangle([x, base - h, x + 150, base], radius=8, fill=fill + (int(255 * o),))
        ti, p = text_img(lab, mont(30, 'Bold'), fill if lab == 'BOUGHT' else WHITE, track=4)
        put(c, ti, x + 75, base + 40, alpha=ramp(lt, 0.2) * o, anchor='c')

def fig(c, x, top, size, col, alpha=1.0, key=None):
    """Person silhouette as a cached layer, so it can float, fade and slide."""
    k = ('fig', size, col)
    if k not in _cache:
        im = Image.new('RGBA', (int(size * 1.1), int(size * 1.35)), (0, 0, 0, 0))
        silhouette(ImageDraw.Draw(im), im.width / 2, 4, size, fill=col); _cache[k] = im
    put(c, _cache[k], x - _cache[k].width / 2, top, alpha=alpha)

@add(T('pressure aata'), T('matlab paid pr') - 0.05, 'full')
def quit(c, lt, dur):
    """Pressure gauge climbs and shakes; the honest teacher's students drain away; 'buy reviews?'; he walks out."""
    s0 = T('pressure aata')
    k_t, k_s, k_b, k_q = (T('je teacher') - s0, T('student nahi aare') - s0, T('reviews khareetne') - s0, T('teachingi chhot') - s0)
    o = ramp(lt, 0)
    d = ImageDraw.Draw(c)
    # gauge (left)
    cx, cy, r = 520, 560, 230
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(205, 202, 198, int(255 * o)), width=30)
    v = min(0.97, ease(lt / 1.4) * 0.55 + 0.42 * ease((lt - k_s) / 2.5)) + 0.012 * math.sin(lt * 23) * ramp(lt, 1.0)
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 180 + 180 * v, fill=RED + (int(255 * o),), width=30)
    ang = math.pi * (1 - v)
    d.line([(cx, cy), (cx + (r - 46) * math.cos(ang), cy - (r - 46) * math.sin(ang))], fill=INK + (int(255 * o),), width=8)
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=INK + (int(255 * o),))
    ti, p = text_img('PRESSURE', mont(42, 'ExtraBold'), INK, track=8)
    put(c, ti, cx, cy + 62, alpha=o, anchor='c')
    # honest teacher (right) with his students draining away
    tx = 1340 + 520 * ease((lt - k_q - 0.3) / 1.2)
    ta = ramp(lt, k_t, 0.3) * (1 - ramp(lt, k_q + 0.6, 0.8))
    bob = 4 * math.sin(lt * 2.2)
    fig(c, tx, 300 + bob, 230, INK, ta)
    if lt > k_t:
        put(c, tag_img('HONEST TEACHER', mont(32, 'ExtraBold'), WHITE, INK), tx, 250 + bob, alpha=ta, anchor='c')
    for i in range(6):                      # students in front of him, leaving one by one
        sx = 1110 + i * 92; leave = k_s + 0.25 * i
        f = ease((lt - leave) / 0.7)
        fig(c, sx + 140 * f, 640 + 6 * math.sin(lt * 3 + i) + 40 * f, 110, (150, 148, 146), ramp(lt, k_t + 0.4 + 0.05 * i, 0.3) * (1 - f))
    if lt > k_s:
        put(c, text_img('students stop coming', mont(36, 'SemiBold'), GREYT)[0], 1340, 860, alpha=ramp(lt, k_s, 0.3) * (1 - ramp(lt, k_q, 0.3)), anchor='c')
    # the temptation
    if lt > k_b:
        ba = ramp(lt, k_b, 0.25) * (1 - ramp(lt, k_q + 0.6, 0.5))
        bb = tag_img('BUY REVIEWS TOO?', anton(64), WHITE, RED)
        put(c, bb, 1340, 170 + 5 * math.sin(lt * 3), alpha=ba, scale=1.2 - 0.2 * ease((lt - k_b) / 0.25), anchor='c', rot=-2)
    if lt > k_q:
        slam(c, tag_img('…OR QUIT TEACHING', anton(96), WHITE, RED), W / 2, 900, lt, k_q, o, rot=-3)

@add(T('tisra'), T('isli mai aan') - 0.05, 'full')
def trust(c, lt, dur):
    """One paid review knocks down years of work, then every teacher is doubted, then TRUST cracks."""
    s0 = T('tisra')
    k_r, k_y, k_g, k_d, k_t = (T('paid negative') - s0, T('saalon ki mehnat') - s0, T('gara daata') - s0,
                               T('har teacher pe') - s0 if False else T('teacher pe shakarne') - s0, T('barusa sabka') - s0)
    k_st = T('student se pe') - s0 if False else T('aisi baate') - s0
    br = ease((lt - k_t - 0.2) / 0.6)
    # big pale TRUST behind everything, cracking at the end
    gi, p = text_img('TRUST', anton(380), PALE)
    a = ramp(lt, 0.0, 0.8)
    if br <= 0:
        put(c, gi, W / 2, 470, alpha=a * 0.9, anchor='c', scale=1 + 0.01 * lt / dur)
    else:
        lw = gi.width // 2
        put(c, gi.crop((0, 0, lw, gi.height)), W / 2 - lw - 30 * br, 470 - gi.height // 2 + 20 * br, alpha=a, rot=3 * br)
        put(c, gi.crop((lw, 0, gi.width, gi.height)), W / 2 + 30 * br, 470 - gi.height // 2 + 20 * br, alpha=a, rot=-3 * br)
        pts = [(W / 2, 250), (W / 2 + 18, 350), (W / 2 - 14, 450), (W / 2 + 16, 560), (W / 2 - 10, 690)]
        ImageDraw.Draw(c).line(pts[:int(1 + 4 * br) + 1], fill=RED, width=7)
    put(c, tag_img('03', anton(60), WHITE, RED), 140, 110, alpha=ramp(lt, 0), anchor='c')
    phase1 = 1 - ramp(lt, k_st, 0.4)
    if phase1 > 0:
        # years of work: blocks stacking up, then knocked down by the review card
        fall = ease((lt - k_g) / 0.7)
        rnd = random.Random(4)
        for i in range(7):
            bk = k_y + 0.14 * i
            if lt < bk: continue
            bx, by = 1320, 840 - i * 78
            dx = rnd.uniform(40, 260) * fall; dy = rnd.uniform(0.2, 1) * 300 * fall ** 1.6; rr = rnd.uniform(-50, 50) * fall
            blk = tag_img(str(2015 + i), mont(44, 'ExtraBold'), WHITE, INK)
            put(c, blk, bx + dx, by + dy, alpha=ramp(lt, bk, 0.15) * phase1 * (1 - 0.6 * fall), anchor='c', rot=rr)
        if lt > k_y:
            put(c, text_img('years of hard work', mont(40, 'SemiBold'), GREYT)[0], 1320, 930, alpha=ramp(lt, k_y, 0.3) * phase1 * (1 - fall), anchor='c')
        # the review card flies in and hits the stack
        hit = ease((lt - k_g + 0.5) / 0.5)
        if lt > k_r:
            k_ = ('rev1',)
            if k_ not in _cache:
                im = Image.new('RGBA', (520, 170), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
                dd.rounded_rectangle([0, 0, 519, 169], 18, fill=(255, 255, 255), outline=(210, 206, 200), width=3)
                si, _ = text_img('★☆☆☆☆', font('DejaVuSans.ttf', 44) if False else mont(44, 'Bold'), RED)
                dd.text((28, 22), '1 / 5', font=anton(56), fill=RED)
                dd.text((150, 30), 'PAID REVIEW', font=mont(36, 'ExtraBold'), fill=INK)
                dd.text((150, 88), '“don’t join this teacher”', font=mont(28, 'SemiBold'), fill=GREYT)
                _cache[k_] = im
            rx = 520 + 560 * hit + 10 * math.sin(lt * 2); ry = 520 - 60 * hit + 6 * math.sin(lt * 2.6)
            put(c, _cache[k_], rx, ry, alpha=ramp(lt, k_r, 0.25) * phase1, anchor='c', rot=-4 + 10 * hit,
                scale=1.15 - 0.15 * ease((lt - k_r) / 0.3))
    if lt > k_st:
        # every teacher in a row, each gets a red question mark
        for i in range(5):
            x = 400 + i * 280; ph = 4 * math.sin(lt * 2 + i)
            fig(c, x, 560 + ph, 170, INK, ramp(lt, k_st + 0.08 * i, 0.3) * (1 - 0.5 * br))
            qk = k_d - 1.0 + 0.3 * i
            if lt > qk:
                qi, p = text_img('?', anton(110), RED)
                put(c, qi, x, 500 + ph, alpha=ramp(lt, qk, 0.15) * (1 - 0.5 * br), scale=1.4 - 0.4 * ease((lt - qk) / 0.2), anchor='c')
        put(c, tag_img('EVERY TEACHER IS DOUBTED', anton(66), WHITE, RED), W / 2, 920, alpha=ramp(lt, k_d - 0.2, 0.3) * (1 - br), anchor='c')
    if lt > k_t:
        put(c, tag_img('EVERYONE’S TRUST BREAKS. MINE TOO.', anton(66), WHITE, RED), W / 2, 920, alpha=ramp(lt, k_t + 0.3, 0.3), anchor='c')

keyword(T('kisi teacher ke khilaf') - 0.3, T('paid pr ke khilaf'), T('paid reviews bando') - 0.05,
        'not against any teacher. Against', 'PAID PR', RED, 'R')
keyword(T('paid reviews bando'), T('paid reviews bando', k=2), T('toh is sab') - 0.05, 'paid reviews must', 'STOP', RED, 'L')

# ================================================================ PART 6
part(T('part number 6'), T('mai bahar') + 0.4, 6, 'We are all one community', side='R')
keyword(T('center ko hi') - 0.4, T('nahi hai student', k=2), T('toh ek minute') - 0.05, 'at the centre: not a teacher, but', 'THE STUDENT',
        WHITE, 'L')
stack(T('teachers ki ladai'), T('wo students se kya') - 0.05,
      [('VIDEO', T('gante bhar ke videos')), ('REPLY', T('fir unke reply')), ('REPLY TO REPLY', T('fir unke reply', 2))],
      'R', y=320, size=70, num=False)
@add(T('jis teacher pe wo') - 0.2, T('isli teacher se') + 0.6, 'full')
def fighting(c, lt, dur):
    li, p = text_img('the teacher they trusted is busy', serif(60), GREYT)
    put(c, li, W / 2, 330, alpha=ramp(lt, 0), anchor='c')
    k = T('ladne mein busy') - (T('jis teacher pe wo') - 0.2)
    fi, p = text_img('FIGHTING', anton(220), RED)
    put(c, fi, W / 2, 520, alpha=ramp(lt, k, 0.2), scale=1.12 - 0.12 * ease((lt - k) / 0.3), anchor='c')
    if 'stud' not in _cache:
        _cache['stud'] = shape_layer(lambda d, im: silhouette(d, 150, 20, 260, fill=(22, 22, 24)), (300, 300))
    put(c, _cache['stud'], W / 2, 830, alpha=ramp(lt, k + 0.5) * 0.9, scale=0.7, anchor='c')
    si, p = text_img('and the student waits alone', mont(32, 'SemiBold'), INK, track=2)
    put(c, si, W / 2, 990, alpha=ramp(lt, k + 0.8), anchor='c')
stack(T('students ke doubts') + 0.3, T('aur pr jayse') - 0.05,
      [('DOUBTS', T('students ke doubts') + 0.4), ('REVISION LECTURE', T('ek revision lecture')),
       ('PRACTICE PAPER', T('ek practice paper'))], 'R', y=320, size=66, num=False, tick=True)

@add(T('ek saath bolon') - 0.3, T('ek community ke tar') + 1.0, 'front', 'L')
def onevoice(c, lt, dur):
    o = outa(lt, dur)
    d = ImageDraw.Draw(c)
    cx, cy = LX + 150, 460
    f = ease((lt - 0.2) / 0.8)
    rnd = random.Random(4)
    for i in range(9):
        ang = rnd.uniform(0, 6.28); rr = rnd.uniform(90, 180) * (1 - f)
        x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=WHITE + (int(255 * o * (1 - f * 0.8)),))
    if f > 0.5:
        r = 26 + 30 * f
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED + (int(255 * o * (f - 0.5) * 2),))
    ti, p = text_img('ONE VOICE', anton(96), WHITE)
    put(c, ti, cx + 110 - p, cy - 60 - p, alpha=ramp(lt, 0.8) * o)

keyword(T('jab wo siye') - 0.3, T('jeet ham'), T('ek last baat') - 0.05, 'when the student becomes a CA,', 'WE ALL WIN', WHITE, 'R')
keyword(T('comment mein'), T('comment mein'), T('aur agar aap') - 0.05, 'tell me in the', 'COMMENTS', WHITE, 'R')
keyword(T('1 lakh') - 0.3, T('apna before'), T('agli video') - 0.05, '1 lakh CA firms, but still no', 'BIG 4?', WHITE, 'L')

@add(T('agli video'), TOTAL + 1, 'full')
def endcard(c, lt, dur):
    ti = tag_img('CA MAHENDRA SIR', mont(32, 'ExtraBold'), WHITE, HOT)
    put(c, ti, W / 2, 470, alpha=ramp(lt, 0.2), anchor='c')
    t2, p = text_img('See you in the next video', mont(64, 'Bold'), INK)
    put(c, t2, W / 2, 560 + 16 * (1 - ramp(lt, 0.4, 0.5)), alpha=ramp(lt, 0.4, 0.5), anchor='c')

# ---------------------------------------------------------------- fill-ins (synced to the spoken line)
keyword(T('toh kya wo lecture'), T('bilkul nahi'), T('dhande wala') - 1.05, 'so was that lecture wrong?', 'NOT AT ALL', RED, 'L')
keyword(T('dono bata'), T('ek sath sach'), T('blame mat karo') - 1.45, 'service and business:', 'BOTH TRUE', WHITE, 'R')
keyword(T('toh ek minute'), T('student ke jege'), T('teachers ki ladai') - 0.05, 'for one minute,', 'BE THE STUDENT', WHITE, 'R')
keyword(T('paid reviews aur fake') if False else T('banh hoon') - 1.6, T('banh hoon'), T('sure sonai') - 1.3, 'paid reviews and fake claims must', 'END', RED, 'R')

print('graphics:', len(G), 'total', TOTAL, file=sys.stderr)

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
def idle(im, lt, dur, push=0.035, fl=6.0):
    # never let a graphic sit frozen: a slow push-in over its life plus a gentle float
    bb = im.getbbox()
    if not bb: return im
    sc = 1 + push * min(1, lt / max(dur, 1)); dy = fl * math.sin(lt * 1.6)
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    return im.transform(im.size, Image.AFFINE, (1 / sc, 0, cx - cx / sc, 0, 1 / sc, cy - cy / sc - dy / sc), Image.BICUBIC)

def draw_side(cv, items, t):
    for s, e, l, fn, sd in items:
        tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fn(tmp, t - s, e - s)
        tmp = idle(tmp, t - s, e - s)
        if sd == 'R':
            cv.alpha_composite(tmp.crop((0, 0, W - DX, H)), (DX, 0))
        else:
            cv.alpha_composite(tmp)

WALL = None
def render(f0, f1, out):
    global WALL, FSBG, FSBG_D, FSBG_L
    if WALL is None: WALL = build_wall()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    shade = 1 - 0.16 * np.clip(rr, 0, 1.2) ** 2          # light grey-white with a soft vignette
    FSBG = np.stack([239 * shade, 237 * shade, 233 * shade], -1).astype(np.float32)
    fsb = Image.fromarray(WALL[60:60 + H, 60:60 + W].astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    FSBG_D = np.asarray(fsb, np.float32) * 0.55
    FSBG_L = FSBG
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
        act = [x for x in G if x[0] <= t < x[1]]
        full = [x for x in act if x[2] == 'full']
        fa = 0.0
        for s, e, l, fn, sd in full:
            u_ = max(0.0, min(1, (t - s) / 0.6, (e - t) / 0.6)); fa = max(fa, u_ * u_ * (3 - 2 * u_))   # 0.6 s eased dissolve
        if frame is None: fa = 1.0
        img = None
        if fa < 1:
            bg = wall_at(t).copy()
            beh = [x for x in act if x[2] == 'behind']
            if beh:
                cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                draw_side(cv, beh, t)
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
                draw_side(cv, front, t)
                ca = np.asarray(cv, np.float32); al2 = ca[..., 3:4] / 255
                bg = bg * (1 - al2) + ca[..., :3] * al2
            img = bg
        if fa > 0:
            light = any(x[3].__name__ in LIGHT_FS for x in full)
            set_mode(light)
            cv = Image.fromarray((FSBG_L if light else FSBG_D).astype(np.uint8)).convert('RGBA')
            for s, e, l, fn, sd in full: fn(cv, t - s, e - s)
            s_, e_ = full[0][0], full[0][1]
            cv = idle(cv, t - s_, e_ - s_, push=0.04, fl=0)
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
