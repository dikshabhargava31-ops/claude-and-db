"""Builds every scene file, the captions composition and index.html.

Times come from tools/timing.json (anchor words in the final edited voice).
Run: python3 tools/build.py
"""
import json, os
from kit import Scene, W, H, HERE
from chars import teacher, student, mini_student

T = json.load(open(os.path.join(HERE, "tools", "timing.json")))
A = T["anchors"]
TOTAL = T["total"]

# ---------------------------------------------------------------- palette
MINT = "#CDEBDF"      # tuition-room wall
FLOOR = "#B9875A"
TEAL = "#127A73"
CORAL = "#E8553B"
INK = "#28233A"
HALL = "#2D3446"      # big-coaching hall
GOLD = "#F4C542"

ORDER = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "s11", "s12", "s13", "s14", "s15", "s16", "s17"]
starts = [A[k] for k in ORDER]
ends = starts[1:] + [TOTAL]


def L(key, scene_key):
    """Anchor time local to a scene."""
    return round(A[key] - A[scene_key], 3)


def room_bg(extra=""):
    return f'''
  <div class="abs" style="inset:0;background:{MINT}"></div>
  <div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.18) 0 60px,transparent 60px 120px)"></div>
  <div class="abs" style="left:60px;top:520px;width:200px;height:240px;border-radius:16px;background:#9FD4E8;border:14px solid #FFFFFF;box-shadow:0 6px 0 rgba(0,0,0,.08)">
     <div class="abs" style="left:78px;top:0;width:16px;height:212px;background:#fff"></div></div>
  <div class="abs" style="left:840px;top:540px;width:170px;height:200px;">
     <div class="abs" style="left:0;top:60px;width:170px;height:14px;background:#8A5A36;border-radius:6px"></div>
     <div class="abs" style="left:14px;top:0;width:26px;height:60px;background:{CORAL};border-radius:4px"></div>
     <div class="abs" style="left:44px;top:10px;width:22px;height:50px;background:{TEAL};border-radius:4px"></div>
     <div class="abs" style="left:70px;top:4px;width:28px;height:56px;background:{GOLD};border-radius:4px"></div>
     <div class="abs" style="left:110px;top:20px;width:40px;height:40px;background:#6BB36B;border-radius:50% 50% 8px 8px"></div></div>
  <div class="abs" style="left:0;top:1180px;width:1080px;height:740px;background:{FLOOR}"></div>
  <div class="abs" style="left:0;top:1180px;width:1080px;height:18px;background:#8F6440"></div>
  <div class="abs" style="left:0;top:1198px;width:1080px;height:722px;background:repeating-linear-gradient(90deg,rgba(0,0,0,.06) 0 4px,transparent 4px 180px)"></div>
  {extra}'''


def hall_bg(sign=True):
    s = f'''
  <div class="abs" style="inset:0;background:{HALL}"></div>
  <div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.035) 0 2px,transparent 2px 90px)"></div>
  <div class="abs" style="left:0;top:1240px;width:1080px;height:680px;background:#1F2533"></div>'''
    for i, x in enumerate([140, 400, 680, 940]):
        s += f'<div class="abs" style="left:{x-60}px;top:30px;width:120px;height:16px;border-radius:8px;background:#E9F2FF;box-shadow:0 0 40px 10px rgba(220,235,255,.35)"></div>'
    return s


def table(top=1060, left=90, width=900, color="#E7A462"):
    return f'''<div class="abs" style="left:{left}px;top:{top}px;width:{width}px;height:44px;border-radius:14px;background:{color};box-shadow:0 8px 0 rgba(0,0,0,.15)"></div>
  <div class="abs" style="left:{left+40}px;top:{top+44}px;width:24px;height:{1200-top-24}px;background:#B97A40"></div>
  <div class="abs" style="left:{left+width-64}px;top:{top+44}px;width:24px;height:{1200-top-24}px;background:#B97A40"></div>'''


def char(sc, cid, svg, left, top, width=300, flip=False):
    h = int(width * 560 / 300)
    t = "transform:scaleX(-1);" if flip else ""
    sc.add(f'<div id="{cid}-wrap" class="abs" style="left:{left}px;top:{top}px;width:{width}px;height:{h}px"><div class="abs" style="inset:0;{t}">{svg}</div></div>')


def booklet(i, left, top, w=150, color="#3D63C9", label="CRASH<br>COURSE", rot=0):
    return f'''<div id="{i}" class="abs" style="left:{left}px;top:{top}px;width:{w}px;height:{int(w*1.3)}px;border-radius:10px;background:{color};
      box-shadow:0 8px 0 rgba(0,0,0,.2);transform:rotate({rot}deg);color:#fff;font:900 {int(w*0.15)}px/1.05 Inter;display:flex;align-items:center;justify-content:center;text-align:center">
      <div style="border:4px solid rgba(255,255,255,.7);padding:{int(w*0.06)}px;border-radius:6px">{label}</div></div>'''


def plan_card(i, left, top, name, color, lines, w=420, head="APNA PLAN"):
    li = "".join(f'<div id="{i}-l{k}" style="display:flex;gap:14px;align-items:center;margin:10px 0"><span style="width:38px;height:38px;border-radius:10px;background:{color};color:#fff;font:900 26px/38px Inter;text-align:center">{k+1}</span><span>{l}</span></div>' for k, l in enumerate(lines))
    return f'''<div id="{i}" class="card" style="left:{left}px;top:{top}px;width:{w}px;background:#FFFDF6;overflow:hidden">
      <div style="background:{color};color:#fff;padding:20px 28px;font:900 40px/1 Inter;display:flex;justify-content:space-between"><span>{name}</span><span style="font-size:28px;opacity:.9;align-self:center">{head}</span></div>
      <div style="padding:12px 28px 18px;font:800 34px/1.2 Inter;color:{INK}">{li}</div></div>'''


