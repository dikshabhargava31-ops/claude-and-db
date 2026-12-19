"""Teacher vs Teacher, purple long-form edit: scenes. Usage: python purple.py <k> <n> | stills t1 t2 ..."""
from purple_objects import *

def win(lt, a, b, d=0.3):
    return max(0.0, min(ramp(lt, a, d), 1 - ramp(lt, b - 0.25, 0.25)))

def dimmed(lt, k_next): return 1.0 if lt < k_next else 0.5

def ttl(c, words, lt, k=0.0, y=170, size=74, kw=(), lead=None, x=960, o=1.0, sh=True):
    im = title_img(words, size, kw, lead)
    if sh and lt - k < 1.6: im = shimmer(im, (lt - k - 0.3) / 1.2)
    pop(c, im, x, y, lt, k, o, fl=False)

def keyrow(c, x, y, icon, txt, lt, k, o=1.0, size=40, icon_sz=96):
    """Icon tile + keyword, slides in from the graphics side."""
    a = pop(c, glass(icon_sz + 20, icon_sz + 20, active=o > 0.9), x, y, lt, k, o, anchor='lc', fl=False, slide=-40)
    if icon is not None: pop(c, icon, x + 34 + icon_sz / 2, y, lt, k, o, anchor='c', fl=False, slide=-40)
    if txt: pop(c, label(txt, size, WH, f=lambda s: mont(s, 'Black')), x + icon_sz + 70, y, lt, k + 0.08, o, anchor='lc', fl=False, slide=-40)

# ================================================================ PART CARDS
PARTS = [(1, 'What is this fight about?', ('fight',)), (2, '“Dhanda” is not an insult', ('“Dhanda”',)),
         (3, 'Every teacher’s speciality', ('speciality',)), (4, 'Language', ('Language',)),
         (5, 'PR: why it’s wrong', ('PR:',)), (6, 'We are one community', ('community',))]
def ring_img():
    def fn(d, w, h):
        d.circ(w / 2, h / 2, w / 2 - 10, outline=(176, 102, 255, 150), w=4)
        d.circ(w / 2, h / 2, w / 2 - 30, outline=(255, 255, 255, 40), w=2)
    return art(('ring',), 640, 640, fn, glow=10)

def part_card(t0, t1, n):
    _, title, kw = PARTS[n - 1]
    cue(t0, 'impact'); cue(t0 + 0.05, 'whoosh')
    @scene(t0, t1, 'F')
    def _(c, lt, dur, zx):
        cx, cy, R = 960, 440, 300
        put(c, ring_img(), cx, cy, alpha=ramp(lt, 0, 0.5), scale=0.9 + 0.1 * ease(lt / 0.6), anchor='c')
        cur = (n - 1) + ease((lt - 0.2) / 0.9) if n > 1 else 1.0 * ease(lt / 0.9)
        d = ImageDraw.Draw(c)
        for i in range(6):
            a = math.radians(-90 + (i - (cur if n > 1 else n - 1)) * 60 - (1 - ease(lt / 0.9)) * (60 if n == 1 else 0))
            x, y = cx + R * math.cos(a), cy + R * math.sin(a)
            if i + 1 < n: d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=P)
            elif i + 1 == n:
                g = 22 + 4 * math.sin(lt * 4)
                d.ellipse([x - g - 10, y - g - 10, x + g + 10, y + g + 10], fill=P + (60,))
                d.ellipse([x - g, y - g, x + g, y + g], fill=P, outline=WH, width=3)
            else: d.ellipse([x - 12, y - 12, x + 12, y + 12], outline=(255, 255, 255, 170), width=3)
        pop(c, label('PART', 30, SW, f=lambda s: mont(s, 'Bold'), track=12), cx, cy - 90, lt, 0.2, fl=False)
        num, _p = text_img('0%d' % n, blk(170), P, glow=14)
        if lt < 2: num = shimmer(num, (lt - 0.5) / 1.2)
        pop(c, num, cx, cy + 20, lt, 0.3, fl=False)
        ttl(c, title, lt, 0.6, y=850, size=62, kw=kw, sh=False)

# ================================================================ HOOK
t_tv = at('teacher versus teacher', 'whoosh')
@scene(0.0, T('kaun sahi') - 0.15, 'R')
def hook(c, lt, dur, zx, k_tv=t_tv, k_gh=at('ghante') , k_pr=at('paid reviews'), k_dw=at('dhandhe wala', 'pop'),
         k_tn=at('personal'), k_lg=at('legal case', 'stamp')):
    # phase 1: CA YouTube
    a1 = win(lt, 0.0, k_tv + 0.05)
    if a1 > 0:
        pop(c, chip('CA YOUTUBE', 30), zx, 250, lt, 0.25, a1)
        pop(c, o_ytcard('1:58:42'), zx + 60, 520, lt, 0.45, a1 * 0.6, rot=-4)
        pop(c, o_ytcard('2:47:10'), zx - 30, 470, lt, 0.35, a1, rot=3)
    # phase 2: teacher vs teacher
    a2 = win(lt, k_tv, k_gh)
    if a2 > 0:
        pop(c, o_angry(220), zx - 170, 470, lt, k_tv, a2, slide=-60)
        pop(c, o_angry(220), zx + 170, 470, lt, k_tv + 0.35, a2, slide=60)
        pop(c, o_bolt(90), zx, 470, lt, k_tv + 0.55, a2)
        pop(c, label('TEACHER', 28, SW, f=lambda s: mont(s, 'ExtraBold'), track=4), zx - 170, 650, lt, k_tv + .1, a2)
        pop(c, label('TEACHER', 28, SW, f=lambda s: mont(s, 'ExtraBold'), track=4), zx + 170, 650, lt, k_tv + .45, a2)
    # phase 3: what's going on (keyword list)
    a3 = win(lt, k_gh, dur + 1)
    if a3 > 0:
        rows = [(k_gh, o_clock(90), 'HOURS-LONG VIDEOS'), (k_pr, o_stars(18), 'PAID REVIEWS?'),
                (k_dw, o_bubble('DHANDE WALA!', 16), 'NAME-CALLING'), (k_lg, o_gavel(84), 'LEGAL NOTICES')]
        for i, (k, ic, tx) in enumerate(rows):
            nxt = rows[i + 1][0] if i + 1 < len(rows) else 1e9
            keyrow(c, zx - 330, 260 + i * 150, ic, tx, lt, k, a3 * dimmed(lt, nxt), size=38)
        if lt > k_gh: clock_hands(c, zx - 330 + 34 + 48, 260, 90, lt)

t_ks = T('kaun sahi')
@scene(t_ks - 0.15, T('main bas woh') - 0.05, 'F')
def whos(c, lt, dur, zx, k_g=at('kaun galat', 'impact') - t_ks + 0.15, k_side=at('side nahi', 'swipe') - t_ks + 0.15):
    ttl(c, 'Who’s right? Who’s wrong?', lt, 0.0, y=180, size=80, kw=('wrong?',))
    ang = 9 * math.sin(lt * 1.6)
    d = ImageDraw.Draw(c)
    a = math.radians(ang); cx, cy, L = 960, 560, 430
    x1, y1 = cx - L * math.cos(a), cy - L * math.sin(a); x2, y2 = cx + L * math.cos(a), cy + L * math.sin(a)
    o = ramp(lt, 0.2, 0.4)
    if o > 0:
        d.line([(x1, y1), (x2, y2)], fill=WH + (int(255 * o),), width=12)
        d.polygon([(cx, cy + 8), (cx - 50, cy + 90), (cx + 50, cy + 90)], fill=P + (int(255 * o),))
        put(c, o_angry(170), x1 + 60, y1 - 110, alpha=o, anchor='c'); put(c, o_angry(170), x2 - 60, y2 - 110, alpha=o, anchor='c')
    pop(c, o_crowd(900, 150, 18, seed=3), 960, 800, lt, 0.5, 0.8, fl=False)
    if lt > k_side:
        pop(c, xmark(300), 960, 470, lt, k_side, back=False)
        pop(c, chip('NO SIDES', 34), 960, 960, lt, k_side + 0.2)

@scene(T('main bas woh'), T('hum sab business') - 0.05, 'L')
def nosays(c, lt, dur, zx, k=0.2):
    pop(c, o_mic(230), zx, 430, lt, 0.2)
    d = ImageDraw.Draw(c)
    for i in range(3):
        ph = (lt * 0.7 + i / 3) % 1
        rr = 130 + ph * 160
        d.ellipse([zx - rr, 430 - rr, zx + rr, 430 + rr], outline=P + (int(200 * (1 - ph) * ramp(lt, 0.3)),), width=3)
    pop(c, italic('what no one is saying', 46), zx, 690, lt, 0.5)

