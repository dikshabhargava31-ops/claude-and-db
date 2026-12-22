"""Generates the scenes of the sheet-guide video.

Every scene redraws the same mock of the IPA Telecalling Tracker so the
sheet looks continuous across cuts; only the caption band changes.
Run: python3 build.py  (writes compositions/*.html and index.html)
"""
import copy
import html
import json

W, H = 1920, 1080
SX, SY = 100, 300            # sheet window, top-left in the frame
SW, SH = 1720, 700
TITLE_H, BANNER_H, HEAD_H, ROW_H, TAB_H = 50, 46, 56, 64, 50
COLS = [
    ("rem", "Reminder", 200), ("stu", "Student", 190), ("cls", "Class", 70),
    ("sch", "School", 140), ("ph", "Phone 1", 170), ("st", "Status", 160),
    ("c1", "Call 1 Notes", 310), ("c2", "Call 2 Notes", 230),
    ("dt", "Next Call Date", 130), ("tm", "Next Call Time", 120),
]
ENTRY = {"st", "c1", "c2", "dt", "tm"}
COLX = {}
_x = 0
for k, _, w in COLS:
    COLX[k] = (_x, w)
    _x += w

REM = {  # reminder state -> (row colour, text colour, bold)
    "New – call today": ("#D9EAFF", "#1F2937", False),
    "No next call set": ("#FFF2CC", "#1F2937", False),
    "Upcoming": (None, "#1F2937", False),
    "Call now": ("#CC0000", "#FFFFFF", True),
    "Overdue": ("#F5CCCC", "#1F2937", False),
    "Due today": ("#FBE4CD", "#1F2937", False),
}

# Illustrative students only (no real leads in a shareable video).
ROWS0 = [
    dict(stu="Riya Sharma", cls="9th", sch="Sophia", ph="98290 11223", st="New"),
    dict(stu="Aarav Mathur", cls="10th", sch="MPS", ph="94141 55678", st="Demo Booked"),
    dict(stu="Kavya Jain", cls="8th", sch="MAPS", ph="76650 33412", st="New"),
    dict(stu="Ishaan Gupta", cls="10th", sch="St. Anselm's", ph="98281 77890", st="Follow Up"),
    dict(stu="Meera Rathore", cls="9th", sch="KV-1", ph="80030 44521", st="New"),
    dict(stu="Dev Chouhan", cls="8th", sch="Aryaan", ph="93520 66104", st="New"),
]
for r in ROWS0:
    r.update(rem="New – call today", c1="", c2="", dt="", tm="")

STAGES = ["New", "Contacted", "Interested", "Demo Booked", "Demo Done",
          "Trial", "Follow Up", "Admission Done", "Lost"]


def row_top(i):
    return TITLE_H + BANNER_H + HEAD_H + ROW_H * i


def cell_center(i, col):
    x, w = COLX[col]
    return SX + x + w / 2, SY + row_top(i) + ROW_H / 2


def cell_left(i, col):
    x, w = COLX[col]
    return SX + x + 14, SY + row_top(i) + ROW_H / 2


SFX = []  # (abs_time, kind)

