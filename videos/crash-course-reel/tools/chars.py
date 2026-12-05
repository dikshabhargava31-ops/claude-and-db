"""Flat 2D characters as inline SVG.

Every character is drawn in a 300 x 560 box (head at the top, waist at the bottom),
with these named parts so scenes can animate them:
  <id>-body   the whole figure (breathing bob)
  <id>-lids   eyelids (blink: scaleY 0 -> 1 -> 0)
  <id>-mopen  open mouth (lip-sync / shock: opacity)
  <id>-mood-* alternative mouths/brows switched by opacity
"""

SKIN = {"teacher": "#E8B48F", "rohan": "#D9A07A", "priya": "#E6AE8A", "s1": "#D69B74",
        "s2": "#E3AC86", "s3": "#C98E68", "topper": "#DDA47E", "weak": "#D49A73"}


def _eyes(p, skin, y=150, dx=34, glasses=False):
    g = f'''
    <g id="{p}-eyes">
      <ellipse cx="{150-dx}" cy="{y}" rx="9" ry="11" fill="#1E1A2B"/>
      <ellipse cx="{150+dx}" cy="{y}" rx="9" ry="11" fill="#1E1A2B"/>
      <circle cx="{150-dx+3}" cy="{y-4}" r="3" fill="#fff"/>
      <circle cx="{150+dx+3}" cy="{y-4}" r="3" fill="#fff"/>
    </g>
    <g id="{p}-lids" opacity="0">
      <rect x="{150-dx-13}" y="{y-13}" width="26" height="26" rx="12" fill="{skin}"/>
      <rect x="{150+dx-13}" y="{y-13}" width="26" height="26" rx="12" fill="{skin}"/>
      <path d="M{150-dx-12} {y+10} q12 6 24 0 M{150+dx-12} {y+10} q12 6 24 0" stroke="#1E1A2B" stroke-width="3" fill="none"/>
    </g>'''
    if glasses:
        g += f'''<g fill="none" stroke="#2A2438" stroke-width="5">
        <rect x="{150-dx-22}" y="{y-18}" width="44" height="36" rx="10"/>
        <rect x="{150+dx-22}" y="{y-18}" width="44" height="36" rx="10"/>
        <path d="M{150-dx+22} {y-4} h{2*dx-44}"/></g>'''
    return g


def _mouths(p, y=200):
    # smile (default), sad, worried-line, shock/open (lip-sync)
    return f'''
    <path id="{p}-mood-smile" d="M126 {y} q24 22 48 0" stroke="#5A2230" stroke-width="6" fill="none" stroke-linecap="round"/>
    <path id="{p}-mood-sad" d="M128 {y+12} q22 -16 44 0" stroke="#5A2230" stroke-width="6" fill="none" stroke-linecap="round" opacity="0"/>
    <path id="{p}-mood-flat" d="M132 {y+6} h36" stroke="#5A2230" stroke-width="6" fill="none" stroke-linecap="round" opacity="0"/>
    <g id="{p}-mopen" opacity="0"><ellipse cx="150" cy="{y+6}" rx="17" ry="15" fill="#5A2230"/>
      <ellipse cx="150" cy="{y+14}" rx="10" ry="5" fill="#E86A6A"/></g>'''


def _brows(p, y=120, dx=34):
    return f'''
    <g id="{p}-brows-normal" stroke="#2A1E1A" stroke-width="7" stroke-linecap="round">
      <path d="M{150-dx-14} {y} q14 -8 28 0"/><path d="M{150+dx-14} {y} q14 -8 28 0"/></g>
    <g id="{p}-brows-worry" stroke="#2A1E1A" stroke-width="7" stroke-linecap="round" opacity="0">
      <path d="M{150-dx-14} {y-2} l28 -8"/><path d="M{150+dx-14} {y-10} l28 8"/></g>'''


