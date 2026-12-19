"""Tighten the v3 timeline: inside the kept takes (segs.json), shorten every silence longer than MAXGAP to about PAD*2.
Writes segs_tight.json with raw ranges [r0, r1]; graphics2 builds SEG2 from it."""
import json, numpy as np
from scipy.io import wavfile
MAXGAP, PRE, POST, TH = 0.6, 0.14, 0.20, 46
sr, a = wavfile.read('raw/audio16k.wav'); a = a.astype(np.float32); a = a if a.ndim == 1 else a.mean(1)
hop = sr // 100; n = len(a) // hop
db = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-3)
loud = db > TH
out, saved = [], 0.0
for s in json.load(open('segs.json')):
    r0 = s['r0']; r1 = r0 + s['e1'] - s['e0']
    i0, i1 = int(round(r0 * 100)), int(round(r1 * 100))
    while i0 < i1 and not loud[i0]: i0 += 1          # trim edge silence to PRE / POST
    while i1 > i0 and not loud[i1 - 1]: i1 -= 1
    r0n = max(r0, i0 / 100 - PRE); r1n = min(r1, i1 / 100 + POST); saved += (r0n - r0) + (r1 - r1n); r0, r1 = r0n, r1n
    cur = r0; i = i0
    while i < i1:
        if not loud[i]:
            j = i
            while j < i1 and not loud[j]: j += 1
            gap = (j - i) / 100
            if gap > MAXGAP and i > i0 and j < i1:       # interior silence only; edges were already trimmed
                a_ = i / 100 + POST; b_ = j / 100 - PRE
                out.append([round(cur, 3), round(a_, 3)]); cur = b_; saved += b_ - a_
            i = j
        else: i += 1
    out.append([round(cur, 3), round(r1, 3)])
m = []
for r in out:
    if m and abs(m[-1][1] - r[0]) < 0.02: m[-1][1] = r[1]
    else: m.append(r)
out = m
json.dump(out, open('segs_tight.json', 'w'))
print(len(out), 'ranges, saved %.1f s' % saved)