BASE_CSS = """
#root { position:absolute; inset:0; background:#EEF1F5; font-family:Inter, sans-serif; color:#1F2937; overflow:hidden; }
.cap { position:absolute; left:100px; top:66px; width:1500px; z-index:35; }
.cap .k { font-size:26px; font-weight:700; letter-spacing:.12em; color:#15803D; text-transform:uppercase; }
.cap .h { font-size:64px; font-weight:800; letter-spacing:-.02em; margin-top:10px; line-height:1.05; }
.cap .s { font-size:34px; font-weight:500; color:#4B5563; margin-top:14px; }
.sheet { position:absolute; left:100px; top:300px; width:1720px; height:700px; background:#fff; border-radius:14px; box-shadow:0 18px 50px rgba(15,23,42,.14); overflow:hidden; }
.tbar { position:absolute; left:0; top:0; width:1720px; height:50px; background:#F8FAFC; border-bottom:1px solid #E2E8F0; display:flex; align-items:center; padding-left:20px; font-size:22px; font-weight:600; color:#334155; }
.tbar i { width:24px; height:30px; background:#16A34A; border-radius:4px; margin-right:14px; display:block; }
.banner { position:absolute; left:0; top:50px; width:1720px; height:46px; background:#D9EAFF; font-size:22px; font-weight:700; display:flex; align-items:center; padding-left:20px; }
.hd { position:absolute; top:96px; height:56px; background:#424242; color:#fff; font-size:19px; font-weight:700; display:flex; align-items:center; padding-left:14px; border-right:1px solid #5b5b5b; }
.hd.g { background:#228C4D; }
.rw { position:absolute; left:0; width:1720px; height:64px; }
.rw .base { position:absolute; inset:0; background:#fff; border-bottom:1px solid #E5E7EB; }
.rw .gr { position:absolute; top:0; height:63px; background:#F2FFF2; }
.rw .ov { position:absolute; inset:0 0 1px 0; opacity:0; }
.cl { position:absolute; top:0; height:64px; display:flex; align-items:center; padding:0 14px; font-size:21px; line-height:1.15; border-right:1px solid #EEF0F2; overflow:hidden; }
.ly { position:absolute; left:14px; right:10px; top:0; bottom:0; display:flex; align-items:center; }
.grid { position:absolute; left:0; width:1720px; height:64px; border-bottom:1px solid #F1F2F4; }
.tabs { position:absolute; left:0; bottom:0; width:1720px; height:50px; background:#F1F3F4; border-top:1px solid #DADCE0; display:flex; align-items:flex-end; padding-left:20px; gap:6px; }
.tab { height:40px; padding:0 22px; display:flex; align-items:center; font-size:20px; color:#3C4043; border-radius:8px 8px 0 0; position:relative; }
.tab .on { position:absolute; inset:0; background:#fff; border-radius:8px 8px 0 0; border-bottom:4px solid #16A34A; opacity:0; }
.tab span { position:relative; }
.cur { position:absolute; left:0; top:0; width:40px; height:40px; z-index:50; }
.rip { position:absolute; left:0; top:0; width:60px; height:60px; margin:-30px 0 0 -30px; border-radius:50%; border:4px solid #16A34A; opacity:0; z-index:49; }
.pop { position:absolute; background:#fff; border-radius:10px; box-shadow:0 14px 40px rgba(15,23,42,.25); z-index:40; opacity:0; }
.chip { position:absolute; display:flex; align-items:center; gap:14px; font-size:26px; font-weight:600; opacity:0; }
.chip b { display:block; padding:8px 18px; border-radius:8px; font-size:24px; }
"""

CURSOR_SVG = ('<svg viewBox="0 0 24 24" width="40" height="40"><path d="M3 2 L3 20 L8 15.5 L11.5 22.5 L14.5 21 L11 14 L18 14 Z" '
              'fill="#111827" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>')