scenes = []

# ============================================================ S1 hook
def s1():
    d = ends[0] - starts[0]
    sc = Scene("s1", d + 0.22, MINT)
    sc.add(room_bg(table(1080)))
    sc.chip("c1", 'Saal bhar <span style="background:#FFD23F;padding:0 8px">AAPSE</span> padhe', 250, 0.05, bg="#fff", fg=INK)
    char(sc, "t", teacher("t"), 70, 560, 330)
    char(sc, "ro", student("ro", "boy", shirt="#fff", tie=CORAL), 470, 700, 250)
    char(sc, "pr", student("pr", "girl", shirt="#fff", tie=TEAL, hair="#2A1A12"), 720, 700, 250)
    sc.add(table(1080))
    # calendar flipping months
    sc.add('''<div id="s1-cal" class="card" style="left:560px;top:500px;width:200px;height:170px;background:#fff;text-align:center;overflow:hidden">
      <div style="background:#E8553B;color:#fff;font:900 28px/48px Inter">2026</div>
      <div style="position:relative;height:122px">''' + "".join(
        f'<div id="s1-m{k}" class="abs" style="left:0;top:0;width:200px;font:900 54px/122px Inter;color:#28233A;opacity:{1 if k == 0 else 0}">{m}</div>'
        for k, m in enumerate(["APR", "JUL", "SEP", "NOV", "JAN"])) + '</div></div>')
    sc.pop("#s1-cal", 0.25)
    for k in range(1, 5):
        sc.tw(f'tl.set("#s1-m{k-1}",{{opacity:0}},{0.5+k*0.45:.2f}).set("#s1-m{k}",{{opacity:1}},{0.5+k*0.45:.2f});')
    sc.alive("t"); sc.alive("ro", 0.5); sc.alive("pr", 1.1)
    tl = L("s1_leave", "s1")
    sc.hide("#s1-c1-in", tl - 0.1)
    sc.chip("c2", 'Crash course? <span style="background:#fff;color:#28233A;padding:0 8px;border-radius:10px">BADI COACHING</span>', 250, tl, bg=CORAL, fg="#fff", size=50)
    sc.hide("#s1-cal", tl)
    # students turn and walk out right
    for i, p in enumerate(["ro", "pr"]):
        sc.tw(f'tl.to("#{p}-wrap",{{x:{700 - i*80},duration:1.1,ease:"power2.in"}},{tl+0.6+i*0.15:.2f});')
    sc.mood("t", "sad", tl + 0.8); sc.brows("t", "worry", tl + 0.8)
    sc.add(f'<div id="s1-door" class="abs" style="left:900px;top:600px;width:180px;height:580px;background:#2D3446;border-radius:16px 0 0 0;opacity:0"><div style="color:#FFD23F;font:900 30px/1.1 Inter;text-align:center;margin-top:30px">BADI<br>COACHING<br>→</div></div>')
    sc.fade("#s1-door", tl + 0.2)
    sc.tw('tl.set("#s1-door",{zIndex:0},0);')
    return sc

# ============================================================ S2 why
def s2():
    k = "s2"; d = ends[1] - starts[1]
    sc = Scene(k, d + 0.22, MINT)
    sc.add(room_bg(table(1080)))
    char(sc, "t2", teacher("t2"), 375, 700, 300)
    sc.add(table(1080))
    sc.mood("t2", "sad", 0); sc.brows("t2", "worry", 0)
    sc.alive("t2")
    sc.chip("c1", "KYUN?", 240, 0.05, bg=INK, fg="#FFD23F", size=72, out=L("s2_x", k) + 1.2)
    x = L("s2_x", k)
    sc.add(f'''<div id="s2-card" class="card" style="left:110px;top:430px;width:760px;padding:28px 30px;background:#fff;text-align:center;font:900 48px/1.2 Inter;color:{INK}">
      "Aapne achha nahi padhaya?"</div><div id="s2-x" class="abs" style="left:840px;top:390px;font:900 170px/1 Inter;color:{CORAL};opacity:0">✕</div>''')
    sc.pop("#s2-card", x)
    sc.stamp("#s2-x", x + 1.0)
    sc.tw(f'tl.to("#s2-card",{{rotation:-2,duration:.15}},{x+1.15:.2f});')
    sc.chip("c2", 'Galti aapki <span style="background:#FFD23F;color:#28233A;padding:0 8px;border-radius:8px">NAHI</span>', 240, x + 1.3, bg=TEAL, fg="#fff", size=56)
    sc.mood("t2", "flat", x + 1.2); sc.brows("t2", "normal", x + 1.2)
    return sc