def teacher(p="t"):
    s = SKIN["teacher"]
    return f'''<svg viewBox="0 0 300 560" width="100%" height="100%" overflow="visible">
  <g id="{p}-body">
    <!-- ponytail behind -->
    <path d="M222 92 q60 40 30 150 q-10 30 -34 20 q26 -70 -6 -150z" fill="#1F1622"/>
    <!-- neck + kurta -->
    <rect x="128" y="236" width="44" height="40" fill="{s}"/>
    <path d="M40 560 q0 -250 110 -290 q110 40 110 290z" fill="#178C82"/>
    <path d="M128 268 l22 52 l22 -52" fill="#F5E9D8"/>
    <path d="M150 320 v120" stroke="#0F6C64" stroke-width="5"/>
    <circle cx="150" cy="350" r="5" fill="#F4C542"/><circle cx="150" cy="385" r="5" fill="#F4C542"/>
    <!-- dupatta -->
    <path d="M60 330 q70 -60 150 -70 q-50 40 -60 300 h-80z" fill="#F07A4F" opacity=".95"/>
    <!-- head -->
    <ellipse cx="150" cy="158" rx="88" ry="96" fill="{s}"/>
    <path d="M62 150 q-6 -110 92 -112 q96 0 88 112 q-30 -70 -100 -64 q-40 4 -80 64z" fill="#1F1622"/>
    <path d="M150 46 q-10 30 -60 50" stroke="#2E2230" stroke-width="5" fill="none"/>
    <circle cx="66" cy="174" r="7" fill="#F4C542"/><circle cx="234" cy="174" r="7" fill="#F4C542"/>
    <circle cx="150" cy="108" r="6" fill="#C8243B"/>
    {_brows(p)}
    {_eyes(p, s)}
    <ellipse cx="100" cy="190" rx="14" ry="8" fill="#E88A7A" opacity=".45"/>
    <ellipse cx="200" cy="190" rx="14" ry="8" fill="#E88A7A" opacity=".45"/>
    {_mouths(p)}
  </g></svg>'''


def student(p, kind="boy", shirt="#FFFFFF", tie="#2A5DB0", hair="#22180F", glasses=False, skin=None, extra=""):
    s = skin or SKIN.get(p, "#DCA27C")
    if kind == "boy":
        hair_svg = f'<path d="M64 142 q-4 -100 88 -100 q92 0 86 100 q-12 -44 -40 -50 q-30 22 -100 16 q-22 8 -34 34z" fill="{hair}"/>'
        back = ""
    else:
        hair_svg = f'''<path d="M60 160 q-10 -118 92 -118 q100 0 90 118 q-20 -66 -92 -72 q-62 6 -90 72z" fill="{hair}"/>
        <rect x="96" y="58" width="110" height="12" rx="6" fill="#E8457A"/>'''
        back = f'<path d="M68 150 q-30 120 10 160 q20 -10 14 -150z M232 150 q30 120 -10 160 q-20 -10 -14 -150z" fill="{hair}"/>'
    return f'''<svg viewBox="0 0 300 560" width="100%" height="100%" overflow="visible">
  <g id="{p}-body">
    {back}
    <rect x="130" y="236" width="40" height="40" fill="{s}"/>
    <path d="M50 560 q0 -240 100 -284 q100 44 100 284z" fill="{shirt}"/>
    <path d="M124 272 l26 22 l26 -22" fill="none" stroke="#C9CCD6" stroke-width="5"/>
    <path d="M142 290 h16 l8 120 l-16 22 l-16 -22z" fill="{tie}"/>
    <ellipse cx="150" cy="158" rx="84" ry="92" fill="{s}"/>
    {hair_svg}
    {_brows(p, 118)}
    {_eyes(p, s, glasses=glasses)}
    <ellipse cx="102" cy="190" rx="13" ry="7" fill="#E88A7A" opacity=".4"/>
    <ellipse cx="198" cy="190" rx="13" ry="7" fill="#E88A7A" opacity=".4"/>
    {_mouths(p)}
    {extra}
  </g></svg>'''


def mini_student(fill="#5C6B8A", skin="#D9A07A", hair="#22180F", book="#E9EDF5"):
    """Tiny crowd figure (no ids), 60 x 80 box."""
    return f'''<svg viewBox="0 0 60 80" width="100%" height="100%">
  <path d="M8 80 q0 -34 22 -38 q22 4 22 38z" fill="{fill}"/>
  <circle cx="30" cy="26" r="15" fill="{skin}"/>
  <path d="M15 24 q0 -16 15 -16 q15 0 15 16 q-6 -8 -15 -8 q-9 0 -15 8z" fill="{hair}"/>
  <rect x="17" y="54" width="26" height="18" rx="2" fill="{book}" stroke="#8A93A8" stroke-width="1.5"/>
</svg>'''