class Scene:
    def __init__(self, sid, start, dur, rows, banner=("No timed calls left for today.", "#D9EAFF", "#1F2937"),
                 sheet=True, tab_on=True, row_order=None):
        self.id, self.start, self.dur = sid, start, dur
        self.rows = copy.deepcopy(rows)
        self.sheet, self.tab_on = sheet, tab_on
        self.banner = banner
        self.markup, self.js, self.extra = [], [], []
        self.layers = {}   # (row,col) -> current layer id
        self.n = 0
        self.cx, self.cy = 960, 800
        self.row_order = row_order
        for i in range(len(self.rows)):
            for k, _, _ in COLS:
                self.layers[(i, k)] = f"{sid}-r{i}{k}0"
        self.pending = []

    def uid(self, s):
        self.n += 1
        return f"{self.id}-{s}{self.n}"

    # ---------- markup ----------
    def build_sheet(self):
        p = self.id
        m = [f'<div class="sheet" id="{p}-sheet">',
             '<div class="tbar"><i></i>IPA Telecalling Tracker</div>',
             f'<div class="banner" id="{p}-ban" style="background:{self.banner[1]};color:{self.banner[2]}">'
             f'<span id="{p}-bant">{html.escape(self.banner[0])}</span>'
             f'<span id="{p}-bann" style="position:absolute;left:20px;opacity:0">{html.escape(getattr(self, "banner_alt", ""))}</span></div>']
        for k, label, w in COLS:
            x, _ = COLX[k]
            g = " g" if k in ENTRY else ""
            fid = f' id="{p}-hd-{k}"' if k == "rem" else ""
            m.append(f'<div class="hd{g}"{fid} style="left:{x}px;width:{w}px">{label}'
                     + (f'<span id="{p}-farrow" style="margin-left:auto;margin-right:12px;font-size:16px;opacity:.9">▼</span>' if k == "rem" else "")
                     + '</div>')
        for i in range(len(self.rows), 7):
            m.append(f'<div class="grid" style="top:{row_top(i)}px"></div>')
        for i, r in enumerate(self.rows):
            m.append(f'<div class="rw" id="{p}-rw{i}" style="top:{row_top(i)}px;color:{"#FFFFFF" if r["rem"]=="Call now" else "#1F2937"}">')
            m.append('<div class="base"></div>')
            for k in ENTRY:
                x, w = COLX[k]
                m.append(f'<div class="gr" style="left:{x}px;width:{w}px"></div>')
            col, txt, bold = REM[r["rem"]]
            m.append(f'<div class="ov" id="{p}-ov{i}" style="background:{col or "#fff"};opacity:{1 if col else 0}"></div>')
            for k, _, w in COLS:
                x, _ = COLX[k]
                lid = f"{p}-r{i}{k}0"
                val = r[k]
                style = ""
                if k == "rem":
                    style = f"color:{txt};font-weight:{800 if bold else 700}"
                if k == "stu":
                    style = "font-weight:600"
                m.append(f'<div class="cl" style="left:{x}px;width:{w}px">'
                         f'<div class="ly" id="{lid}" style="{style}">{html.escape(val)}</div>'
                         f'<!--{p}-slot-{i}-{k}--></div>')
            m.append('</div>')
        tabs = ["Start Here", "Shetal", "Muskan", "Krishna", "Leads", "Pipeline"]
        m.append('<div class="tabs">')
        for t in tabs:
            on = (t == "Shetal")
            m.append(f'<div class="tab" id="{p}-tab-{t.split()[0]}"><div class="on" id="{p}-ton-{t.split()[0]}" '
                     f'style="opacity:{1 if (on and self.tab_on) else 0}"></div><span>{t}</span></div>')
        m.append('</div></div>')
        return "\n".join(m)

    def caption(self, t, k, h, s, out=None):
        cid = self.uid("cap")
        self.markup.append(f'<div class="cap" id="{cid}" style="opacity:0">'
                           + (f'<div class="k">{html.escape(k)}</div>' if k else "")
                           + f'<div class="h">{html.escape(h)}</div>'
                           + (f'<div class="s">{html.escape(s)}</div>' if s else "") + '</div>')
        self.js.append(f'tl.fromTo("#{cid}",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{t});')
        if out is not None:
            self.js.append(f'tl.to("#{cid}",{{opacity:0,y:-16,duration:0.35,ease:"power2.in"}},{out});')
        return cid

    # ---------- cursor ----------
    def cursor(self, t0=0, x=None, y=None, show=True):
        self.has_cursor = True
        self.cx, self.cy = x or self.cx, y or self.cy
        self.extra.append(f'<div class="cur" id="{self.id}-cur">{CURSOR_SVG}</div>'
                          f'<div class="rip" id="{self.id}-rip"></div>')
        self.js.append(f'tl.set("#{self.id}-cur",{{x:{self.cx},y:{self.cy},opacity:{1 if show else 0}}},0);')
        self.js.append(f'tl.set("#{self.id}-rip",{{opacity:0,scale:0.3}},0);')
        if not show:
            self.js.append(f'tl.to("#{self.id}-cur",{{opacity:1,duration:0.3}},{t0});')

    def move(self, t, x, y, d=0.7):
        self.js.append(f'tl.to("#{self.id}-cur",{{x:{x},y:{y},duration:{d},ease:"power2.inOut"}},{t});')
        self.cx, self.cy = x, y

    def click(self, t, d=0.45):
        r = f"#{self.id}-rip"
        self.js.append(f'tl.fromTo("{r}",{{x:{self.cx+4},y:{self.cy+4},scale:0.3,opacity:0.9}},{{scale:1.2,opacity:0,duration:{d},ease:"power2.out"}},{t});')
        self.js.append(f'tl.fromTo("#{self.id}-cur",{{scale:1}},{{scale:0.85,duration:0.08,yoyo:true,repeat:1}},{t});')
        SFX.append((self.start + t, "click"))

    def go_click(self, t, i, col, d=0.7, dx=0):
        x, y = cell_center(i, col)
        self.move(t, x - 20 + dx, y - 6, d)
        self.click(t + d + 0.05)
        return t + d + 0.05

    # ---------- cell content ----------
    def _new_layer(self, i, k, inner, style=""):
        lid = self.uid(f"r{i}{k}")
        slot = f"<!--{self.id}-slot-{i}-{k}-->"
        self.pending.append((slot, f'<div class="ly" id="{lid}" style="opacity:0;{style}">{inner}</div>'))
        return lid

    def type_text(self, t, i, k, text, cps=16):
        chars = "".join(f'<span class="{self.id}-ch{self.n+1}" style="opacity:0">{html.escape(c)}</span>' for c in text)
        old = self.layers[(i, k)]
        lid = self._new_layer(i, k, f'<span style="display:block">{chars}</span>')
        cls = f"{self.id}-ch{self.n}"
        self.js.append(f'tl.set("#{old}",{{opacity:0}},{t});tl.set("#{lid}",{{opacity:1}},{t});')
        dur = len(text) / cps
        self.js.append(f'tl.fromTo(".{cls}",{{opacity:0}},{{opacity:1,duration:0.01,stagger:{1/cps:.4f}}},{t});')
        self.layers[(i, k)] = lid
        # typing sound: loop the 1.5 s file across the typing
        tt = 0
        while tt < dur - 0.2:
            SFX.append((self.start + t + tt, "typing"))
            tt += 1.0
        return t + dur

    def set_text(self, t, i, k, text, style=""):
        old = self.layers[(i, k)]
        lid = self._new_layer(i, k, html.escape(text), style)
        self.js.append(f'tl.to("#{old}",{{opacity:0,duration:0.2}},{t});tl.to("#{lid}",{{opacity:1,duration:0.25}},{t});')
        self.layers[(i, k)] = lid

    def reminder(self, t, i, state, sound=False):
        col, txt, bold = REM[state]
        self.set_text(t, i, "rem", state, f"color:{txt};font-weight:{800 if bold else 700}")
        if col:
            self.js.append(f'tl.to("#{self.id}-ov{i}",{{backgroundColor:"{col}",opacity:1,duration:0.4}},{t});')
        else:
            self.js.append(f'tl.to("#{self.id}-ov{i}",{{opacity:0,duration:0.4}},{t});')
        self.js.append(f'tl.to("#{self.id}-rw{i}",{{color:"{txt}",duration:0.3}},{t});')
        if sound:
            SFX.append((self.start + t, "pop"))

    # ---------- output ----------
    def write(self):
        self.pending = getattr(self, "pending", [])
        body = self.build_sheet() if self.sheet else ""
        for slot, layer in self.pending:
            body = body.replace(slot, layer + slot)
        doc = f"""<template>
  <style>{BASE_CSS}
{getattr(self, 'css', '')}
  </style>
  <div id="root" data-composition-id="{self.id}" data-width="{W}" data-height="{H}">
{chr(10).join(self.markup)}
{body}
{chr(10).join(self.extra)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + j for j in self.js)}
    tl.set({{}},{{}},{self.dur - 0.01});
    window.__timelines["{self.id}"] = tl;
  </script>
</template>
"""
        open(f"compositions/{self.id}.html", "w").write(doc)


