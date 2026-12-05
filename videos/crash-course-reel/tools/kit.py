"""Small helpers that write HyperFrames scene files in the house style.

A Scene collects markup and GSAP lines, then writes compositions/<id>.html.
All times are local to the scene (0 = the scene's start).
"""
import os

W, H = 1080, 1920
SLIDE = 0.22
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BASE_CSS = """
#root{position:absolute;inset:0;overflow:hidden;font-family:'Inter',sans-serif}
#root .abs{position:absolute}
#root .chip{position:absolute;left:0;width:1080px;text-align:center}
#root .chip span{display:inline-block;padding:18px 36px;border-radius:999px;font:900 54px/1.05 'Inter',sans-serif;
  letter-spacing:-.01em;box-shadow:0 8px 0 rgba(0,0,0,.18)}
#root .card{position:absolute;border-radius:34px;box-shadow:0 14px 0 rgba(0,0,0,.14),0 24px 50px rgba(0,0,0,.18)}
#root .bub{position:absolute;background:#fff;border-radius:34px;padding:22px 30px;font:800 40px/1.2 'Inter',sans-serif;color:#28233A;
  box-shadow:0 10px 0 rgba(0,0,0,.12);text-align:center}
#root .bub:after{content:'';position:absolute;bottom:-26px;left:var(--tail,60px);border:16px solid transparent;border-top:20px solid #fff;border-bottom:0}
#root .em{color:#E8553B}
#root .em2{color:#7A3CC8}
"""


