"""Assemble render2.py from render.py's helpers/Sir/main and graphics2.py (v3 timeline)."""
src = open('render.py').read().split('\n')
head, tail = src[:200], src[577:]
r = '\n'.join(head) + '\n' + open('graphics2.py').read() + '\n' + '\n'.join(tail)
R = [("""        act = [(s, e, l, fn) for (s, e, l, fn) in G if s <= t < e]
        full = [x for x in act if x[2] == 'full']
        fa = 0.0
        for s, e, l, fn in full:""", """        act = [x for x in G if x[0] <= t < x[1]]
        full = [x for x in act if x[2] == 'full']
        fa = 0.0
        for s, e, l, fn, sd in full:"""),
     ("                for s, e, l, fn in beh: fn(cv, t - s, e - s)", "                draw_side(cv, beh, t)"),
     ("                for s, e, l, fn in front: fn(cv, t - s, e - s)", "                draw_side(cv, front, t)"),
     ("            for s, e, l, fn in full: fn(cv, t - s, e - s)", "            for s, e, l, fn, sd in full: fn(cv, t - s, e - s)"),
     ("""# ---------------------------------------------------------------- main
def render(f0, f1, out):
    global WALL, FSBG
    WALL = build_wall()""", """# ---------------------------------------------------------------- main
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
    if WALL is None: WALL = build_wall()"""),
     ("""    fsb = Image.fromarray(WALL[60:60 + H, 60:60 + W].astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    FSBG = np.asarray(fsb, np.float32) * 0.55""", """    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    shade = 1 - 0.16 * np.clip(rr, 0, 1.2) ** 2          # light grey-white with a soft vignette
    FSBG = np.stack([239 * shade, 237 * shade, 233 * shade], -1).astype(np.float32)
    fsb = Image.fromarray(WALL[60:60 + H, 60:60 + W].astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    FSBG_D = np.asarray(fsb, np.float32) * 0.55
    FSBG_L = FSBG"""),
     ("""            cv = Image.fromarray(FSBG.astype(np.uint8)).convert('RGBA')
            for s, e, l, fn, sd in full: fn(cv, t - s, e - s)""", """            light = any(x[3].__name__ in LIGHT_FS for x in full)
            set_mode(light)
            cv = Image.fromarray((FSBG_L if light else FSBG_D).astype(np.uint8)).convert('RGBA')
            for s, e, l, fn, sd in full: fn(cv, t - s, e - s)
            s_, e_ = full[0][0], full[0][1]
            cv = idle(cv, t - s_, e_ - s_, push=0.04, fl=0)"""),
     ("TOTAL = 493.8\n", ""),
     ("def raw_time(t):\n    for s in SEGS", "def raw_time_old(t):\n    for s in SEGS")]
for a, b in R:
    assert a in r, a[:60]
    r = r.replace(a, b)
open('render2.py', 'w').write(r)