def apply(rows, i, **kw):
    rows[i].update(kw)


scenes = []
rows = copy.deepcopy(ROWS0)

# ---------- S1 intro (0-6) ----------
s = Scene("intro", 0, 6, rows, sheet=False)
s.pending = []
s.css = """
.ti { position:absolute; left:160px; top:300px; width:1600px; }
.ti .a { font-size:30px; font-weight:700; letter-spacing:.14em; color:#15803D; text-transform:uppercase; }
.ti .b { font-size:96px; font-weight:800; letter-spacing:-.03em; line-height:1.02; margin-top:16px; }
.st3 { position:absolute; top:640px; height:110px; width:500px; border-radius:16px; background:#fff; box-shadow:0 12px 36px rgba(15,23,42,.10); display:flex; align-items:center; gap:22px; padding-left:28px; font-size:36px; font-weight:700; opacity:0; }
.st3 em { font-style:normal; width:58px; height:58px; border-radius:50%; background:#16A34A; color:#fff; display:flex; align-items:center; justify-content:center; font-size:30px; }
"""
s.markup.append('<div class="ti"><div class="a" id="intro-a">IPA Telecalling Tracker</div>'
                '<div class="b" id="intro-b">After every call,<br>do just 3 things.</div></div>')
for n, (lab, x) in enumerate([("Write notes", 160), ("Set next call", 710), ("Change status", 1260)]):
    s.markup.append(f'<div class="st3" id="intro-s{n}" style="left:{x}px"><em>{n+1}</em>{lab}</div>')
s.js += ['tl.fromTo("#intro-a",{opacity:1,y:0},{opacity:1,y:-6,duration:1.5,ease:"power2.out"},0);']
for n in range(3):
    t = 1.9 + n * 0.55
    s.js.append(f'tl.fromTo("#intro-s{n}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.5,ease:"back.out(1.6)"}},{t});')
    SFX.append((t, "pop"))
s.js.append('tl.to("#intro-b",{scale:1.02,duration:4,ease:"none",transformOrigin:"0% 50%"},1.0);')
scenes.append(s)