# ============================================================ S3 big name + written plan
def s3():
    k = "s3"; d = ends[2] - starts[2]
    sc = Scene(k, d + 0.22, HALL)
    sc.add(hall_bg())
    sc.add('''<div id="s3-bld" class="abs" style="left:190px;top:560px;width:700px;height:680px;background:#3A4560;border-radius:20px 20px 0 0">
      <div id="s3-sign" class="abs" style="left:40px;top:-40px;width:620px;height:120px;border-radius:24px;background:#141824;border:6px solid #FFD23F;
         box-shadow:0 0 40px rgba(255,210,63,.6);color:#FFD23F;font:900 48px/108px Inter;text-align:center;letter-spacing:0;white-space:nowrap">TOP RANK CLASSES</div>''' +
        "".join(f'<div class="abs" style="left:{60+c*160}px;top:{130+r*150}px;width:110px;height:100px;border-radius:10px;background:#9FC2F0;opacity:.75"></div>' for r in range(3) for c in range(4)) +
        '<div class="abs" style="left:290px;top:560px;width:120px;height:120px;background:#1F2533;border-radius:10px 10px 0 0"></div></div>')
    sc.rise("#s3-bld", 0.1, 120)
    sc.tw('tl.fromTo("#s3-sign",{opacity:.3},{opacity:1,duration:.08,repeat:4,yoyo:true},0.45);')
    sc.chip("c1", 'Ek <span style="background:#FFD23F;padding:0 8px;border-radius:8px">BADA NAAM</span>', 250, 0.3, bg="#fff", fg=INK)
    p = L("s3_plan", k)
    sc.add(f'''<div id="s3-plan" class="card" style="left:560px;top:760px;width:400px;background:#fff;padding:26px 30px;font:800 30px/1.5 Inter;color:{INK};transform:rotate(4deg)">
      <div style="font:900 36px/1.2 Inter;color:{CORAL};margin-bottom:10px">CRASH COURSE PLAN</div>
      <div>Day 1–10: Algebra</div><div>Day 11–20: Geometry</div><div>Day 21–30: Mock Tests</div>
      <div style="margin-top:8px;height:10px;background:repeating-linear-gradient(90deg,#BFC6D6 0 30px,transparent 30px 40px)"></div></div>''')
    sc.drop("#s3-plan", p)
    sc.chip("c2", 'Aur ek <span style="background:#FFD23F;padding:0 8px;border-radius:8px">LIKHA HUA PLAN</span>', 360, p + 0.2, bg="#fff", fg=INK, size=48)
    return sc

# ============================================================ S4 who is the plan for
def s4():
    k = "s4"; d = ends[3] - starts[3]
    sc = Scene(k, d + 0.22, HALL)
    sc.add(hall_bg())
    sc.add(f'''<div id="s4-plan" class="card" style="left:290px;top:620px;width:500px;background:#fff;padding:34px 36px;font:800 36px/1.5 Inter;color:{INK}">
      <div style="font:900 42px/1.2 Inter;color:{CORAL};margin-bottom:10px">CRASH COURSE PLAN</div>
      <div>Day 1–10: Algebra</div><div>Day 11–20: Geometry</div><div>Day 21–30: Mock Tests</div>
      <div style="margin-top:18px;font:900 34px/1 Inter;color:#8A93A8">FOR: ________</div></div>''')
    sc.pop("#s4-plan", 0.05)
    sc.add('<div id="s4-q" class="abs" style="left:700px;top:520px;width:200px;font:900 220px/1 Inter;color:#FFD23F;text-align:center">?</div>')
    sc.pop("#s4-q", 0.6)
    sc.tw('tl.to("#s4-q",{rotation:12,duration:.4,yoyo:true,repeat:3,ease:"sine.inOut"},0.9);')
    sc.chip("c1", 'Kiske <span style="background:#FFD23F;padding:0 8px;border-radius:8px">LIYE</span>?', 250, 0.3, bg="#fff", fg=INK, size=60)
    return sc

# ============================================================ S5 500 students, one booklet
def s5():
    k = "s5"; d = ends[4] - starts[4]
    sc = Scene(k, d + 0.22, HALL)
    sc.add(hall_bg())
    cols, rows = 9, 5
    figs = []
    pal = ["#5C6B8A", "#6E7C9C", "#56627E"]
    skins = ["#D9A07A", "#E3AC86", "#C98E68", "#DDA47E"]
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            x = 40 + c * 112 + (r % 2) * 20
            y = 560 + r * 112
            figs.append(f'<div id="s5-f{i}" class="abs" style="left:{x}px;top:{y}px;width:96px;height:128px">{mini_student(pal[i%3], skins[i%4], book="#3D63C9" )}</div>')
    sc.add("".join(figs))
    for r in range(rows):
        sc.tw(f'tl.fromTo("[id^=s5-f]",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.25,stagger:.012,ease:"power2.out"}},0.15);')
        break
    sc.add('<div id="s5-cnt" class="chip" style="top:250px"><span id="s5-cnt-in" style="background:#FFD23F;color:#28233A;font-size:84px">👥 <b id="s5-num">0</b> bachche</span></div>')
    sc.pop("#s5-cnt-in", 0.1)
    sc.tw('const o5={v:0};tl.to(o5,{v:500,duration:1.1,ease:"power2.out",onUpdate:()=>{document.querySelector("#s5-num").textContent=Math.round(o5.v)}},0.2);')
    b = L("s5_book", k)
    sc.chip("c2", 'Sabke haath mein <span style="background:#FFD23F;color:#28233A;padding:0 8px;border-radius:8px">EK HI</span> booklet', 390, b, bg="#fff", fg=INK, size=46)
    sc.add(booklet("s5-bk", 460, 1110, 160, rot=-4))
    sc.tw(f'tl.fromTo("#s5-bk",{{y:200,opacity:0,scale:.6}},{{y:0,opacity:1,scale:1.3,duration:.4,ease:"back.out(1.6)"}},{b+0.1:.2f});')
    sc.tw(f'tl.to("#s5-bk",{{opacity:0,duration:.2}},{d-0.6:.2f});')
    return sc