t_hs = T('hum sab business')
@scene(t_hs, T('aur yeh koi confession') - 0.05, 'F')
def allbiz(c, lt, dur, zx, k_b=at('hum sab business', 'impact', k=2) - t_hs, k_fl=at('jo free lecture', 'tick', k=1) - t_hs,
           k_fn=at('jo free notes', 'tick', k=1) - t_hs, k_me=at('main bhi', 'pop') - t_hs):
    ttl(c, 'We are ALL doing BUSINESS', lt, 0.0, y=150, size=80, kw=('BUSINESS',))
    st = o_store(330, 'BUSINESS')
    u = ease((lt - 0.1) / 0.6)
    if u > 0:
        cr = st.crop((0, int(st.height * (1 - u)), st.width, st.height))
        put(c, cr, 960 - st.width // 2, 620 - cr.height + st.height // 2)
    for i, (k, im, tx) in enumerate(((k_fl, o_ytcard('FREE', 300, 170), 'FREE LECTURES'), (k_fn, o_notes(190), 'FREE NOTES'),
                                     (k_me, o_person(160, WH, 'me'), 'ME TOO'))):
        x = [400, 960, 1520][i] if i != 1 else 1520
        x = [380, 1540, 1540][i]; y = [600, 470, 820][i] if False else [620, 620, 620][i]
        x = [360, 1560, 960][i]; y = [640, 640, 930][i]
        if i == 2: continue
        pop(c, im, x, y, lt, k, slide=-80 if i == 0 else 80)
        pop(c, label(tx, 34, WH, f=lambda s: mont(s, 'Black')), x, y + 150, lt, k + 0.1)
    if lt > k_me:
        pop(c, chip('…AND ME TOO', 36), 960, 960, lt, k_me)

t_cf = T('aur yeh koi confession')
@scene(t_cf, T('ladai asal') - 0.35, 'R')
def truth(c, lt, dur, zx, k_s=at('bas sach', 'stamp') - t_cf, k_pb=at('problem business', 'swipe') - t_cf,
          k_ka=at('kuch aur', 'impact') - t_cf, k_end=at('video ke end', 'rise') - t_cf):
    a1 = win(lt, 0, k_pb)
    if a1 > 0:
        pop(c, o_doc(340, 420, 7, 'CONFESSION?'), zx, 470, lt, 0.1, a1)
        if lt > 0.5: pop(c, xmark(70), zx + 120, 300, lt, 0.5, a1)
        slam(c, o_stamp('TRUTH', 64), zx, 520, lt, k_s, a1, rot=-12)
    a2 = win(lt, k_pb, dur + 1)
    if a2 > 0:
        pop(c, chip('BUSINESS', 34, active=False), zx, 260, lt, k_pb, a2)
        pop(c, label('isn’t the problem', 34, SW, f=lambda s: play(s)), zx, 330, lt, k_pb + 0.2, a2)
        pop(c, o_box(250), zx, 540, lt, k_ka, a2)
        pop(c, label('THE REAL PROBLEM', 32, WH, f=lambda s: mont(s, 'Black')), zx, 700, lt, k_ka + 0.15, a2)
        if lt > k_end:
            d = ImageDraw.Draw(c); x0, x1 = zx - 260, zx + 260; y = 820
            d.rounded_rectangle([x0, y - 5, x1, y + 5], 5, fill=(255, 255, 255, 60))
            f = ease((lt - k_end) / 2.0)
            d.rounded_rectangle([x0, y - 5, x0 + (x1 - x0) * f, y + 5], 5, fill=P)
            d.ellipse([x0 + (x1 - x0) * f - 12, y - 12, x0 + (x1 - x0) * f + 12, y + 12], fill=WH)
            pop(c, label('NOW', 22, SW), x0, y + 36, lt, k_end); pop(c, label('END OF VIDEO', 22, SW), x1, y + 36, lt, k_end)

# ================================================================ PART 1
part_card(T('ladai asal') - 0.35, T('ladai asal') + 3.0, 1)

@scene(T('ladai asal') + 3.0, T('aur beech mein') - 0.05, 'C2')
def sides(c, lt, dur, zx, k_a=at('ek taraf se', 'pop') - T('ladai asal') - 3.0, k_bt=at('business toh vo', 'scribble') - T('ladai asal') - 3.0,
          k_b=at('doosri taraf', 'pop') - T('ladai asal') - 3.0, k_tr=at('trap', 'snap') - T('ladai asal') - 3.0):
    pop(c, o_person(200), LZ, 540, lt, k_a)
    pop(c, label('SIDE A', 26, SW, track=6), LZ, 690, lt, k_a)
    pop(c, o_bubble('We teach for free!', 26, tail='l'), LZ + 30, 330, lt, k_a + 0.2)
    if lt > k_bt:
        pop(c, label('“they do business”  →', 40, PL, f=cav), LZ, 790, lt, k_bt)
    pop(c, o_person(200), RZ, 540, lt, k_b)
    pop(c, label('SIDE B', 26, SW, track=6), RZ, 690, lt, k_b)
    pop(c, o_bubble('Free = a trap!', 26, tail='r'), RZ - 30, 330, lt, k_b + 0.2)
    if lt > k_tr:
        sw = 6 * math.sin((lt - k_tr) * 3)
        pop(c, o_hook(170), RZ + 190, 520, lt, k_tr, rot=sw)

t_bm = T('aur beech mein')
@scene(t_bm, T('mera opinion') - 0.05, 'F')
def you(c, lt, dur, zx, k_y=at('beech mein aap', 'impact', k=2) - t_bm):
    pop(c, italic('and in the middle…', 58), 960, 210, lt, 0.1)
    yi = title_img('YOU.', 190, ('YOU.',)); pop(c, shimmer(yi, (lt - k_y - .2) / 1.2), 960, 380, lt, k_y)
    pop(c, o_person(260, WH, 'you'), 960, 760, lt, k_y + 0.2, fl=False)
    for i in range(6):
        a = -math.pi * (0.15 + 0.7 * i / 5) + 0.1 * math.sin(lt * 2 + i)
        pop(c, qmark(60), 960 + 260 * math.cos(a), 760 + 220 * math.sin(a) - 60, lt, k_y + 0.4 + 0.1 * i)

t_mo = T('mera opinion')
@scene(t_mo, T('wo funnel') - 0.6, 'R')
def halftrue(c, lt, dur, zx, k_h=at('aadi sach', 'snap') - t_mo, k_t=at('trap bhi nahi', 'swipe') - t_mo, k_id=at('pehchaan', 'tick') - t_mo):
    a1 = win(lt, 0, k_t)
    if a1 > 0:
        pop(c, label('MY OPINION', 26, SW, track=8), zx, 250, lt, 0.1, a1)
        sep = 90 * (1 - ease((lt - k_h) / 0.4))
        for sgn, txt in ((-1, 'SIDE A'), (1, 'SIDE B')):
            im = art(('half', sgn), 180, 360, lambda d, w, h, s=sgn: d.chord([0 if s < 0 else -w, 0, w if s < 0 else w, h],
                                                                             90 if s < 0 else 270, 270 if s < 0 else 90, fill=P if s < 0 else PL), glow=8)
            pop(c, im, zx + sgn * (90 + sep), 500, lt, 0.3, a1)
            pop(c, label(txt, 24, WH), zx + sgn * (110 + sep), 710, lt, 0.4, a1)
        if lt > k_h: pop(c, chip('HALF TRUE', 40), zx, 790, lt, k_h, a1)
    a2 = win(lt, k_t, dur + 1)
    if a2 > 0:
        pop(c, o_hook(230), zx, 430, lt, k_t, a2)
        pop(c, xmark(200), zx, 470, lt, k_t + 0.3, a2)
        pop(c, chip('FREE ≠ A TRAP', 36), zx, 700, lt, k_t + 0.3, a2)

t_fu = T('wo funnel') - 0.6
@scene(t_fu, T('lekin usi free') - 0.05, 'F')
def funnel(c, lt, dur, zx, ks=[at('free videos', 'tick') - t_fu, at('se views', 'tick', k=1) - t_fu, at('se trust', 'tick', k=1) - t_fu,
                                at('se admission', 'snap', k=1) - t_fu], k_m=at('yeh hi model', 'whoosh') - t_fu):
    ttl(c, 'The FUNNEL', lt, 0.0, y=150, size=84, kw=('FUNNEL',))
    if lt > 0.3: draw_funnel(c, 640, 560, 520, 560, lt)
    items = [(o_ytcard('FREE', 150, 90), 'FREE VIDEO'), (o_eye(110), 'VIEWS'), (o_hand(120), 'TRUST'), (o_cap(120), 'ADMISSION')]
    for i, ((im, tx), k) in enumerate(zip(items, ks)):
        y = 330 + i * 150
        o = 1.0 if (i + 1 == len(ks) or lt < ks[i + 1]) else 0.55
        keyrow(c, 1080, y, im, tx, lt, k, o, size=44, icon_sz=110)
        if i and lt > k:
            d = ImageDraw.Draw(c); d.line([(1080 + 65, y - 95), (1080 + 65, y - 60)], fill=P, width=4)
    if lt > k_m: pop(c, italic('the model every big teacher follows', 44), 960, 980, lt, k_m)

t_uf = T('lekin usi free')
@scene(t_uf, T('bilkul nahi') + 1.0, 'L')
def poor(c, lt, dur, zx, k_w=at('fees ke paise', 'pop') - t_uf, k_ca=at('clear kar leta', 'impact') - t_uf,
         k_q=at('toh kya wo lecture', 'tick') - t_uf, k_no=at('bilkul nahi', 'snap') - t_uf):
    pop(c, o_person(230, WH, 'stud'), zx - 120, 560, lt, 0.2)
    a1 = win(lt, k_w, k_q)
    if a1 > 0:
        pop(c, o_wallet(150), zx + 150, 470, lt, k_w, a1)
        pop(c, label('no money for fees', 36, PL, f=cav), zx + 150, 590, lt, k_w + 0.2, a1)
    if lt > k_ca:
        u = ease((lt - k_ca) / 0.5)
        put(c, o_cap(120), zx - 120, 330 + 120 * u - 120, alpha=u * win(lt, k_ca, k_q + 0.5), anchor='c')
    a2 = win(lt, k_ca, k_q)
    if a2 > 0: pop(c, o_cert(200), zx + 150, 470, lt, k_ca + 0.2, a2); pop(c, chip('CLEARS CA', 34), zx + 150, 640, lt, k_ca + 0.3, a2)
    a3 = win(lt, k_q, dur + 1)
    if a3 > 0:
        pop(c, o_ytcard('LECTURE', 300, 170), zx + 150, 440, lt, k_q, a3)
        pop(c, label('was it wrong?', 40, PL, f=cav), zx + 150, 590, lt, k_q + 0.2, a3)
        if lt > k_no: pop(c, tick(110), zx + 290, 360, lt, k_no, a3); pop(c, chip('NOT AT ALL', 36), zx + 150, 690, lt, k_no, a3)

t_dw = T('bilkul nahi') + 1.0
@scene(t_dw, T('part number 2') - 0.25, 'R')
def dwala(c, lt, dur, zx, k_d=at('dhande wala', 'pop') - t_dw, k_g=at('gali bana', 'impact') - t_dw):
    pop(c, o_angry(200), zx - 170, 560, lt, 0.2, slide=-40)
    pop(c, o_angry(200), zx + 170, 560, lt, 0.3, slide=40)
    pop(c, o_finger(110), zx - 60, 500, lt, 0.4); pop(c, o_finger(110).transpose(Image.FLIP_LEFT_RIGHT), zx + 60, 500, lt, 0.5)
    a1 = win(lt, k_d, dur + 1)
    pop(c, o_bubble('DHANDE WALA!', 32), zx, 300, lt, k_d, a1)
    if lt > k_g:
        put(c, o_bubble('#@%!', 30, fill=P, col=WH, tail='r'), zx + 200, 220, alpha=ramp(lt, k_g, 0.2), anchor='c', rot=-8)
        pop(c, label('a word turned into an insult', 40, PL, f=cav), zx, 800, lt, k_g)

# ================================================================ PART 2
part_card(T('part number 2') - 0.25, T('aap ne ek shabd') - 0.05, 2)

t_as = T('aap ne ek shabd')
@scene(t_as, T('teaching ek noble') - 0.05, 'F')
def bizdhanda(c, lt, dur, zx, k_d=at('dhanda', 'impact') - t_as):
    flip = ease((lt - k_d) / 0.35) if lt > k_d - 0.35 else 0
    sx = abs(math.cos(math.pi * min(1, max(0, (lt - k_d + 0.35) / 0.7))))
    word = 'BUSINESS' if lt < k_d else '“DHANDA”'
    im = title_img(word, 170, ('“DHANDA”',))
    if lt > k_d and lt - k_d < 1.5: im = shimmer(im, (lt - k_d) / 1.2)
    if sx > 0.03:
        im2 = im.resize((max(1, int(im.width * sx)), im.height))
        put(c, im2, 960, 420, alpha=ramp(lt, 0.1), anchor='c')
    pop(c, italic('nowadays, business is called…', 48), 960, 230, lt, 0.2)
    rnd = random.Random(2)
    for i in range(14):
        k = k_d + 0.1 + i * 0.06; x = 600 + rnd.uniform(0, 720)
        if lt < k: continue
        f = ease((lt - k) / 0.7); y = -60 + f * (820 + rnd.uniform(0, 140))
        put(c, o_coin(70), x, y, alpha=min(1, (lt - k) * 5), anchor='c', rot=rnd.uniform(-30, 30) * (1 - f))
        if i == 0: cue(t_as + k + 0.7, 'click')

t_np = T('teaching ek noble')
@scene(t_np, T('student ki tara') - 1.6, 'R')
def noble(c, lt, dur, zx, k_m=at('paise ke liye', 'pop') - t_np):
    pop(c, o_book(260, halo=True), zx, 460, lt, 0.2)
    pop(c, chip('NOBLE PROFESSION', 34), zx, 660, lt, 0.4)
    if lt > k_m: pop(c, o_bubble('Not for money!', 30), zx + 40, 250, lt, k_m)

t_cs = T('student ki tara') - 1.6
@scene(t_cs, T('toh teachers fees') - 0.05, 'L')
def castudent(c, lt, dur, zx, k_a=at('audit', 'pop') - t_cs, k_f=at('client se fees', 'click', k=2) - t_cs,
              k_s=at('kya wo sewa', 'tick', k=3) - t_cs, k_no=at('bilkul nahi', 'swipe', 2) - t_cs, k_p=at('professional services', 'stamp') - t_cs):
    pop(c, italic('think like a CA student', 46), zx, 230, lt, 0.1)
    a1 = win(lt, k_a, k_p)
    if a1 > 0:
        pop(c, o_briefcase(190), zx - 160, 450, lt, k_a, a1)
        pop(c, o_person(170), zx + 150, 440, lt, k_f - 0.2, a1)
        for i in range(3): pop(c, o_coin(56), zx - 20 + i * 34, 560 - i * 10, lt, k_f + 0.1 * i, a1)
        pop(c, label('FEES', 32, WH, f=lambda s: mont(s, 'Black')), zx + 150, 600, lt, k_f, a1)
        if lt > k_s:
            pop(c, chip('SEVA?', 40, active=False), zx, 740, lt, k_s, a1)
            if lt > k_no: pop(c, xmark(90), zx, 740, lt, k_no, a1)
    if lt > k_p:
        pop(c, o_briefcase(220, 'CA'), zx, 480, lt, k_p)
        slam(c, o_stamp('PROFESSIONAL SERVICE', 44), zx, 720, lt, k_p, rot=-6)

t_tf = T('toh teachers fees')
@scene(t_tf, T('toh mai seeda') - 0.05, 'F')
def fees(c, lt, dur, zx, ks=[at('studio current', 'pop') - t_tf, at('editors aur team', 'pop') - t_tf, at('notes ke printing', 'pop') - t_tf,
                             at('teacher ka apna ghar', 'pop') - t_tf], k_f=at('fees se chalta', 'snap') - t_tf, k_fc=at('free content bhi', 'whoosh') - t_tf,
         k_d=at('dhanda kese', 'impact') - t_tf):
    if lt < ks[0] - 0.1:
        ttl(c, 'So how are FEES “DHANDA”?', lt, 0.0, y=420, size=88, kw=('“DHANDA”?',))
        return
    ttl(c, 'What FEES pay for', lt, ks[0], y=130, size=64, kw=('FEES',), sh=False)
    cx, cy = 960, 590
    objs = [(o_camera(150), 'STUDIO', 520, 380), (o_team(160), 'EDITORS & TEAM', 1400, 380), (o_printer(150), 'NOTES PRINTING', 520, 820),
            (o_house(150), 'TEACHER’S HOME', 1400, 820)]
    d = ImageDraw.Draw(c)
    for (im, tx, x, y), k in zip(objs, ks):
        if lt > k_f:
            f = ease((lt - k_f) / 0.5); d.line([(cx, cy), (cx + (x - cx) * f, cy + (y - cy) * f)], fill=P, width=4)
        pop(c, glass(240, 230), x, y, lt, k, fl=False)
        pop(c, im, x, y - 20, lt, k)
        pop(c, label(tx, 24, WH, f=lambda s: mont(s, 'ExtraBold')), x, y + 80, lt, k + 0.1)
    pop(c, o_jar(240), cx, cy, lt, ks[0] + 0.2)
    if lt > k_fc:
        u = ease((lt - k_fc) / 0.6)
        put(c, o_ytcard('FREE', 220, 125), cx, cy - 40 - 230 * u, alpha=u, anchor='c')
        pop(c, chip('FREE CONTENT', 26), cx, cy - 170 - 230 * u + 120, lt, k_fc + 0.4)

t_ms = T('toh mai seeda')
@scene(t_ms, T('jab koi khudgo') - 0.05, 'C2')
def coaching(c, lt, dur, zx, k_b=at('coaching ek business', 'impact', k=2) - t_ms, k_m=at('bhi marketing', 'impact', k=1) - t_ms):
    pop(c, o_store(250, 'CA COACHING'), LZ, 470, lt, k_b - 0.6)
    pop(c, label('= BUSINESS', 44, P, f=lambda s: mont(s, 'Black')), LZ, 650, lt, k_b)
    pop(c, o_ytcard('THIS VIDEO', 300, 170), RZ, 440, lt, k_m - 1.4)
    pop(c, o_mega(150), RZ + 120, 560, lt, k_m)
    pop(c, label('= MARKETING', 44, P, f=lambda s: mont(s, 'Black')), RZ, 680, lt, k_m)

t_kk = T('jab koi khudgo')
@scene(t_kk, T('business hoonne') - 0.7, 'F')
def seva(c, lt, dur, zx, k_d=at('dhanda bolta', 'impact') - t_kk, k_p=at('galat picture', 'tick') - t_kk,
         k_q=at('sawaal nahi karta', 'click') - t_kk, k_g=at('galti', 'click') - t_kk):
    pop(c, glass(460, 170, active=False), 600, 250, lt, 0.1, fl=False)
    pop(c, label('SEVA', 64, WH, f=lambda s: mont(s, 'Black')), 600, 250, lt, 0.2)
    pop(c, label('vs', 54, SW, f=play), 960, 250, lt, 0.3)
    pop(c, glass(460, 170, active=True), 1320, 250, lt, k_d, fl=False)
    pop(c, label('“DHANDA”', 64, P, f=lambda s: mont(s, 'Black')), 1320, 250, lt, k_d)
    if lt > k_p:
        pop(c, o_person(170), 960, 520, lt, k_p)
        pop(c, label('the wrong picture', 40, PL, f=cav), 960, 660, lt, k_p + 0.2)
    if lt > k_q:
        pop(c, o_bubble('  ?  ', 40), 520, 620, lt, k_q)
        pop(c, o_lock(130), 560, 650, lt, k_q + 0.3)
        pop(c, label('NO QUESTIONS', 30, WH, f=lambda s: mont(s, 'Black')), 540, 800, lt, k_q + 0.3)
    if lt > k_g:
        pop(c, o_box(190), 1400, 640, lt, k_g)
        pop(c, label('MISTAKES HIDDEN', 30, WH, f=lambda s: mont(s, 'Black')), 1400, 800, lt, k_g + 0.2)

t_bh = T('business hoonne') - 0.7
@scene(t_bh, T('ab aate hain part') - 0.05, 'R')
def contrib(c, lt, dur, zx, k_c=at('contribution', 'snap') - t_bh):
    ang = 18 * (1 - ease((lt - k_c) / 0.8)) if lt > 0.3 else 18
    if lt > 0.2:
        draw_balance(c, zx, 560, 420, ang, 'BUSINESS', 'CONTRIBUTION' if lt > k_c else '', P, PL if lt > k_c else (60, 40, 90),
                     img_l=o_coin(60), img_r=o_book(80) if lt > k_c else None)
    if lt > k_c + 0.5: pop(c, chip('BOTH COUNT', 34), zx, 870, lt, k_c + 0.5)

# ================================================================ PART 3
part_card(T('ab aate hain part'), T('aaj jitni accessible') - 0.05, 3)

t_ac = T('aaj jitni accessible')
@scene(t_ac, T('koi concept') - 0.05, 'L')
def accessible(c, lt, dur, zx, k_a=at('accessible', 'rise') - t_ac, k_cr=at('credit', 'tick') - t_ac):
    op = ease((lt - k_a + 0.2) / 1.2)
    pop(c, o_door(300, round(op * 10) / 10), zx, 470, lt, 0.2)
    if lt > k_a: pop(c, chip('ACCESSIBLE', 38), zx, 700, lt, k_a)
    if lt > k_cr: pop(c, label('credit: the teachers', 42, PL, f=cav), zx, 800, lt, k_cr)

t_kc = T('koi concept')
@scene(t_kc, T('anuj jalota') - 0.05, 'F')
def specials(c, lt, dur, zx, ks=[0.0, at('exam ke steps', 'pop') - t_kc, at('free notes deka', 'pop') - t_kc, at('koi motivation', 'pop', k=1) - t_kc],
             k_c=cue(t_kc, 'pop') - t_kc, k_teams=at('do teams', 'swipe') - t_kc, k_ans=at('ekhi answer', 'snap') - t_kc):
    up = ease((lt - k_teams) / 0.5) if lt > k_teams else 0
    ttl(c, 'Every teacher has a SPECIALITY', lt, 0.0, y=130, size=64, kw=('SPECIALITY',), sh=False)
    tiles = [(o_bulb(150), 'CONCEPTS', 'made simple'), (o_steps(150), 'EXAM STEPS', 'presentation'),
             (o_notes(150), 'FREE NOTES', 'for lakhs'), (o_hand(150), 'MOTIVATION', 'stops dropouts')]
    for i, ((im, tx, sub), k) in enumerate(zip(tiles, ks)):
        x = 330 + i * 420; y = 500 - 160 * up
        o = 1.0 if (i + 1 == len(ks) or lt < ks[i + 1]) else 0.75
        sc = 1 - 0.3 * up
        pop(c, glass(330, 380, active=o > 0.9 and up == 0), x, y, lt, k + 0.05, sc=sc, fl=False)
        pop(c, im, x, y - 60 * sc, lt, k + 0.1, o, sc=sc)
        pop(c, label(tx, 32, WH, f=lambda s: mont(s, 'Black')), x, y + 80 * sc, lt, k + 0.15, o, sc=sc)
        pop(c, label(sub, 34, PL, f=cav), x, y + 130 * sc, lt, k + 0.2, o, sc=sc)
    if lt > k_teams:
        f = ease((lt - k_ans) / 0.5) if lt > k_ans else 0
        pop(c, o_piece(220, 'L', 'CONCEPT'), 960 - 105 - 120 * (1 - f), 700, lt, k_teams, rot=-10 * (1 - f))
        pop(c, o_piece(220, 'R', 'STEPS'), 960 + 105 + 120 * (1 - f), 700, lt, k_teams + 0.1, rot=10 * (1 - f))
        if lt > k_ans: pop(c, label('one answer, two parts', 46, PL, f=cav), 960, 900, lt, k_ans + 0.3)

t_aj = T('anuj jalota')
@scene(t_aj, T('lekin iska matlab') - 0.05, 'R')
def anuj(c, lt, dur, zx, k_s=at('itna simple', 'tick', n=2) - t_aj, k_l=at('lakhon students', 'rise') - t_aj):
    def np_(d, w, h):
        d.rect([0, 0, w, h], fill=(30, 15, 56, 230), outline=P, w=3, r=18)
        d.text((w / 2, h * .38), 'ANUJ JALOTA SIR', 44, WH); d.text((w / 2, h * .72), 'made CA study simple', 30, PL, f=play)
    pop(c, art(('nameplate',), 560, 170, np_, glow=10), zx, 300, lt, 0.2)
    if lt > k_s: pop(c, o_book(170), zx, 520, lt, k_s)
    if lt > k_l:
        n = int(6 + 20 * ease((lt - k_l) / 1.6))
        pop(c, o_crowd(560, 190, 22, seed=7), zx, 700, lt, k_l)
        pop(c, chip('LAKHS OF STUDENTS HELPED', 30), zx, 860, lt, k_l + 0.3)

t_im = T('lekin iska matlab')
@scene(t_im, T('blame mat karo') - 1.5, 'C2')
def both(c, lt, dur, zx, k_b=at('business nahi kare', 'tick') - t_im, k_s=at('ek sath sach', 'snap') - t_im):
    pop(c, o_book(200, halo=True), LZ, 450, lt, 0.2)
    pop(c, label('SERVICE', 40, WH, f=lambda s: mont(s, 'Black')), LZ, 620, lt, 0.3)
    pop(c, o_store(220, ''), RZ, 450, lt, k_b - 0.2)
    pop(c, label('BUSINESS', 40, WH, f=lambda s: mont(s, 'Black')), RZ, 620, lt, k_b)
    if lt > k_s:
        pop(c, tick(80), LZ, 720, lt, k_s); pop(c, tick(80), RZ, 720, lt, k_s + 0.1)
        pop(c, label('both true, together', 44, PL, f=cav), LZ, 820, lt, k_s + 0.2)

t_bl = T('blame mat karo') - 1.5
@scene(t_bl, T('toh agar business') - 0.05, 'L')
def blame(c, lt, dur, zx, k_b=at('blame mat karo', 'swipe') - t_bl, k_n=at('free notes dene', 'tick') - t_bl,
          k_soc=at('society', 'pop') - t_bl, k_biz=at('apna business bhi', 'tick') - t_bl):
    a1 = win(lt, 0, k_soc)
    if a1 > 0:
        pop(c, o_finger(220), zx, 380, lt, k_b - 0.4, a1)
        pop(c, xmark(150), zx, 380, lt, k_b, a1)
        pop(c, chip('DON’T BLAME', 34), zx, 540, lt, k_b + 0.1, a1)
        keyrow(c, zx - 230, 680, o_ytcard('FREE', 90, 52), 'FREE LECTURES', lt, 0.2, a1 * dimmed(lt, k_n), size=34, icon_sz=80)
        keyrow(c, zx - 230, 800, o_notes(70), 'FREE NOTES', lt, k_n, a1, size=34, icon_sz=80)
    a2 = win(lt, k_soc, dur + 1)
    if a2 > 0:
        pop(c, o_gift(170), zx - 130, 460, lt, k_soc, a2)
        pop(c, label('GIVES TO SOCIETY', 28, WH, f=lambda s: mont(s, 'Black')), zx - 130, 600, lt, k_soc + 0.1, a2)
        pop(c, o_store(170, ''), zx + 160, 460, lt, k_biz, a2)
        pop(c, label('RUNS A BUSINESS', 28, WH, f=lambda s: mont(s, 'Black')), zx + 160, 600, lt, k_biz + 0.1, a2)
        if lt > k_biz: pop(c, label('both at once', 44, PL, f=cav), zx, 720, lt, k_biz + 0.3, a2)

t_ab = T('toh agar business')
@scene(t_ab, T('paheli cheez') - 0.5, 'F')
def whatwrong(c, lt, dur, zx, k_w=at('galat kya hai', 'impact') - t_ab, k_2=at('doh cheez', 'tick') - t_ab):
    ttl(c, 'Then what IS wrong?', lt, k_w - 0.5, y=170, size=96, kw=('wrong?',))
    pop(c, qmark(380, (255, 255, 255)), 960, 600, lt, 0.2)
    a = lt * 2.2; pop(c, o_magnifier(220), 960 + 200 * math.cos(a), 600 + 120 * math.sin(a), lt, 0.4, fl=False)
    if lt > k_2: pop(c, chip('2 THINGS', 40), 960, 950, lt, k_2)

# ================================================================ PART 4
part_card(T('paheli cheez') - 0.5, T('as teachers camera') - 0.05, 4)

t_tc = T('as teachers camera')
@scene(t_tc, T('business karna galat') - 0.05, 'R')
def language(c, lt, dur, zx, k_k=at('klas mein', 'tick') - t_tc, ks=[at('taane', 'pop', 2) - t_tc, at('personal comments', 'pop') - t_tc,
                                                                   at('thumbnails', 'pop') - t_tc]):
    a1 = win(lt, 0, ks[0])
    if a1 > 0:
        pop(c, o_camera(220), zx, 440, lt, 0.2, a1)
        if int(lt * 2) % 2 == 0: ImageDraw.Draw(c).ellipse([zx + 70, 330, zx + 100, 360], fill=P)
        pop(c, label('ON CAMERA', 30, WH, f=lambda s: mont(s, 'Black'), track=4), zx, 600, lt, 0.3, a1)
        if lt > k_k: pop(c, label('…words never said in class', 42, PL, f=cav), zx, 700, lt, k_k, a1)
    a2 = win(lt, ks[0], dur + 1)
    if a2 > 0:
        pop(c, o_bubble('#@%!', 34, fill=P, col=WH), zx - 150, 300, lt, ks[0], a2 * dimmed(lt, ks[1]))
        pop(c, label('TAUNTS', 30, WH, f=lambda s: mont(s, 'Black')), zx - 150, 400, lt, ks[0], a2 * dimmed(lt, ks[1]))
        pop(c, o_bubble('He is…', 30, tail='r'), zx + 160, 330, lt, ks[1], a2 * dimmed(lt, ks[2]))
        pop(c, label('PERSONAL COMMENTS', 30, WH, f=lambda s: mont(s, 'Black')), zx + 140, 430, lt, ks[1], a2 * dimmed(lt, ks[2]))
        pop(c, o_thumb(400, 225), zx, 640, lt, ks[2], a2)
        pop(c, label('ABUSIVE THUMBNAILS', 30, WH, f=lambda s: mont(s, 'Black')), zx, 800, lt, ks[2] + 0.1, a2)

t_bk = T('business karna galat')
@scene(t_bk, T('kyunki aapko') - 0.05, 'L')
def views(c, lt, dur, zx, k_v=at('views ke liye', 'rise') - t_bk, k_p=at('personality balde', 'swipe') - t_bk):
    pop(c, o_store(150, ''), zx - 200, 280, lt, 0.2); pop(c, tick(60), zx - 120, 220, lt, 0.4)
    pop(c, label('BUSINESS: OK', 30, WH, f=lambda s: mont(s, 'Black')), zx + 30, 280, lt, 0.3, anchor='lc') if False else None
    if lt > k_v:
        pop(c, o_eye(160), zx + 120, 280, lt, k_v)
        v = int(1200 + 980000 * ease((lt - k_v) / 2.5) ** 2)
        pop(c, counter_img(inr(v), 70), zx + 120, 380, lt, k_v)
    if lt > k_p:
        sw = ease((lt - k_p) / 0.6)
        put(c, o_person(220), zx, 650, alpha=1 - sw, anchor='c')
        put(c, o_mask(200), zx, 630, alpha=sw, anchor='c', rot=8 * (1 - sw))
        pop(c, label('changing who you are', 44, PL, f=cav), zx, 830, lt, k_p + 0.2)

t_ka = T('kyunki aapko')
@scene(t_ka, T('lekin language toh') - 0.05, 'F')
def generation(c, lt, dur, zx, k_g=at('puri generation', 'rise') - t_ka, k_p=at('professional kaisi', 'tick') - t_ka):
    ttl(c, 'A whole GENERATION is watching', lt, k_g - 0.4, y=150, size=72, kw=('GENERATION',))
    d = ImageDraw.Draw(c)
    gl = ramp(lt, 0.2, 0.6)
    d.rounded_rectangle([660, 300, 1260, 600], 18, fill=(255, 255, 255, int(40 * gl)), outline=P + (int(255 * gl),), width=4)
    pop(c, o_person(150, PL), 960, 450, lt, 0.3)
    for row in range(3):
        n = 10 + row * 2
        for i in range(n):
            k = k_g + 0.03 * (i + row * n)
            x = 960 + (i - (n - 1) / 2) * (120 - row * 4); y = 700 + row * 110
            pop(c, o_person(80 + row * 10, PL if (i + row) % 3 else WH), x, y, lt, k, fl=False)
    if lt > k_p: pop(c, chip('HOW A PROFESSIONAL TALKS', 34), 960, 640, lt, k_p)

t_lt = T('lekin language toh')
@scene(t_lt, T('dosre cheez hai pr') - 0.3, 'F')
def iceberg(c, lt, dur, zx, k_n=at('dikhti nahi', 'whoosh') - t_lt, k_k=at('khatanna', 'impact') - t_lt):
    d = ImageDraw.Draw(c)
    wl = 430
    d.rectangle([0, wl, W, H], fill=(60, 30, 120, 90))
    for i in range(6):
        y = wl + 2 * math.sin(lt * 2 + i); d.line([(i * 340, y), (i * 340 + 260, y)], fill=WH + (160,), width=3)
    tip = [(960, 250), (880, wl), (1050, wl)]
    pop(c, art(('tip',), 260, 200, lambda dd, w, h: dd.poly([(w * .5, 0), (0, h), (w, h), (w * .62, h * .3)], fill=WH), glow=10), 960, wl - 95, lt, 0.2)
    pop(c, label('LANGUAGE', 40, WH, f=lambda s: mont(s, 'Black')), 1220, 330, lt, 0.4)
    pop(c, label('what you see', 40, PL, f=cav), 1220, 390, lt, 0.5)
    if lt > k_n:
        u = ease((lt - k_n) / 0.8)
        body = art(('ice',), 900, 520, lambda dd, w, h: dd.poly([(w * .38, 0), (w * .62, 0), (w * .95, h * .35), (w * .78, h * .8), (w * .5, h),
                                                                  (w * .18, h * .78), (w * .04, h * .3)], fill=(176, 102, 255, 150)), glow=14)
        put(c, body, 960, wl + 40 + 260 * u, alpha=u, anchor='c', scale=0.6 + 0.4 * u)
        pop(c, label('THE PART YOU DON’T SEE', 44, WH, f=lambda s: mont(s, 'Black')), 960, 760, lt, k_n + 0.5)
    if lt > k_k: pop(c, chip('MOST DANGEROUS', 36), 960, 900, lt, k_k)

# ================================================================ PART 5
part_card(T('dosre cheez hai pr') - 0.3, T('free lecture problem') - 0.05, 5)

t_fp = T('free lecture problem')
@scene(t_fp, T('aur ye 3') - 0.05, 'R')
def paidrev(c, lt, dur, zx, k_r=at('paid reviews problem', 'impact') - t_fp, k_i=at('paise se image', 'rise') - t_fp):
    a1 = win(lt, 0, k_i)
    if a1 > 0:
        keyrow(c, zx - 260, 330, o_ytcard('FREE', 90, 52), 'FREE LECTURES', lt, 0.2, a1, size=34, icon_sz=80)
        if lt > 0.6: pop(c, tick(60), zx + 260, 330, lt, 0.6, a1)
        keyrow(c, zx - 260, 480, o_stars(14), 'PAID REVIEWS', lt, k_r, a1, size=34, icon_sz=80)
        if lt > k_r: pop(c, xmark(60), zx + 260, 480, lt, k_r + 0.2, a1); pop(c, label('the real problem', 40, PL, f=cav), zx, 590, lt, k_r + 0.3, a1)
    a2 = win(lt, k_i, dur + 1)
    if a2 > 0:
        pop(c, o_moneybag(170), zx - 160, 480, lt, k_i, a2)
        pop(c, o_frame(220), zx + 140, 470, lt, k_i + 0.3, a2)
        d = ImageDraw.Draw(c); f = ease((lt - k_i - 0.2) / 0.6)
        if f > 0: d.line([(zx - 80, 470), (zx - 80 + 100 * f, 470)], fill=P, width=6)
        pop(c, chip('AN IMAGE BUILT WITH MONEY', 30), zx, 700, lt, k_i + 0.5, a2)

t_3 = T('aur ye 3')
@scene(t_3, T('youtube ke apne rule') - 0.05, 'F')
def reviews(c, lt, dur, zx, k_1=at('pahela reviews', 'tick', k=1) - t_3, k_rl=at('reel mein', 'pop') - t_3, k_b=at('budget', 'stamp') - t_3,
            k_tf=at('tarif', 'pop') - t_3, k_bu=at('burai', 'pop') - t_3, k_o=at('student ko offers', 'pop') - t_3, k_fn=at('free notes milenge', 'snap') - t_3):
    ttl(c, '3 ways to buy an IMAGE', lt, 0.0, y=110, size=58, kw=('IMAGE',), sh=False)
    for i, tx in enumerate(('REVIEWS', 'VIEWS', 'TOPPERS')):
        x = 560 + i * 400
        pop(c, chip(tx, 30, active=(i == 0 and lt > k_1)), x, 230, lt, 0.3 + 0.15 * i, 1.0 if i == 0 or lt < k_1 else 0.45, fl=False)
    a1 = win(lt, k_rl, k_o)
    if a1 > 0:
        def reel(d, w, h):
            person(d, w / 2, h * .2, w * .55, fill=PL)
            d.ell([w * .58, h * .34, w * .66, h * .44], fill=WH)
            d.rect([w * .12, h * .78, w * .88, h * .84], fill=(255, 255, 255, 120), r=3)
        pop(c, o_phone(230, 420, reel), 450, 600, lt, k_rl, a1)
        pop(c, label('teary testimonial', 40, PL, f=cav), 450, 850, lt, k_rl + 0.2, a1)
        pop(c, o_doc(280, 340, 5, 'HONEST REVIEW?'), 960, 580, lt, k_rl + 0.6, a1)
        if lt > k_b: pop(c, o_envelope(160), 1060, 700, lt, k_b - 0.4, a1); pop(c, label('brief + budget', 40, PL, f=cav), 960, 850, lt, k_b, a1)
        if lt > k_tf: pop(c, o_thumbs(140, True), 1440, 520, lt, k_tf, a1); pop(c, label('to praise', 36, PL, f=cav), 1440, 620, lt, k_tf, a1)
        if lt > k_bu: pop(c, o_thumbs(140, False), 1440, 760, lt, k_bu, a1); pop(c, label('to defame', 36, PL, f=cav), 1440, 860, lt, k_bu, a1)
    a2 = win(lt, k_o, dur + 1)
    if a2 > 0:
        pop(c, glass(460, 200, True), 640, 600, lt, k_o, a2, fl=False)
        pop(c, o_stars(40), 640, 570, lt, k_o + 0.1, a2); pop(c, label('5-STAR REVIEW', 34, WH, f=lambda s: mont(s, 'Black')), 640, 650, lt, k_o + 0.1, a2)
        pop(c, label('=', 90, P, f=lambda s: mont(s, 'Black')), 960, 600, lt, k_o + 0.5, a2)
        pop(c, o_gift(190), 1280, 560, lt, k_fn, a2); pop(c, label('FREE NOTES', 34, WH, f=lambda s: mont(s, 'Black')), 1280, 700, lt, k_fn + 0.1, a2)

t_yt = T('youtube ke apne rule')
@scene(t_yt, T('toppers') - 1.35, 'L')
def adviews(c, lt, dur, zx, k_ad=at('ad wale', 'click') - t_yt, k_pv=at('public view', 'rise') - t_yt, k_f=at('aur fake engagement', 'pop', k=1) - t_yt,
            k_po=at('alag policy', 'stamp') - t_yt):
    a1 = win(lt, 0, k_f)
    if a1 > 0:
        pop(c, o_ytcard('VIEWS', 420, 230), zx, 400, lt, 0.2, a1)
        if lt > k_ad: pop(c, chip('AD', 30), zx + 170, 300, lt, k_ad, a1)
        base = 254447; v = base + (1840000 - base) * ease((lt - k_pv) / 2.0) if lt > k_pv else base
        pop(c, counter_img(inr(v), 84), zx, 620, lt, 0.4, a1)
        if lt > k_pv: pop(c, label('ad views counted as public views', 40, PL, f=cav), zx, 720, lt, k_pv, a1)
    a2 = win(lt, k_f, dur + 1)
    if a2 > 0:
        pop(c, o_doc(320, 400, 6, 'YOUTUBE POLICY'), zx, 470, lt, k_f, a2)
        slam(c, o_stamp('FAKE ENGAGEMENT', 38), zx, 560, lt, k_po, a2, rot=-8)
        pop(c, label('so common it needed its own policy', 38, PL, f=cav), zx, 760, lt, k_po + 0.3, a2)

t_tp = T('toppers') - 1.35
@scene(t_tp, T('kyunki marketing') - 0.05, 'F')
def toppers(c, lt, dur, zx, ks=[at('poora course', 'pop') - t_tp, at('kisi ne ek test', 'pop') - t_tp, at('free session', 'pop') - t_tp],
            k_s=at('humara student', 'stamp') - t_tp, k_q=at('galat kyon', 'tick') - t_tp):
    pop(c, chip('03 · TOPPERS', 30), 960, 100, lt, 0.1, fl=False)
    def poster(d, w, h):
        d.rect([0, 0, w, h], fill=PAPER, r=10); d.rect([0, 0, w, h * .16], fill=P, r=10)
        d.text((w / 2, h * .08), 'TOPPER', 40, WH); person(d, w / 2, h * .24, h * .5, fill=INKP)
        d.text((w / 2, h * .86), 'AIR 1', 56, INKP)
    pop(c, art(('poster',), 380, 520, poster, glow=10), 960, 520, lt, 0.3)
    for i, (k, tx) in enumerate(zip(ks, ('FULL COURSE', '1 TEST', '1 FREE SESSION'))):
        x = [380, 1540, 1540][i]; y = [520, 380, 680][i]
        if i == 0: x, y = 380, 520
        pop(c, o_building(150, 'ABC'[i]), x, y - 40, lt, k)
        pop(c, label(tx, 30, WH, f=lambda s: mont(s, 'Black')), x, y + 70, lt, k + 0.1)
    for i in range(3):
        slam(c, o_stamp('OUR STUDENT', 40), 960 + [-60, 70, -20][i], 380 + i * 120, lt, k_s + 0.3 * i, rot=[-14, 9, -5][i])
        if i: cue(t_tp + k_s + 0.3 * i, 'stamp')
    if lt > k_q: pop(c, label('why is this wrong?', 48, PL, f=cav), 960, 920, lt, k_q)

t_km = T('kyunki marketing')
@scene(t_km, T('business such') - 0.05, 'C2')
def mktpr(c, lt, dur, zx, k_m=at('marketing kahi', 'pop') - t_km, k_p=at('pr kahi', 'pop') - t_km, k_n=at('asli nahi', 'swipe') - t_km):
    pop(c, label('MARKETING', 44, WH, f=lambda s: mont(s, 'Black')), LZ, 260, lt, 0.2)
    pop(c, o_mega(200), LZ, 460, lt, k_m)
    pop(c, o_bubble('Come, see for yourself', 24), LZ, 640, lt, k_m + 0.3)
    pop(c, label('PAID PR', 44, P, f=lambda s: mont(s, 'Black')), RZ, 260, lt, 0.3)
    if lt > k_p:
        d = ImageDraw.Draw(c); pop(c, art(('bar',), 300, 20, lambda dd, w, h: dd.rect([0, 0, w, h], fill=WH, r=8)), RZ, 340, lt, k_p, fl=False)
        for i in range(3):
            x = RZ - 110 + i * 110; sw = 10 * math.sin(lt * 3 + i)
            d.line([(x, 350), (x + sw, 470)], fill=(255, 255, 255, 160), width=2)
            pop(c, o_person(120, PL), x + sw, 530, lt, k_p + 0.1 * i, fl=False)
        pop(c, o_bubble('He’s the best!', 24, tail='r'), RZ, 680, lt, k_p + 0.4)
    if lt > k_n: pop(c, o_mask(110), RZ + 190, 450, lt, k_n); pop(c, label('not real', 40, PL, f=cav), RZ, 800, lt, k_n)

t_bs = T('business such')
@scene(t_bs, T('pahela imanda') - 0.05, 'F')
def truthlie(c, lt, dur, zx, k_l=at('pr jhoot', 'impact') - t_bs, k_n=at('nuksan', 'whoosh') - t_bs, k_3=at('teen tari', 'tick') - t_bs):
    ttl(c, 'Business is TRUTH.', lt, 0.0, y=330, size=104, kw=('TRUTH.',))
    if lt > k_l: ttl(c, 'PR is a LIE.', lt, k_l, y=500, size=104, kw=('LIE.',))
    if lt > k_n:
        pop(c, italic('and it hurts students… and teachers', 50), 960, 700, lt, k_n)
    if lt > k_3:
        for i in range(3): pop(c, chip('0%d' % (i + 1), 34), 820 + i * 140, 840, lt, k_3 + 0.12 * i)

t_hi = T('pahela imanda')
@scene(t_hi, T('dosre rahe') - 0.05, 'R')
def race(c, lt, dur, zx, k_n=at('naya teacher', 'pop') - t_hi, k_al=at('algorithm', 'tick') - t_hi, k_b=at('numbers khareede', 'rise') - t_hi,
         k_s=at('chhotai rahe', 'swipe') - t_hi):
    pop(c, chip('01 · THE HONEST TEACHER FALLS BEHIND', 24), zx, 200, lt, 0.1, fl=False)
    d = ImageDraw.Draw(c); base = 840
    h1 = 160 * ease((lt - k_n) / 0.8); h2 = 120 * ease((lt - 0.5) / 0.8) + 360 * ease((lt - k_b) / 0.8)
    for x, hh, col, tx, im in ((zx - 140, h1, PL, 'REAL', o_person(110, WH)), (zx + 140, h2, P, 'BOUGHT', o_person(110, PL))):
        if hh > 2: d.rounded_rectangle([x - 70, base - hh, x + 70, base], 10, fill=col)
        put(c, im, x, base - hh - 60, alpha=ramp(lt, 0.3), anchor='c')
        pop(c, label(tx, 28, WH, f=lambda s: mont(s, 'Black'), track=4), x, base + 34, lt, 0.4)
    if lt > k_al:
        pop(c, o_eye(130), zx, 300, lt, k_al)
        ea = ImageDraw.Draw(c)
        pop(c, label('the algorithm favours “popular”', 38, PL, f=cav), zx, 380, lt, k_al + 0.2)

t_dr = T('dosre rahe')
@scene(t_dr, T('tisra') - 0.05, 'F')
def pressure(c, lt, dur, zx, k_p=at('pressure aata', 'rise') - t_dr, k_b=at('reviews khareetne', 'pop') - t_dr, k_q=at('teachingi chhot', 'impact') - t_dr,
             k_i=at('puri industry', 'swipe') - t_dr):
    pop(c, chip('02 · PRESSURE ON EVERY TEACHER', 30), 960, 110, lt, 0.1, fl=False)
    a1 = win(lt, 0, k_i)
    if a1 > 0:
        cx, cy, R = 600, 560, 230
        pop(c, o_gauge(500), cx, cy - 75, lt, 0.2, a1, fl=False)
        v = ease((lt - k_p) / 1.8) * 0.95 if lt > k_p else 0.1
        d = ImageDraw.Draw(c)
        if a1 > 0.5:
            d.arc([cx - R, cy - R, cx + R, cy + R], 180, 180 + 180 * v, fill=P, width=24)
            ang = math.pi * (1 - v); d.line([(cx, cy), (cx + (R - 50) * math.cos(ang), cy - (R - 50) * math.sin(ang))], fill=WH, width=8)
        pop(c, label('PRESSURE', 36, WH, f=lambda s: mont(s, 'Black'), track=6), cx, cy + 60, lt, 0.3, a1)
        pop(c, o_person(200), 1300, 600, lt, 0.4, a1 * (1 - ramp(lt, k_q + 0.4, 0.6)))
        if lt > k_b: pop(c, o_bubble('Buy reviews too?', 28, tail='l'), 1360, 360, lt, k_b, a1)
        if lt > k_q:
            pop(c, o_door(260, 1.0), 1560, 600, lt, k_q - 0.2, a1)
            pop(c, chip('…OR QUIT TEACHING', 34), 1300, 860, lt, k_q, a1)
    a2 = win(lt, k_i, dur + 1)
    if a2 > 0:
        for i in range(5): pop(c, o_building(170, 'ABCDE'[i]), 560 + i * 200, 560, lt, k_i + 0.05 * i, a2)
        if lt > k_i + 0.5:
            d = ImageDraw.Draw(c); f = ease((lt - k_i - 0.5) / 0.6)
            pts = [(500, 420), (700, 560), (860, 470), (1060, 640), (1240, 500), (1420, 620)]
            n = max(2, int(2 + 4 * f)); d.line(pts[:n], fill=WH, width=6)
        pop(c, chip('THE WHOLE INDUSTRY SUFFERS', 34), 960, 820, lt, k_i + 0.6, a2)

t_ti = T('tisra')
@scene(t_ti, T('isli mai aan') - 0.05, 'F')
def trust(c, lt, dur, zx, k_y=at('saalon ki mehnat', 'tick') - t_ti, k_g=at('gara daata', 'impact') - t_ti, k_b=at('barusa sabka', 'impact') - t_ti):
    pop(c, chip('03 · ONE PAID NEGATIVE REVIEW', 30), 960, 110, lt, 0.1, fl=False)
    br = ease((lt - k_b) / 0.6) if lt > k_b else 0
    blk_ = art(('trustblk',), 620, 300, lambda d, w, h: (d.rect([0, 0, w, h], fill=(255, 255, 255, 40), outline=P, w=6, r=20),
                                                          d.text((w / 2, h / 2), 'TRUST', 120, WH)), glow=14)
    if br == 0:
        put(c, blk_, 960, 500, alpha=ramp(lt, 0.2), anchor='c')
    else:
        rnd = random.Random(7)
        for i in range(10):
            bx0 = (i % 5) * blk_.width // 5; by0 = (i // 5) * blk_.height // 2
            piece = blk_.crop((bx0, by0, bx0 + blk_.width // 5, by0 + blk_.height // 2))
            dx = rnd.uniform(-1, 1) * 260 * br; dy = rnd.uniform(0.3, 1) * 380 * br ** 1.5
            put(c, piece, 960 - blk_.width / 2 + bx0 + dx, 500 - blk_.height / 2 + by0 + dy, alpha=1 - 0.6 * br, rot=rnd.uniform(-40, 40) * br)
    if lt > 0.5 and lt < k_g + 0.3:
        u = ease((lt - 0.5) / max(0.3, k_g - 0.5))
        pop(c, o_stars(28, 1, WH), 300 + 500 * u, 300 + 120 * u, lt, 0.5, 1 - ramp(lt, k_g, 0.2))
        pop(c, label('1★ review', 36, PL, f=cav), 300 + 500 * u, 360 + 120 * u, lt, 0.5, 1 - ramp(lt, k_g, 0.2))
    if lt > k_g and br == 0:
        d = ImageDraw.Draw(c); pts = [(930, 360), (980, 440), (940, 520), (1000, 640)]
        d.line(pts[:2 + int(2 * ease((lt - k_g) / 0.4))], fill=WH, width=6)
    if lt > k_y and lt < k_b:
        pop(c, label('years of work, gone in one video', 44, PL, f=cav), 960, 760, lt, k_y)
    if lt > k_b: ttl(c, 'Everyone’s TRUST breaks.', lt, k_b, y=860, size=70, kw=('TRUST',))

t_sa = T('isli mai aan')
@scene(t_sa, T('toh is sab') - 0.05, 'L')
def stand(c, lt, dur, zx, k_t=at('kisi teacher ke khilaf', 'tick') - t_sa, k_p=at('paid pr ke khilaf', 'impact') - t_sa, k_s=at('paid reviews bando', 'stamp') - t_sa):
    a1 = win(lt, 0, k_p)
    if a1 > 0:
        pop(c, o_crowd(460, 180, 8, seed=2), zx, 420, lt, 0.2, a1)
        pop(c, label('not against any teacher', 44, PL, f=cav), zx, 580, lt, k_t, a1)
    a2 = win(lt, k_p, dur + 1)
    if a2 > 0:
        pop(c, chip('PAID PR', 50), zx, 420, lt, k_p, a2)
        pop(c, o_ban(260), zx, 420, lt, k_p + 0.15, a2)
        if lt > k_s: slam(c, o_stamp('STOP PAID REVIEWS', 40), zx, 660, lt, k_s, a2, rot=-6); pop(c, label('for anyone, against anyone', 40, PL, f=cav), zx, 790, lt, k_s + 0.4, a2)

t_is = T('toh is sab')
@scene(t_is, T('part number 6') - 0.25, 'R')
def solution(c, lt, dur, zx, k_s=at('solution', 'pop') - t_is, k_r=at('roll', 'pop') - t_is):
    pop(c, o_key(220), zx, 420, lt, k_s - 0.4)
    pop(c, chip('THE SOLUTION?', 38), zx, 590, lt, k_s)
    if lt > k_r: pop(c, chip('YOUR ROLE?', 38), zx, 700, lt, k_r)

# ================================================================ PART 6
part_card(T('part number 6') - 0.25, T('mai bahar') - 0.05, 6)

t_mb = T('mai bahar')
@scene(t_mb, T('toh ek minute') - 0.05, 'F')
def community(c, lt, dur, zx, k_e=at('ecosystem', 'tick') - t_mb, k_si=at('jo teacher is side', 'pop') - t_mb, k_c=at('center ko hi', 'whoosh') - t_mb,
              k_st=at('nahi hai student', 'impact', k=2) - t_mb, k_ch=at('hamara channel', 'tick') - t_mb):
    a0 = win(lt, 0, k_si)
    if a0 > 0:
        pop(c, o_finger(220), 960, 480, lt, 0.1, a0); pop(c, xmark(160), 960, 480, lt, 0.5, a0)
        pop(c, label('no finger-pointing', 48, PL, f=cav), 960, 650, lt, 0.6, a0)
        if lt > k_e: pop(c, chip('I’M PART OF THIS ECOSYSTEM', 34), 960, 780, lt, k_e, a0)
    if lt > k_si:
        cx, cy = 960, 560
        ring_people(c, cx, cy, 330, 10, lt - k_si, 100, PL)
        for tx, x, y, k in (('THIS SIDE', 470, 260, 0), ('THAT SIDE', 1450, 260, 0.4), ('SILENT', 960, 990, 0.9)):
            pop(c, label(tx, 28, SW, f=lambda s: mont(s, 'ExtraBold'), track=4), x, y, lt, k_si + k)
        if lt > k_c:
            g = 1 + 0.06 * math.sin(lt * 4)
            pop(c, o_person(200, WH, 'center'), cx, cy, lt, k_st, sc=g)
            if lt > k_st: pop(c, chip('THE STUDENT', 34), cx, cy + 150, lt, k_st + 0.2)
            if lt < k_st: pop(c, qmark(120), cx, cy, lt, k_c)
        if lt > k_ch:
            ttl(c, 'Everything we have is because of STUDENTS', lt, k_ch, y=120, size=50, kw=('STUDENTS',), sh=False)

t_em = T('toh ek minute')
@scene(t_em, T('isli teacher se') - 0.05, 'R')
def studentday(c, lt, dur, zx, k_e=at('exam pass', 'tick') - t_em, k_yt=at('youtube khulta', 'pop') - t_em, ks=[at('gante bhar', 'pop') - t_em,
               at('fir unke reply', 'pop') - t_em, at('fir unke reply', 'pop', 2) - t_em], k_p=at('padhai nahi', 'swipe') - t_em, k_b=at('ladne mein busy', 'impact') - t_em):
    a1 = win(lt, 0, k_yt)
    if a1 > 0:
        pop(c, label('be the student for a minute', 44, PL, f=cav), zx, 260, lt, 0.2, a1)
        pop(c, o_calendar(230), zx, 500, lt, k_e - 0.3, a1)
        if lt > k_e: pop(c, chip('EVERY DAY COUNTS', 32), zx, 690, lt, k_e, a1)
    a2 = win(lt, k_yt, k_b)
    if a2 > 0:
        pop(c, o_phone(330, 600), zx, 560, lt, k_yt, a2)
        for i, (k, tx) in enumerate(zip(ks, ('VIDEO', 'REPLY', 'REPLY TO REPLY'))):
            pop(c, o_ytcard(tx, 270, 130), zx, 380 + i * 150, lt, k, a2)
        if lt > k_p:
            pop(c, chip('LEARNING: NOTHING', 30), zx, 920, lt, k_p, a2)
    a3 = win(lt, k_b, dur + 1)
    if a3 > 0:
        sh = 20 * math.sin(lt * 10)
        pop(c, o_glove(200), zx - 120 + sh, 470, lt, k_b, a3); pop(c, o_glove(200, True), zx + 120 - sh, 470, lt, k_b, a3)
        pop(c, label('the teacher they trusted is busy', 40, PL, f=cav), zx, 660, lt, k_b + 0.2, a3)
        pop(c, chip('FIGHTING', 44), zx, 760, lt, k_b + 0.3, a3)

t_rq = T('isli teacher se')
@scene(t_rq, T('aur pr jayse') - 0.05, 'F')
def hours(c, lt, dur, zx, k_d=at('doubts mein', 'rise') - t_rq, ks=[at('ek revision lecture', 'pop') - t_rq, at('ek practice paper', 'pop') - t_rq,
          at('ek video jo', 'pop') - t_rq], k_s=at('chodna se', 'snap') - t_rq):
    ttl(c, 'Spend the HOURS on students', lt, 0.0, y=120, size=70, kw=('HOURS',), sh=False)
    a1 = win(lt, 0, ks[0])
    if a1 > 0:
        d = ImageDraw.Draw(c); cx, cy = 960, 540
        def hg(dd, w, h):
            dd.poly([(0, 0), (w, 0), (w * .56, h * .5), (w, h), (0, h), (w * .44, h * .5)], outline=WH, w=6)
        pop(c, art(('hg',), 200, 320, hg, glow=8), cx, cy, lt, 0.2, a1, fl=False)
        f = ease((lt - 0.3) / max(0.5, k_d - 0.3))
        d.polygon([(cx - 80 * (1 - f) - 10, cy - 150 + 140 * f), (cx + 80 * (1 - f) + 10, cy - 150 + 140 * f), (cx, cy - 10)], fill=PL + (int(255 * a1),))
        d.polygon([(cx - 85 * f, cy + 155), (cx + 85 * f, cy + 155), (cx, cy + 155 - 120 * f)], fill=P + (int(255 * a1),))
        pop(c, label('REPLIES', 40, SW, f=lambda s: mont(s, 'Black')), 560, 540, lt, 0.4, a1 * (1 - 0.5 * ramp(lt, k_d)))
        if lt > k_d: pop(c, label('→  DOUBTS', 48, P, f=lambda s: mont(s, 'Black')), 1380, 540, lt, k_d, a1)
    a2 = win(lt, ks[0], dur + 1)
    if a2 > 0:
        items = [(o_ytcard('REVISION', 260, 150), 'REVISION LECTURE'), (o_doc(170, 210, 5, 'PAPER'), 'PRACTICE PAPER'), (o_ytcard('VIDEO', 260, 150), 'ONE VIDEO')]
        for i, ((im, tx), k) in enumerate(zip(items, ks)):
            x = 480 + i * 480
            pop(c, glass(380, 330), x, 520, lt, k, a2, fl=False); pop(c, im, x, 480, lt, k + 0.05, a2)
            pop(c, label(tx, 30, WH, f=lambda s: mont(s, 'Black')), x, 640, lt, k + 0.1, a2)
        if lt > k_s: pop(c, label('that stops a tired student from quitting', 50, PL, f=cav), 960, 840, lt, k_s, a2)

t_pr = T('aur pr jayse')
@scene(t_pr, T('jab wo siye') - 0.05, 'C2')
def onevoice(c, lt, dur, zx, k_t=at('ek saath bolon', 'impact') - t_pr, k_b=at('banh hoon', 'stamp') - t_pr, k_n=at('sure sonai', 'pop') - t_pr,
             k_one=at('ek hi hai', 'tick') - t_pr):
    a1 = win(lt, 0, k_n - 0.2)
    if a1 > 0:
        pop(c, o_crowd(420, 170, 8, WH, 5), LZ, 520, lt, 0.2, a1)
        pop(c, label('not against each other…', 40, PL, f=cav), LZ, 660, lt, 0.4, a1)
        if lt > k_b: slam(c, o_stamp('NO PAID REVIEWS', 30), LZ, 780, lt, k_b, a1, rot=-6); slam(c, o_stamp('NO FAKE CLAIMS', 30), LZ, 860, lt, k_b + 0.3, a1, rot=4)
    a2 = win(lt, k_n - 0.2, dur + 1)
    if a2 > 0:
        rnd = random.Random(3)
        for i in range(6):
            pop(c, o_mega(90), LZ - 180 + (i % 3) * 180 + 10 * math.sin(lt * 9 + i), 420 + (i // 3) * 160, lt, k_n + 0.05 * i, a2, rot=rnd.uniform(-30, 30))
        pop(c, chip('ALONE = NOISE', 34, active=False), LZ, 760, lt, k_n + 0.3, a2)
        if lt > k_one: pop(c, o_person(160, WH, 'one'), LZ, 880, lt, k_one, a2) if False else None
    if lt > k_t:
        pop(c, o_mega(240), RZ, 470, lt, k_t)
        pop(c, chip('TOGETHER = ONE VOICE', 32), RZ, 680, lt, k_t + 0.2)
        if lt > k_one: pop(c, label('but the student is one', 42, PL, f=cav), RZ, 800, lt, k_one)

t_jw = T('jab wo siye')
@scene(t_jw, T('ek last baat') - 0.05, 'F')
def win_(c, lt, dur, zx, k_w=at('jeet ham', 'impact') - t_jw):
    pop(c, o_person(240, WH, 'grad'), 960, 560, lt, 0.1)
    u = ease((lt - 0.3) / 0.5); put(c, o_cap(150), 960, 330 + 60 * u, alpha=u, anchor='c')
    for i in range(6):
        a = math.pi * (1.05 + 0.18 * i)
        pop(c, o_person(110, PL), 960 + 420 * math.cos(a) * 1.3, 650 + 220 * math.sin(a) * -1 * 0 + 120, lt, 0.4 + 0.08 * i)
    pop(c, label('when the student becomes a CA', 48, PL, f=cav), 960, 140, lt, 0.2)
    if lt > k_w:
        pop(c, o_trophy(200), 960, 860, lt, k_w)
        ttl(c, 'WE ALL WIN', lt, k_w, y=240, size=90, kw=('WIN',))

t_lb = T('ek last baat')
@scene(t_lb, T('comment mein') - 0.05, 'L')
def books(c, lt, dur, zx, k_f=at('mazata', 'pop') - t_lb, k_x=at('padhai se clear', 'tick') - t_lb, k_off=at('video dekhna ban', 'swipe') - t_lb,
          k_b=at('books kholo', 'impact') - t_lb):
    a1 = win(lt, 0, k_b)
    if a1 > 0:
        on = 1 - ramp(lt, k_off, 0.3)
        def fight(d, w, h):
            person(d, w * .35, h * .3, w * .3, fill=PL); person(d, w * .65, h * .3, w * .3, fill=PL)
        pop(c, o_phone(300, 540, fight if on > 0.5 else None), zx, 500, lt, 0.2, a1)
        if lt > k_f: pop(c, label('fun to watch…', 44, PL, f=cav), zx, 820, lt, k_f, a1 * on)
        if lt > k_x: pop(c, label('…but books clear exams', 44, PL, f=cav), zx, 880, lt, k_x, a1)
    if lt > k_b:
        pop(c, o_book(300), zx, 480, lt, k_b)
        pop(c, chip('OPEN YOUR BOOKS', 40), zx, 700, lt, k_b + 0.2)

t_cm = T('comment mein')
@scene(t_cm, T('aur agar aap') - 0.05, 'R')
def comment(c, lt, dur, zx, k_1=at('openly bolna', 'tick') - t_cm, k_2=at('offer hoa', 'tick') - t_cm):
    def card(d, w, h):
        d.rect([0, 0, w, h], fill=(30, 15, 56, 235), outline=(255, 255, 255, 110), w=2, r=24)
        d.circ(60, 60, 26, fill=P); d.text((110, 60), 'Comment below', 30, WH, anchor='lm')
    pop(c, art(('cmt',), 600, 440, card, glow=8), zx, 520, lt, 0.2, fl=False)
    pop(c, chip('Should teachers say “it’s a business”?', 22, active=lt > k_1), zx, 470, lt, k_1)
    pop(c, chip('Ever offered something for a review?', 22, active=lt > k_2), zx, 580, lt, k_2)
    d = ImageDraw.Draw(c)
    for i in range(3):
        a = 0.4 + 0.6 * abs(math.sin(lt * 3 + i * 0.6))
        d.ellipse([zx - 40 + i * 30, 680, zx - 24 + i * 30, 696], fill=WH + (int(255 * a * ramp(lt, 0.4)),))

t_ag = T('aur agar aap')
@scene(t_ag, T('agli video') - 0.05, 'F')
def big4(c, lt, dur, zx, k_l=at('1 lakh', 'rise') - t_ag, k_b=at('apna before', 'impact') - t_ag):
    rnd = random.Random(9)
    n = int(60 * ease((lt - k_l) / 1.5)) if lt > k_l else 0
    for i in range(n):
        x = 220 + (i % 20) * 78; y = 820 - (i // 20) * 80
        put(c, o_building(70, ''), x, y, anchor='c', alpha=0.85)
    if lt > k_l: pop(c, chip('1 LAKH+ CA FIRMS', 36), 960, 960, lt, k_l)
    if lt > k_b:
        d = ImageDraw.Draw(c)
        for i, hh in enumerate((90, 140, 60)):
            x = 860 + i * 100; d.rounded_rectangle([x - 46, 560 - hh, x + 46, 560], 6, fill=(255, 255, 255, 60), outline=WH, width=3)
        pop(c, qmark(150), 960, 330, lt, k_b)
        ttl(c, 'Why no Indian BIG 4?', lt, k_b, y=140, size=80, kw=('BIG', '4?'))

t_nv = T('agli video')
@scene(t_nv, TOTAL + 5, 'F')
def endcard(c, lt, dur, zx):
    ttl(c, 'See you in the NEXT VIDEO.', lt, 0.2, y=520, size=84, kw=('NEXT', 'VIDEO.'), lead='till then, take care')
cue(t_nv, 'whoosh')

if __name__ == '__main__':
    main(sys.argv)