# ---------- S2 open your tab (6-15) ----------
s = Scene("tabs", 6, 9, rows, tab_on=False)
s.pending = []
SFX.append((6 - 0.13, "whoosh"))
s.js.append('tl.fromTo("#tabs-sheet",{opacity:0,y:60},{opacity:1,y:0,duration:0.7,ease:"power3.out"},0);')
s.caption(0.3, "Start", "Open your own tab", "Shetal, Muskan or Krishna: only your leads are there.", out=4.4)
s.cursor(0.6, 1300, 900, show=False)
tabx = SX + 20 + 150 + 60      # approx centre of "Shetal" tab
s.move(1.2, tabx, SY + SH - 30, 1.0)
s.click(2.25)
s.js.append('tl.to("#tabs-ton-Shetal",{opacity:1,duration:0.25},2.3);')
s.caption(4.8, "Your list", "Every student has one row", "Name, class, school, phone. Rows never move.")
for i in range(6):
    s.js.append(f'tl.fromTo("#tabs-rw{i}",{{x:0}},{{x:10,duration:0.18,yoyo:true,repeat:1,ease:"power1.inOut"}},{5.4 + i*0.22});')
s.move(5.6, *cell_center(0, "stu"), 1.2)
s.move(7.0, *cell_center(0, "sch"), 0.9)
scenes.append(s)

# ---------- S3 notes (15-31) ----------
s = Scene("notes", 15, 16, rows)
s.pending = []
s.cursor(0, *cell_center(0, "sch"))
s.caption(0.2, "Step 1 of 3", "After the call, write what happened", "Type it in the next empty Call Notes box.", out=8.6)
t = s.go_click(1.0, 0, "c1", 0.9, dx=-120)
s.js.append(f'tl.to("#notes-cur",{{opacity:0,duration:0.2}},{t+0.3});')
t = s.type_text(t + 0.4, 0, "c1", "Mother picked up. Interested, call after 25th.", cps=14)
apply(rows, 0, c1="Mother picked up. Interested, call after 25th.")
s.reminder(t + 0.3, 0, "No next call set")
apply(rows, 0, rem="No next call set")
s.js.append(f'tl.to("#notes-cur",{{opacity:1,duration:0.2}},{t+0.5});')
s.caption(9.0, "No answer?", "Nobody picked up? Just write DNP.", "", out=12.1)
t = s.go_click(9.4, 1, "c1", 0.8, dx=-120)
t = s.type_text(t + 0.3, 1, "c1", "DNP", cps=6)
apply(rows, 1, c1="DNP")
s.reminder(t + 0.2, 1, "No next call set")
apply(rows, 1, rem="No next call set")
s.caption(12.4, "Next call?", "Use the next box: Call 2, Call 3…", "Old notes stay, so the whole story is on one row.")
t = s.go_click(12.7, 1, "c2", 0.7, dx=-70)
t = s.type_text(t + 0.3, 1, "c2", "Father busy, call 5 pm", cps=12)
apply(rows, 1, c2="Father busy, call 5 pm")
scenes.append(s)

# ---------- S4 next call date (31-41) ----------
s = Scene("date", 31, 10, rows)
s.pending = []
s.cursor(0, *cell_center(1, "c2"))
s.caption(0.2, "Step 2 of 3", "Set the next call", "Double-click Next Call Date, pick the day. Add a time if you want.")
dx, dy = cell_center(0, "dt")
x0, y0 = cell_center(0, "dt")
s.move(0.9, x0 - 20, y0 - 6, 0.9)
s.click(1.85, 0.15)
t2 = 2.03
s.click(t2, 0.3)
# calendar popup
calx, caly = SX + SW - 330, SY + row_top(1) + 6
cal = [f'<div class="pop" data-layout-allow-occlusion data-layout-allow-overlap id="date-cal" style="left:{calx}px;top:{caly}px;width:310px;height:300px;padding:16px">',
       '<div style="font-size:20px;font-weight:700;margin-bottom:10px">December 2026</div>',
       '<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px;font-size:17px;text-align:center;color:#64748B">'
       + "".join(f"<div>{d}</div>" for d in "SMTWTFS") + "</div>",
       '<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px;font-size:18px;text-align:center;margin-top:6px">']
days = [""] * 2 + [str(d) for d in range(1, 32)]
for d in days:
    hl = ' id="date-d26" style="border-radius:50%;"' if d == "26" else ""
    cal.append(f"<div{hl}>{d}</div>")