# ============================================================ S6 topper and weak student, same booklet
def s6():
    k = "s6"; d = ends[5] - starts[5]
    sc = Scene(k, d + 0.22, HALL)
    sc.add(hall_bg())
    char(sc, "tp", student("tp", "girl", shirt="#E9EDF5", tie=GOLD, hair="#1C130D", glasses=True), 110, 660, 280)
    sc.add(f'<div id="s6-b1" class="chip" style="top:0;left:-290px"><span style="position:absolute;left:0;top:560px;background:{GOLD};color:{INK};font-size:40px;padding:12px 24px">⭐ TOPPER</span></div>')
    sc.add(f'<div id="s6-l1" class="abs" style="left:140px;top:560px;width:220px;text-align:center"><span style="display:inline-block;background:{GOLD};color:{INK};font:900 40px/1 Inter;padding:14px 22px;border-radius:999px">⭐ TOPPER</span></div>')
    sc.tw('tl.set("#s6-b1",{opacity:0},0);')
    sc.pop("#s6-l1", 0.1)
    sc.add(booklet("s6-bk1", 175, 1080, 150, rot=-6))
    sc.rise("#s6-bk1", 0.35, 120)
    sc.alive("tp")
    w = L("s6_weak", k)
    char(sc, "wk", student("wk", "boy", shirt="#E9EDF5", tie="#6E7C9C", hair="#2A1E14"), 690, 660, 280)
    sc.add(f'<div id="s6-l2" class="abs" style="left:715px;top:560px;width:230px;text-align:center"><span style="display:inline-block;background:#8A93A8;color:#fff;font:900 40px/1 Inter;padding:14px 22px;border-radius:999px">KAMZOR</span></div>')
    sc.slide_in("#wk-wrap", w - 0.2, 400)
    sc.pop("#s6-l2", w)
    sc.add(booklet("s6-bk2", 755, 1080, 150, rot=5))
    sc.rise("#s6-bk2", w + 0.3, 120)
    sc.mood("wk", "sad", w); sc.brows("wk", "worry", w)
    sc.alive("wk", 0.7, w)
    sc.add(f'<div id="s6-eq" class="abs" style="left:440px;top:1090px;width:200px;text-align:center;font:900 120px/1 Inter;color:#FFD23F">=</div>')
    sc.pop("#s6-eq", w + 0.7)
    sc.chip("c1", '<span style="background:#FFD23F;padding:0 8px;border-radius:8px">SAME</span> booklet', 280, w + 0.8, bg="#fff", fg=INK)
    return sc

# ============================================================ S7 nobody knows Rohan / Priya
def s7():
    k = "s7"; d = ends[6] - starts[6]
    sc = Scene(k, d + 0.22, HALL)
    sc.add(hall_bg())
    figs = []
    for r in range(3):
        for c in range(8):
            x = 30 + c * 130 + (r % 2) * 30
            y = 1000 + r * 100
            figs.append(f'<div class="abs" style="left:{x}px;top:{y}px;width:90px;height:120px;opacity:.55">{mini_student()}</div>')
    sc.add("".join(figs))
    sc.chip("c1", 'Wahan <span style="background:#FFD23F;padding:0 8px;border-radius:8px">KISI KO</span> nahi pata', 250, 0.05, bg="#fff", fg=INK, size=50)
    char(sc, "r7", student("r7", "boy", shirt="#fff", tie=CORAL), 90, 660, 260)
    sc.slide_in("#r7-wrap", 0.5, -400)
    sc.mood("r7", "flat", 0.5); sc.brows("r7", "worry", 0.5)
    sc.alive("r7", 0.2)
    sc.add(f'<div id="s7-n1" class="abs" style="left:120px;top:1170px;width:200px;text-align:center"><span style="background:#fff;color:{INK};font:900 34px/1 Inter;padding:10px 20px;border-radius:999px;display:inline-block">ROHAN</span></div>')
    sc.pop("#s7-n1", 0.7)
    sc.add(f'<div id="s7-b1" class="bub" style="left:60px;top:470px;width:420px;--tail:150px">Trigonometry<br><span class="em">sin θ? cos θ?</span> 😵</div>')
    sc.pop("#s7-b1", 1.2)
    p = L("s7_priya", k)
    char(sc, "p7", student("p7", "girl", shirt="#fff", tie=TEAL, hair="#2A1A12"), 730, 660, 260)
    sc.slide_in("#p7-wrap", p - 0.1, 400)
    sc.alive("p7", 0.9, p)
    sc.add(f'<div id="s7-n2" class="abs" style="left:760px;top:1170px;width:200px;text-align:center"><span style="background:#fff;color:{INK};font:900 34px/1 Inter;padding:10px 20px;border-radius:999px;display:inline-block">PRIYA</span></div>')
    sc.pop("#s7-n2", p + 0.1)
    sc.add(f'<div id="s7-b2" class="bub" style="left:600px;top:470px;width:420px;--tail:240px">Sirf<br><span class="em2">STATISTICS</span> 📊</div>')
    sc.pop("#s7-b2", p + 0.5)
    return sc