class Scene:
    def __init__(self, sid, dur, bg, css="", enter=True, exit=True):
        self.id, self.dur, self.bg = sid, dur, bg
        self.css = css
        self.html = []
        self.js = []
        self.enter, self.exit = enter, exit
        self.n = 0
        self.sfx = []

    def fx(self, kind, t):
        self.sfx.append((kind, round(t, 3)))

    def uid(self, name):
        return f"{self.id}-{name}"

    def add(self, markup):
        self.html.append(markup)

    def tw(self, line):
        self.js.append(line)

    # ---- common motion -------------------------------------------------
    def pop(self, sel, t, *_a, **_k):
        self.fx('pop', t)
        return self._pop(sel, t, *_a, **_k)

    def _pop(self, sel, t, dur=0.3, frm=0.6):
        self.tw(f'tl.fromTo("{sel}",{{scale:{frm},opacity:0}},{{scale:1,opacity:1,duration:{dur},ease:"back.out(2.2)"}},{t:.3f});')

    def fade(self, sel, t, dur=0.25, to=1):
        self.tw(f'tl.to("{sel}",{{opacity:{to},duration:{dur},ease:"power2.out"}},{t:.3f});')

    def hide(self, sel, t, dur=0.2):
        self.tw(f'tl.to("{sel}",{{opacity:0,scale:.85,duration:{dur},ease:"power2.in"}},{t:.3f});')

    def stamp(self, sel, t):
        self.tw(f'tl.fromTo("{sel}",{{scale:1.8,opacity:0}},{{scale:1,opacity:1,duration:.18,ease:"power3.in"}},{t:.3f});')

    def slide_in(self, sel, t, *_a, **_k):
        self.fx('swish', t)
        return self._slide_in(sel, t, *_a, **_k)

    def _slide_in(self, sel, t, dx=700, dur=0.4):
        self.tw(f'tl.fromTo("{sel}",{{x:{dx},opacity:0}},{{x:0,opacity:1,duration:{dur},ease:"power3.out"}},{t:.3f});')

    def rise(self, sel, t, *_a, **_k):
        self.fx('pop', t)
        return self._rise(sel, t, *_a, **_k)

    def _rise(self, sel, t, dy=80, dur=0.35):
        self.tw(f'tl.fromTo("{sel}",{{y:{dy},opacity:0}},{{y:0,opacity:1,duration:{dur},ease:"back.out(1.6)"}},{t:.3f});')

    def drop(self, sel, t, *_a, **_k):
        self.fx('thud', t)
        return self._drop(sel, t, *_a, **_k)

    def _drop(self, sel, t, dy=-500, dur=0.35):
        self.tw(f'tl.fromTo("{sel}",{{y:{dy},opacity:0}},{{y:0,opacity:1,duration:{dur},ease:"bounce.out"}},{t:.3f});')

    def strike(self, sel, t):
        self.tw(f'tl.fromTo("{sel}",{{scaleX:0}},{{scaleX:1,duration:.22,ease:"power2.out"}},{t:.3f});')

    def mood(self, p, name, t, kind="mood", options=("smile", "sad", "flat")):
        for o in options:
            self.tw(f'tl.set("#{p}-{kind}-{o}",{{opacity:{1 if o == name else 0}}},{t:.3f});')

    def brows(self, p, name, t):
        for o in ("normal", "worry"):
            self.tw(f'tl.set("#{p}-brows-{o}",{{opacity:{1 if o == name else 0}}},{t:.3f});')

    def alive(self, p, phase=0.0, start=0.0, end=None, bob=6):
        """Breathing bob and blinks every ~3.6 s."""
        end = self.dur if end is None else end
        span = end - start
        cycles = max(1, int(span / 1.6))
        self.tw(f'tl.fromTo("#{p}-body",{{y:0}},{{y:-{bob},duration:.8,ease:"sine.inOut",yoyo:true,repeat:{cycles*2-1}}},{start + phase*0.4:.3f});')
        t = start + 0.9 + phase
        while t < end - 0.2:
            self.tw(f'tl.set("#{p}-lids",{{opacity:1}},{t:.3f}).set("#{p}-lids",{{opacity:0}},{t+0.12:.3f});')
            t += 3.6

    def lipsync(self, p, frames):
        """frames: list of (t, openness 0..1) at ~15 fps, local time."""
        for t, v in frames:
            self.tw(f'tl.set("#{p}-mopen",{{opacity:{1 if v > 0.18 else 0},scaleY:{0.4+0.8*v:.2f}}},{t:.3f});')
        if frames:
            self.tw(f'tl.set("#{p}-mopen",{{opacity:0}},{frames[-1][0]+0.07:.3f});')

    # ---- elements --------------------------------------------------------
    def chip(self, name, text, y, t, bg="#FFD23F", fg="#28233A", size=54, out=None, rot=0):
        i = self.uid(name)
        self.add(f'<div id="{i}" class="chip" style="top:{y}px"><span id="{i}-in" style="background:{bg};color:{fg};font-size:{size}px;transform:rotate({rot}deg)">{text}</span></div>')
        self.pop(f"#{i}-in", t)
        if out is not None:
            self.hide(f"#{i}-in", out)
        return i

    def write(self):
        dur = self.dur
        js = []
        if self.enter:
            js.append(f'tl.fromTo("#{self.id}-stage",{{x:{W}}},{{x:0,duration:{SLIDE},ease:"power2.out"}},0);')
        js += self.js
        if self.exit:
            js.append(f'tl.to("#{self.id}-stage",{{x:-{W},duration:{SLIDE},ease:"power2.in"}},{dur - SLIDE:.3f});')
        # a final no-op so the timeline spans the scene
        js.append(f'tl.set("#{self.id}-stage",{{}},{dur:.3f});')
        html = f'''<template>
  <style>{BASE_CSS}{self.css}</style>
  <div id="root" data-composition-id="{self.id}" data-width="{W}" data-height="{H}" data-layout-allow-overlap data-layout-allow-overflow>
    <div id="{self.id}-stage" class="abs" style="inset:0;background:{self.bg}">
      {''.join(self.html)}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + l for l in js)}
    window.__timelines["{self.id}"] = tl;
  </script>
</template>
'''
        os.makedirs(os.path.join(HERE, "compositions"), exist_ok=True)
        with open(os.path.join(HERE, "compositions", f"{self.id}.html"), "w") as f:
            f.write(html)