cal.append("</div></div>")
s.extra.append("".join(cal))
s.js.append(f'tl.fromTo("#date-cal",{{opacity:0,scale:0.92}},{{opacity:1,scale:1,duration:0.25,transformOrigin:"100% 0%"}},{t2+0.1});')
# day 26 is row 4, col 5 (0-based) of the day grid
d26x = calx + 16 + (278 / 7) * (5 + 0.5)
d26y = caly + 16 + 30 + 26 + 6 + 30 * 4 + 12
s.move(t2 + 0.5, d26x - 8, d26y - 6, 0.8)
s.js.append(f'tl.to("#date-d26",{{backgroundColor:"#16A34A",color:"#fff",duration:0.15}},{t2+1.3});')
s.click(t2 + 1.35)
s.js.append(f'tl.to("#date-cal",{{opacity:0,duration:0.2}},{t2+1.6});')
s.set_text(t2 + 1.6, 0, "dt", "26-Dec-26")
apply(rows, 0, dt="26-Dec-26")
t = s.go_click(t2 + 2.3, 0, "tm", 0.6)
t = s.type_text(t + 0.3, 0, "tm", "5:00 pm", cps=8)
apply(rows, 0, tm="5:00 pm")
s.reminder(t + 0.3, 0, "Upcoming")
apply(rows, 0, rem="Upcoming")
s.js.append(f'tl.fromTo("#date-rw0",{{x:0}},{{x:8,duration:0.2,yoyo:true,repeat:1}},{t+0.5});')
s.move(t + 0.9, *cell_center(0, "tm"), 0.1)
s.move(t + 1.2, cell_center(0, "st")[0]+40, cell_center(0, "st")[1]+30, 2.2)
scenes.append(s)

# ---------- S5 status (41-49) ----------
s = Scene("status", 41, 8, rows)
s.pending = []
s.cursor(0, *cell_center(0, "tm"))
s.caption(0.2, "Step 3 of 3", "Stage changed? Change Status", "Pick it from the dropdown.")
t = s.go_click(0.9, 0, "st", 0.9)
ddx, ddy = SX + COLX["st"][0], SY + row_top(1)
dd = [f'<div class="pop" data-layout-allow-occlusion data-layout-allow-overlap id="status-dd" style="left:{ddx}px;top:{ddy}px;width:220px;padding:6px 0">']
for n, stg in enumerate(STAGES):
    dd.append(f'<div id="status-o{n}" style="height:40px;display:flex;align-items:center;padding-left:18px;font-size:20px">{stg}</div>')
dd.append("</div>")
s.extra.append("".join(dd))
s.js.append(f'tl.fromTo("#status-dd",{{opacity:0,y:-10}},{{opacity:1,y:0,duration:0.25}},{t+0.1});')
ox, oy = ddx + 90, ddy + 6 + 40 * 2 + 20
s.move(t + 0.6, ox, oy - 6, 0.8)
s.js.append(f'tl.to("#status-o2",{{backgroundColor:"#DCFCE7",duration:0.15}},{t+1.35});')
s.click(t + 1.5)
s.js.append(f'tl.to("#status-dd",{{opacity:0,duration:0.2}},{t+1.75});')
s.set_text(t + 1.75, 0, "st", "Interested", "font-weight:700")
apply(rows, 0, st="Interested")
s.move(t + 2.4, *cell_center(2, "c1"), 1.2)
scenes.append(s)

# ---------- S6 reminders (49-64) ----------
s = Scene("remind", 49, 15, rows)
s.pending = []
s.banner_alt = "CALL NOW: Riya Sharma 98290 11223 (5:00 pm)     |     1 overdue"
s.css = """
.clock { position:absolute; right:100px; top:96px; background:#111827; color:#fff; border-radius:14px; padding:16px 26px; font-size:34px; font-weight:700; opacity:0; }
"""
s.cursor(0, *cell_center(2, "c1"))
s.js.append('tl.to("#remind-cur",{opacity:0,duration:0.3},0.2);')
s.caption(0.2, "Reminders", "The sheet reminds you", "Next day, when Riya's time comes…", out=3.6)
s.markup.append('<div class="clock" id="remind-clk"><span id="remind-c1">26 Dec · 4:59 pm</span>'
                '<span id="remind-c2" style="position:absolute;left:26px;top:16px;opacity:0">26 Dec · 5:00 pm</span></div>')
s.js.append('tl.fromTo("#remind-clk",{opacity:0,y:-10},{opacity:1,y:0,duration:0.4},0.6);')
# other rows get their own dates (next day)
s.set_text(1.0, 1, "dt", "25-Dec-26")
s.reminder(1.0, 1, "Overdue")
s.set_text(1.0, 3, "dt", "26-Dec-26")
s.set_text(1.0, 3, "tm", "7:30 pm")
s.reminder(1.0, 3, "Due today")
s.js.append('tl.to("#remind-c1",{opacity:0,duration:0.15},3.0);tl.to("#remind-c2",{opacity:1,duration:0.15},3.0);')
s.reminder(3.2, 0, "Call now", sound=True)
s.js.append('tl.to("#remind-ban",{backgroundColor:"#CC0000",color:"#FFFFFF",duration:0.3},3.2);')
s.js.append('tl.to("#remind-bant",{opacity:0,duration:0.15},3.2);')
s.js.append('tl.to("#remind-bann",{opacity:1,duration:0.25},3.35);')
s.js.append('tl.fromTo("#remind-rw0",{scale:1},{scale:1.012,duration:0.3,yoyo:true,repeat:15,transformOrigin:"50% 50%"},3.4);')
s.caption(4.0, "Call now", "Red row + red bar = call now", "Name and phone are right there in the bar.", out=8.4)
s.caption(8.8, "Colours", "What the colours mean", "")
chips = [("Call now", "#CC0000", "#fff", "time has come"), ("Overdue", "#F5CCCC", "#1F2937", "missed, call first"),
         ("Due today", "#FBE4CD", "#1F2937", "later today"), ("New – call today", "#D9EAFF", "#1F2937", "today's 50 new leads"),
         ("No next call set", "#FFF2CC", "#1F2937", "add a date")]