# ============================================================ S8 you know
def s8():
    k = "s8"; d = ends[7] - starts[7]
    sc = Scene(k, d + 0.22, MINT)
    sc.add(room_bg())
    char(sc, "t8", teacher("t8"), 375, 560, 330)
    char(sc, "r8", student("r8", "boy", shirt="#fff", tie=CORAL), 60, 720, 240)
    char(sc, "p8", student("p8", "girl", shirt="#fff", tie=TEAL, hair="#2A1A12"), 780, 720, 240)
    sc.add(table(1100))
    sc.alive("t8"); sc.alive("r8", .4); sc.alive("p8", .9)
    sc.chip("c1", 'Aapko <span style="background:#FFD23F;padding:0 8px;border-radius:8px">PATA</span> hai', 250, 0.05, bg="#fff", fg=INK, size=60)
    sc.add(f'<div id="s8-n1" class="abs" style="left:40px;top:560px;width:280px;text-align:center"><span style="display:inline-block;background:#FFF3B0;color:{INK};font:800 32px/1.25 Inter;padding:14px 18px;border-radius:8px;transform:rotate(-4deg);box-shadow:0 6px 0 rgba(0,0,0,.12)">Rohan:<br><b class="em">Trigo</b> mein atakta</span></div>')
    sc.add(f'<div id="s8-n2" class="abs" style="left:760px;top:560px;width:280px;text-align:center"><span style="display:inline-block;background:#FFD6E4;color:{INK};font:800 32px/1.25 Inter;padding:14px 18px;border-radius:8px;transform:rotate(4deg);box-shadow:0 6px 0 rgba(0,0,0,.12)">Priya:<br>sirf <b class="em2">Stats</b></span></div>')
    sc.pop("#s8-n1", 0.4); sc.pop("#s8-n2", 0.65)
    pw = L("s8_power", k)
    sc.chip("c2", 'Sabse badi <span style="background:#fff;color:#127A73;padding:0 10px;border-radius:10px">TAAKAT</span> 💪', 360, pw + 0.3, bg=TEAL, fg="#fff", size=56)
    sc.tw(f'tl.fromTo("#t8-wrap",{{scale:1}},{{scale:1.06,duration:.3,ease:"back.out(2)",transformOrigin:"50% 100%"}},{pw+0.3:.2f});')
    return sc

# ============================================================ S9 Hawthorne effect
def s9():
    k = "s9"; d = ends[8] - starts[8]
    sc = Scene(k, d + 0.22, "linear-gradient(180deg,#FFE6D6,#FFD1BD)")
    sc.chip("c1", "PSYCHOLOGY", 250, 0.05, bg=INK, fg="#fff", size=46)
    q = L("s9_quote", k)
    words = ["People", "do", '<span class="em">better</span>', "when", "they", "feel", '<span class="em2">noticed.</span>']
    ws = "".join(f'<span id="s9-w{i}" style="opacity:0;display:inline-block;margin-right:14px">{w}</span>' for i, w in enumerate(words))
    sc.add(f'''<div id="s9-card" class="card" style="left:100px;top:560px;width:880px;background:#fff;overflow:hidden">
      <div style="background:{TEAL};color:#fff;padding:30px 40px;font:900 58px/1 Inter;letter-spacing:.02em">HAWTHORNE EFFECT</div>
      <div style="padding:40px 44px 50px;font:900 70px/1.2 Inter;color:{INK}">{ws}</div>
      <div id="s9-eye" class="abs" style="right:40px;bottom:30px;font:400 110px/1 Inter">👁️</div></div>''')
    sc.pop("#s9-card", 0.3)
    sc.tw('tl.set("#s9-eye",{opacity:0},0);')
    span = max(1.6, min(2.6, (d - q) * 0.6))
    for i in range(len(words)):
        sc.tw(f'tl.to("#s9-w{i}",{{opacity:1,duration:.12}},{q + i * span / len(words):.2f});')
    sc.pop("#s9-eye", q + span)
    return sc

# ============================================================ S10 don't copy
def s10():
    k = "s10"; d = ends[9] - starts[9]
    sc = Scene(k, d + 0.22, MINT)
    sc.add(room_bg())
    sc.add(booklet("s10-bk", 330, 600, 420, label="BADI COACHING<br>KA PLAN"))
    sc.pop("#s10-bk", 0.1)
    sc.add('<div id="s10-x" class="abs" style="left:290px;top:620px;width:500px;font:900 520px/1 Inter;color:#E8553B;text-align:center;opacity:0;text-shadow:0 10px 0 rgba(0,0,0,.15)">✕</div>')
    sc.stamp("#s10-x", 0.9)
    sc.chip("c1", '<span style="background:#fff;color:#E8553B;padding:0 10px;border-radius:10px">COPY</span> mat kijiye', 260, 0.3, bg=CORAL, fg="#fff", size=60)
    return sc

# ============================================================ S11 what they can't do: own plan per child
def s11():
    k = "s11"; d = ends[10] - starts[10]
    sc = Scene(k, d + 0.22, MINT)
    sc.add(room_bg())
    sc.chip("c1", 'Jo woh <span style="background:#FFD23F;padding:0 8px;border-radius:8px">500</span> ke saath<br>kar hi nahi sakte', 240, 0.1, bg="#fff", fg=INK, size=48)
    pl = L("s11_plan", k)
    sc.hide("#s11-c1-in", pl - 0.15)
    sc.chip("c2", 'Har bachcha = <span style="background:#fff;color:#127A73;padding:0 10px;border-radius:10px">APNA PLAN</span>', 260, pl, bg=TEAL, fg="#fff", size=52)
    cards = [("ROHAN", CORAL, ["Trigonometry", "Heights &amp; Distances"], -8, 70),
             ("PRIYA", "#7A3CC8", ["Statistics", "Probability"], 0, 330),
             ("AMAN", "#2E86C1", ["Quadratic Equations", "Polynomials"], 8, 590)]
    for i, (n, c, ls, rot, x) in enumerate(cards):
        sc.add(f'<div id="s11-pc{i}" class="abs" style="left:{150 + i*60}px;top:{470 + i*250}px"><div style="transform:rotate({rot/3:.1f}deg)">{plan_card(f"s11-p{i}", 0, 0, n, c, ls, 660, "APNA PLAN")}</div></div>')
        sc.tw(f'tl.fromTo("#s11-pc{i}",{{y:500,opacity:0}},{{y:0,opacity:1,duration:.4,ease:"back.out(1.5)"}},{pl + 0.3 + i*0.25:.2f});')
    return sc

# ============================================================ S12 Rohan's plan (teacher talks)
def s12():
    k = "s12"; d = ends[11] - starts[11]
    sc = Scene(k, d + 0.22, MINT)
    sc.add(room_bg())
    char(sc, "t12", teacher("t12"), 60, 860, 260)
    char(sc, "r12", student("r12", "boy", shirt="#fff", tie=CORAL), 770, 900, 230)
    sc.add(table(1120))
    sc.alive("t12"); sc.alive("r12", 0.6)
    sc.lipsync("t12", T["lips"]["s12"])
    sc.add(plan_card("s12-pc", 170, 470, "ROHAN", CORAL, ["Trigonometry", "Heights &amp; Distances", "Coordinate Geometry"], 740, "3 KAMZOR CHAPTER"))
    sc.pop("#s12-pc", 0.4)
    for i in range(3):
        sc.tw(f'tl.fromTo("#s12-pc-l{i}",{{x:-30,opacity:0}},{{x:0,opacity:1,duration:.25}},{0.9 + i*0.35:.2f});')
    tw = L("s12_two", k)
    sc.add('<div id="s12-cal" class="abs" style="left:310px;top:760px;width:460px;text-align:center"><span style="display:inline-block;background:#28233A;color:#FFD23F;font:900 46px/1 Inter;padding:18px 30px;border-radius:999px">📅 Agle 2 HAFTE</span></div>')
    sc.pop("#s12-cal", tw)
    sc.mood("r12", "smile", 0)
    return sc

# ============================================================ S13 Priya 68 -> 80
def s13():
    k = "s13"; d = ends[12] - starts[12]
    sc = Scene(k, d + 0.22, MINT)
    sc.add(room_bg())
    char(sc, "t13", teacher("t13"), 60, 860, 260)
    char(sc, "p13", student("p13", "girl", shirt="#fff", tie=TEAL, hair="#2A1A12"), 770, 900, 230)
    sc.add(table(1120))
    sc.alive("t13"); sc.alive("p13", 0.6)
    sc.lipsync("t13", T["lips"]["s13"])
    # score meter
    sc.add(f'''<div id="s13-m" class="card" style="left:240px;top:480px;width:600px;height:200px;background:#fff;padding:24px 30px">
      <div style="font:900 34px/1 Inter;color:{INK}">PRIYA · Maths</div>
      <div class="abs" style="left:30px;top:96px;width:540px;height:44px;border-radius:22px;background:#ECE8F7"></div>
      <div id="s13-bar" class="abs" style="left:30px;top:96px;width:540px;height:44px;border-radius:22px;background:#7A3CC8;transform-origin:0 50%"></div>
      <div id="s13-goal" class="abs" style="left:{30+540*0.8-4}px;top:84px;width:8px;height:68px;background:{CORAL};border-radius:4px;opacity:0"></div>
      <div class="abs" style="left:30px;top:150px;font:900 32px/1 Inter;color:#7A3CC8"><span id="s13-num">68</span> / 100</div>
      <div id="s13-tg" class="abs" style="left:380px;top:150px;font:900 32px/1 Inter;color:{CORAL};opacity:0">TARGET 80 🎯</div></div>''')
    sc.pop("#s13-m", 0.3)
    sc.tw('tl.fromTo("#s13-bar",{scaleX:0},{scaleX:.68,duration:.6,ease:"power2.out"},0.5);')
    e = L("s13_80", k)
    sc.fade("#s13-goal", e); sc.fade("#s13-tg", e)
    sc.tw(f'tl.to("#s13-bar",{{scaleX:.8,duration:.9,ease:"power2.inOut"}},{e+0.2:.2f});')
    sc.tw(f'const o13={{v:68}};tl.to(o13,{{v:80,duration:.9,ease:"power2.inOut",onUpdate:()=>{{document.querySelector("#s13-num").textContent=Math.round(o13.v)}}}},{e+0.2:.2f});')
    tp = L("s13_topics", k)
    sc.hide("#s13-m", tp - 0.15)
    sc.add(plan_card("s13-pc", 240, 470, "PRIYA", "#7A3CC8", ["Mean", "Median", "Mode", "Ogive", "Probability"], 600, "5 TOPICS"))
    sc.tw(f'tl.set("#s13-pc",{{opacity:0}},0);')
    sc.pop("#s13-pc", tp)
    for i in range(5):
        sc.tw(f'tl.fromTo("#s13-pc-l{i}",{{x:-30,opacity:0}},{{x:0,opacity:1,duration:.2}},{tp + 0.3 + i*0.22:.2f});')
    sc.mood("p13", "smile", 0)
    return sc