chip_pos = [(100, 1016), (520, 1016), (960, 1016), (1350, 1016)]
s.css += """
.leg { position:absolute; left:0; top:0; width:1920px; height:1080px; background:rgba(238,241,245,.94); opacity:0; z-index:30; }
.lg { position:absolute; left:300px; width:1320px; height:84px; display:flex; align-items:center; gap:30px; font-size:34px; font-weight:600; opacity:0; z-index:31; }
.lg b { width:340px; height:64px; border-radius:10px; display:flex; align-items:center; padding-left:22px; font-size:28px; }
"""
s.markup.append('<div class="leg" data-layout-allow-occlusion data-layout-allow-overlap id="remind-leg"></div>')
s.js.append('tl.to("#remind-leg",{opacity:1,duration:0.35},8.9);')
for n, (lab, bg, fg, note) in enumerate(chips):
    y = 330 + n * 104
    s.markup.append(f'<div class="lg" data-layout-allow-overlap data-layout-allow-occlusion id="remind-lg{n}" style="top:{y}px"><b style="background:{bg};color:{fg}">{lab}</b>{note}</div>')
    s.js.append(f'tl.fromTo("#remind-lg{n}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.4,ease:"power3.out"}},{9.3 + n*0.75});')
apply(rows, 0, rem="Call now"); apply(rows, 1, dt="25-Dec-26", rem="Overdue")
apply(rows, 3, dt="26-Dec-26", tm="7:30 pm", rem="Due today")
scenes.append(s)

# ---------- S7 filter (64-73) ----------
s = Scene("filter", 64, 9, rows,
          banner=("CALL NOW: Riya Sharma 98290 11223 (5:00 pm)   |   1 overdue", "#CC0000", "#FFFFFF"))
s.pending = []
SFX.append((64 - 0.13, "whoosh"))
s.cursor(0, 1300, 900)
s.caption(0.2, "Tip", "See only today's calls", "Filter arrow on Reminder: tick Call now, Overdue, Due today.", out=5.3)
fx, fy = SX + COLX["rem"][0] + 180, SY + TITLE_H + BANNER_H + HEAD_H / 2
s.move(0.6, fx - 14, fy - 8, 1.0)
s.click(1.65)
fp = [f'<div class="pop" data-layout-allow-occlusion data-layout-allow-overlap id="filter-pop" style="left:{SX+10}px;top:{SY+TITLE_H+BANNER_H+HEAD_H+4}px;width:340px;padding:14px 0">']
opts = ["Call now", "Overdue", "Due today", "New – call today", "No next call set", "Upcoming"]
for n, o in enumerate(opts):
    fp.append(f'<div style="height:46px;display:flex;align-items:center;gap:14px;padding-left:20px;font-size:21px">'
              f'<span id="filter-cb{n}" style="width:24px;height:24px;border:2px solid #64748B;border-radius:4px;display:flex;align-items:center;justify-content:center;color:#fff;font-size:18px">✓</span>{o}</div>')
fp.append('<div id="filter-ok" style="margin:10px 20px 0 auto;width:90px;height:42px;border-radius:8px;background:#16A34A;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center;font-size:20px">OK</div></div>')
s.extra.append("".join(fp))
s.js.append('tl.fromTo("#filter-pop",{opacity:0,y:-8},{opacity:1,y:0,duration:0.25},1.75);')
s.js.append('tl.set("[id^=filter-cb]",{backgroundColor:"#16A34A",borderColor:"#16A34A"},0);')
# untick the last three
popy = SY + TITLE_H + BANNER_H + HEAD_H + 4 + 14
for n in (3, 4, 5):
    bx, by = SX + 10 + 32, popy + 46 * n + 23
    tt = 2.3 + (n - 3) * 0.55
    s.move(tt, bx - 6, by - 8, 0.4)
    s.js.append(f'tl.to("#filter-cb{n}",{{backgroundColor:"#fff",borderColor:"#64748B",duration:0.1}},{tt+0.45});')
    s.click(tt + 0.45)