# ============================================================ S14 2 minutes, once a week, one child
def s14():
    k = "s14"; d = ends[13] - starts[13]
    sc = Scene(k, d + 0.22, MINT)
    sc.add(room_bg())
    days = ["M", "T", "W", "T", "F", "S", "S"]
    cells = "".join(f'<div id="s14-d{i}" style="width:100px;height:100px;border-radius:18px;background:{"#FFD23F" if i == 2 else "#fff"};font:900 44px/100px Inter;text-align:center;color:{INK};box-shadow:0 5px 0 rgba(0,0,0,.1)">{x}</div>' for i, x in enumerate(days))
    sc.add(f'<div id="s14-wk" class="abs" style="left:70px;top:480px;width:940px;display:flex;gap:20px;justify-content:center">{cells}</div>')
    sc.pop("#s14-wk", 0.1)
    sc.add(f'<div id="s14-ring" class="abs" style="left:{70+ (940-7*100-6*20)//2 + 2*120 - 14}px;top:466px;width:128px;height:128px;border:9px solid {CORAL};border-radius:50%;opacity:0"></div>')
    sc.pop("#s14-ring", 0.6)
    sc.chip("c1", 'Hafte mein <span style="background:#FFD23F;padding:0 8px;border-radius:8px">1 BAAR</span>', 250, 0.3, bg="#fff", fg=INK, size=52)
    tw = L("s14_two", k)
    sc.add(f'''<div id="s14-clock" class="abs" style="left:380px;top:640px;width:320px;height:150px;border-radius:28px;background:{INK};color:#FFD23F;font:900 96px/150px Inter;text-align:center;box-shadow:0 10px 0 rgba(0,0,0,.2)"><span id="s14-t">2:00</span></div>''')
    sc.pop("#s14-clock", tw)
    sc.tw(f'const o14={{v:120}};tl.to(o14,{{v:0,duration:{max(1.0, d - tw - 0.6):.2f},ease:"none",onUpdate:()=>{{const s=Math.round(o14.v);document.querySelector("#s14-t").textContent=Math.floor(s/60)+":"+String(s%60).padStart(2,"0")}}}},{tw+0.3:.2f});')
    on = L("s14_one", k)
    char(sc, "t14", teacher("t14"), 140, 830, 230)
    char(sc, "r14", student("r14", "boy", shirt="#fff", tie=CORAL), 700, 900, 200, flip=False)
    sc.add(table(1140, 200, 680))
    sc.rise("#t14-wrap", on - 0.1, 200); sc.rise("#r14-wrap", on, 200)
    sc.alive("t14", 0, on); sc.alive("r14", .5, on)
    sc.add(f'<div id="s14-one" class="abs" style="left:380px;top:860px;width:320px;text-align:center"><span style="display:inline-block;background:{TEAL};color:#fff;font:900 40px/1.1 Inter;padding:14px 24px;border-radius:999px">Sirf 1 bachcha</span></div>')
    sc.pop("#s14-one", on + 0.4)
    return sc

# ============================================================ S15 made just for me -> stays
def s15():
    k = "s15"; d = ends[14] - starts[14]
    sc = Scene(k, d + 0.22, MINT)
    sc.add(room_bg())
    char(sc, "r15", student("r15", "boy", shirt="#fff", tie=CORAL), 380, 700, 320)
    sc.alive("r15")
    sc.add(f'<div id="s15-b" class="bub" style="left:240px;top:420px;width:600px;--tail:270px">"Yeh plan <span class="em">SIRF MERE</span> liye bana hai"</div>')
    sc.pop("#s15-b", 0.5)
    sc.add(plan_card("s15-pc", 330, 1000, "ROHAN", CORAL, ["Trigonometry"], 420, "MERA PLAN"))
    sc.rise("#s15-pc", 0.3, 160)
    sc.add('<div id="s15-heart" class="abs" style="left:700px;top:820px;font:400 90px/1 Inter">💛</div>')
    sc.pop("#s15-heart", 1.0)
    st = L("s15_stay", k)
    sc.add(f'<div id="s15-door" class="abs" style="left:900px;top:600px;width:180px;height:580px;background:#2D3446;border-radius:16px 0 0 0"><div style="color:#FFD23F;font:900 30px/1.1 Inter;text-align:center;margin-top:30px">BADI<br>COACHING<br>→</div></div>')
    sc.slide_in("#s15-door", st - 0.3, 300)
    sc.add('<div id="s15-dx" class="abs" style="left:900px;top:760px;width:180px;font:900 200px/1 Inter;color:#E8553B;text-align:center;opacity:0">✕</div>')
    sc.stamp("#s15-dx", st + 0.6)
    sc.chip("c1", 'Woh <span style="background:#FFD23F;padding:0 8px;border-radius:8px">KAHIN NAHI</span> jaata', 260, st + 0.5, bg="#fff", fg=INK, size=54)
    return sc

# ============================================================ S16 takeaway
def s16():
    k = "s16"; d = ends[15] - starts[15]
    sc = Scene(k, d + 0.22, "linear-gradient(180deg,#D7F0E8,#BFE6DA)")
    sc.add(f'''<div id="s16-a" class="card" style="left:90px;top:440px;width:900px;background:#fff;padding:34px 40px;display:flex;gap:30px;align-items:center">
      <div style="font:400 100px/1 Inter">🏢</div>
      <div style="font:900 50px/1.2 Inter;color:{INK}">Badi coaching<br><span style="color:#8A93A8">→ <b>EK</b> crash course<br><span style="font-size:34px">(sabke liye same)</span></span></div></div>''')
    sc.pop("#s16-a", 0.2)
    y = L("s16_you", k)
    sc.add(f'''<div id="s16-b" class="card" style="left:90px;top:830px;width:900px;background:{TEAL};padding:34px 40px;display:flex;gap:30px;align-items:center">
      <div style="font:400 100px/1 Inter">🧑‍🏫</div>
      <div style="font:900 50px/1.2 Inter;color:#fff">Aap<br>→ uska <span style="background:#FFD23F;color:{INK};padding:0 10px;border-radius:10px">APNA</span><br>crash course</div></div>''')
    sc.pop("#s16-b", y)
    sc.tw(f'tl.to("#s16-a",{{opacity:.55,scale:.96,duration:.3}},{y:.2f});')
    sc.tw(f'tl.to("#s16-b",{{scale:1.04,duration:.5,yoyo:true,repeat:3,ease:"sine.inOut"}},{y+0.8:.2f});')
    return sc

# ============================================================ S17 CTA
def s17():
    k = "s17"; d = ends[16] - starts[16]
    sc = Scene(k, d, "linear-gradient(180deg,#FFF1C9,#FFE08A)", exit=False)
    sc.add(f'''<div id="s17-q" class="card" style="left:90px;top:520px;width:900px;background:#fff;padding:50px 50px;text-align:center">
      <div style="font:900 64px/1.2 Inter;color:{INK}">Aap apne bachchon ke liye kya <span style="background:#FFD23F;padding:0 12px;border-radius:12px">ALAG</span> karte hain?</div></div>''')
    sc.pop("#s17-q", 0.2)
    c = L("s17_comment", k)
    sc.add(f'''<div id="s17-c" class="abs" style="left:110px;top:960px;width:860px;height:150px;border-radius:75px;white-space:nowrap;background:{INK};display:flex;align-items:center;justify-content:center;gap:24px;color:#fff;font:900 52px/1 Inter">
      <svg width="70" height="70" viewBox="0 0 24 24"><path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4V6a2 2 0 0 1 2-2z" fill="#FFD23F"/></svg>Comment mein bataiye 👇</div>''')
    sc.pop("#s17-c", c)
    sc.tw(f'tl.to("#s17-c",{{scale:1.05,duration:.35,yoyo:true,repeat:3,ease:"sine.inOut"}},{c+0.5:.2f});')
    return sc


# explicit effects: (kind, anchor, offset)
EXTRA_FX = [
    ("swish", "s1_leave", 0.6), ("stinger", "s1_leave", 0.8),
    ("buzz", "s2_x", 1.0), ("ding", "s2_x", 1.3),
    ("buzz", "s3", 0.45),
    ("ticks", "s5", 0.2), ("stinger", "s5_book", 0.1),
    ("stinger", "s6_weak", 0.7),
    ("bell", "s9", 0.3), ("type", "s9_quote", 0.0),
    ("buzz", "s10", 0.9),
    ("ding", "s12_two", 0.0),
    ("bell", "s13_80", 0.2),
    ("clock", "s14_two", 0.3),
    ("buzz", "s15_stay", 0.6), ("bell", "s15_stay", 0.9),
    ("ding", "s16_you", 0.0),
    ("riser", "s10", -1.6), ("riser", "s17", -1.6),
]

BUILDERS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17]


def captions():
    groups = T["captions"]  # [{start,end,html}]
    css = """
#root{position:absolute;inset:0;font-family:'Poppins',sans-serif}
.cap{position:absolute;left:0;top:1440px;width:1080px;text-align:center;opacity:0}
.cap .ln{display:inline;background:#fff;color:#28233A;font:700 62px/1.42 'Poppins',sans-serif;padding:6px 26px;border-radius:26px;
  -webkit-box-decoration-break:clone;box-decoration-break:clone;box-shadow:0 8px 22px rgba(30,20,50,.28)}
.cap .box{display:inline-block;max-width:880px}
.cap mark{background:#FFD23F;color:#28233A;border-radius:12px;padding:0 6px}
"""
    html, js = [], []
    for i, g in enumerate(groups):
        html.append(f'<div id="cap{i}" class="cap"><div id="cap{i}-in" class="box"><span class="ln">{g["html"]}</span></div></div>')
        s, e = g["start"], g["end"]
        js.append(f'tl.set("#cap{i}",{{opacity:1,visibility:"visible"}},{s:.3f});')
        js.append(f'tl.fromTo("#cap{i}-in",{{scale:.86}},{{scale:1,duration:.12,ease:"power2.out"}},{s:.3f});')
        js.append(f'tl.set("#cap{i}",{{opacity:0,visibility:"hidden"}},{e:.3f});')
    out = f'''<template>
  <style>{css}</style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}" data-layout-allow-caption-zone data-layout-allow-overlap>
    {''.join(html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + l for l in js)}
    tl.set({{}},{{}},{TOTAL:.3f});
    window.__timelines["captions"] = tl;
  </script>
</template>
'''
    open(os.path.join(HERE, "compositions", "captions.html"), "w").write(out)


def index():
    hosts = []
    for i, (k, s, e) in enumerate(zip(ORDER, starts, ends)):
        dur = (e - s) + (0.22 if k != "s17" else 0)
        hosts.append(f'''      <div id="{k}" data-composition-id="{k}" data-composition-src="compositions/{k}.html" data-start="{s:.3f}" data-duration="{dur:.3f}"
        data-track-index="{1 + i % 2}" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:{2 + i}"></div>''')
    html = f'''<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: {MINT}; }}
      #root {{ width: 100%; height: 100%; position: relative; font-family: 'Inter', sans-serif; }}
      #label {{ position: absolute; left: 0; top: 100px; width: 1080px; text-align: center; z-index: 50; }}
      #label span {{ display: inline-block; background: #fff; color: {INK}; font: 900 40px/80px 'Inter', sans-serif; padding: 0 40px; border-radius: 40px;
        box-shadow: 0 6px 0 rgba(0,0,0,.12); letter-spacing: .02em; }}
      #label b {{ color: {CORAL}; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920">
{chr(10).join(hosts)}
      <div id="label" class="clip" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="4"><span><b>CASE STUDY:</b> Maths Teacher</span></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL:.3f}"
        data-track-index="5" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:60"></div>
      <audio id="mix" class="clip" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="6" data-volume="1" src="assets/mix.wav"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.set({{}}, {{}}, {TOTAL:.3f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    open(os.path.join(HERE, "index.html"), "w").write(html)


if __name__ == "__main__":
    events = []
    for k, s0, b in zip(ORDER, starts, BUILDERS):
        sc = b()
        sc.write()
        if k != "s1":
            events.append(("whoosh", round(s0, 3)))
        events += [(kind, round(s0 + t, 3)) for kind, t in sc.sfx if 0 <= t < sc.dur - 0.3]
    events += [(k, A[a] + d) for k, a, d in EXTRA_FX]
    json.dump(sorted(events, key=lambda e: e[1]), open(os.path.join(HERE, "tools", "sfx.json"), "w"), indent=0)
    captions()
    index()
    print("built", len(BUILDERS), "scenes, total", TOTAL)