okx, oky = SX + 10 + 340 - 20 - 45, popy + 46 * 6 + 10 + 21
s.move(4.2, okx - 6, oky - 8, 0.5)
s.click(4.75)
s.js.append('tl.to("#filter-pop",{opacity:0,duration:0.2},4.85);')
for i in (2, 4, 5):
    s.js.append(f'tl.to("#filter-rw{i}",{{opacity:0,duration:0.3}},4.95);')
s.js.append(f'tl.to("#filter-rw3",{{y:{-ROW_H},duration:0.45,ease:"power2.inOut"}},5.2);')
s.move(5.5, 1500, 960, 1.0)
s.caption(5.6, "Done", "Only today's calls are left", "Untick the filter to see everyone again.")
scenes.append(s)

# ---------- S8 outro (73-79) ----------
s = Scene("outro", 73, 6, rows, sheet=False)
s.pending = []
SFX.append((73 - 0.13, "whoosh"))
s.css = """
.oh { position:absolute; left:160px; top:230px; font-size:84px; font-weight:800; letter-spacing:-.03em; opacity:0; }
.ol { position:absolute; left:160px; width:1500px; height:112px; display:flex; align-items:center; gap:28px; font-size:48px; font-weight:700; opacity:0; }
.ol em { font-style:normal; width:76px; height:76px; border-radius:50%; background:#16A34A; color:#fff; display:flex; align-items:center; justify-content:center; font-size:38px; }
.ol small { font-size:32px; font-weight:500; color:#4B5563; }
.red { position:absolute; left:160px; top:820px; padding:18px 30px; border-radius:12px; background:#CC0000; color:#fff; font-size:40px; font-weight:800; opacity:0; }
"""
s.markup.append('<div class="oh" id="outro-h">After every call</div>')
for n, (a, b) in enumerate([("Write notes", "what happened, or DNP"), ("Set next call", "date, and time if needed"),
                            ("Change status", "only if the stage changed")]):
    s.markup.append(f'<div class="ol" id="outro-l{n}" style="top:{390 + n*130}px"><em>{n+1}</em>{a}<small>{b}</small></div>')
s.markup.append('<div class="red" id="outro-r">Red row = call now</div>')
s.js.append('tl.fromTo("#outro-h",{opacity:0,y:24},{opacity:1,y:0,duration:0.5,ease:"power3.out"},0.15);')
for n in range(3):
    s.js.append(f'tl.fromTo("#outro-l{n}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.45,ease:"power3.out"}},{0.7+n*0.5});')
s.js.append('tl.fromTo("#outro-r",{opacity:0,scale:0.9},{opacity:1,scale:1,duration:0.4,ease:"back.out(1.7)"},2.4);')
SFX.append((73 + 2.4, "pop"))
scenes.append(s)

TOTAL = 79
for sc in scenes:
    sc.write()

# ---------- index.html ----------
OFF = {"click": 0.04, "typing": 0.42, "whoosh": 0.13, "pop": 0.2}
LEN = {"click": 0.37, "typing": 1.54, "whoosh": 0.58, "pop": 1.5}
VOL = {"click": 0.9, "typing": 0.8, "whoosh": 0.55, "pop": 0.6}
hosts, auds = [], []
for n, sc in enumerate(scenes):
    hosts.append(f'      <div id="{sc.id}" class="clip" data-composition-id="{sc.id}" data-composition-src="compositions/{sc.id}.html" '
                 f'data-start="{sc.start}" data-duration="{sc.dur}" data-track-index="1" data-track-kind="graphics" '
                 f'data-width="{W}" data-height="{H}"></div>')
for n, (t, k) in enumerate(sorted(SFX)):
    st = max(0, round(t - OFF[k] + (0 if k == "whoosh" else 0.0), 3))
    if k == "whoosh":
        st = max(0, round(t, 3))
    auds.append(f'      <audio id="sfx{n}" class="clip" src="assets/sfx/{k}.mp3" data-start="{st}" data-duration="{LEN[k]}" '
                f'data-track-index="{2 + n % 3}" data-volume="{VOL[k]}"></audio>')
index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1920px; height:1080px; overflow:hidden; background:#EEF1F5; }}
      #bg {{ position:absolute; inset:0; background:#EEF1F5; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
      <div id="bg"></div>
{chr(10).join(hosts)}
{chr(10).join(auds)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("index.html", "w").write(index)
print("scenes", [ (s.id, s.start, s.dur) for s in scenes], "sfx", len(SFX))
