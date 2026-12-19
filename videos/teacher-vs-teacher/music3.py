"""v4 music bed from the user's Epidemic Sound tracks (raw/es/, not committed), changing at the part titles:
hook = Mystical Tension, Parts 1-3 = Behind the Curtain, Part 4 = Mystical Tension, Part 5 = The Only Way Out
(its peak lands on 'trust breaks'), Part 6 to the end = Where Do We Go From Here. Writes renders/bgm.wav."""
import sys, wave, numpy as np
from scipy.io import wavfile
sys.argv = ['x']
import render2 as r
SR = 48000
def load(name):
    sr, x = wavfile.read('raw/es/%s.wav' % name); x = x.astype(np.float32).mean(1) / 32768
    return x / np.sqrt(np.mean(x ** 2))          # unit RMS, so every track sits at the same level
TEN, CUR, OUT, HOPE = load('b7119a02'), load('d4b14f8f'), load('a9fce992'), load('0f0b92c7')
LEVEL = 10 ** (-36 / 20)                          # bed RMS before ducking (voice sits around -26 dBFS here)
def env(n, fi, fo):
    e = np.ones(n, np.float32); a, b = int(fi * SR), int(fo * SR)
    e[:a] = np.linspace(0, 1, a) ** 2; e[n - b:] = np.linspace(1, 0, b) ** 2; return e
p1, p4, p5, p6 = r.T('ladai asal'), r.T('paheli cheez'), r.T('dosre cheez hai pr'), r.T('part number 6')
secs = [  # (track, start in video, end in video, start in track, gain dB, fade in, fade out)
    (TEN, 0.0, p1 + 0.8, 0.0, 0, 0.6, 1.6),
    (CUR, p1 - 0.6, p4 + 0.6, 0.0, 1, 1.2, 1.8),
    (TEN, p4 - 0.6, p5 + 0.6, 40.0, -1, 1.2, 1.6),
    (OUT, p5 - 0.6, p6 + 0.6, 0.0, -1, 1.2, 1.8),
    (HOPE, p6 - 0.6, r.TOTAL, 0.0, 0, 1.5, 2.5)]
bed = np.zeros(int(r.TOTAL * SR), np.float32)
for src, a, b, off, gdb, fi, fo in secs:
    n = int((b - a) * SR); s0 = int(off * SR)
    seg = src[s0:s0 + n]
    if len(seg) < n: seg = np.concatenate([seg, np.zeros(n - len(seg), np.float32)])
    i = int(a * SR); bed[i:i + n] += seg * env(n, fi, fo) * LEVEL * 10 ** (gdb / 20)
e0 = int((r.T('agli video') + 1.5) * SR)          # lift the bed on the end card, where nobody speaks
bed[e0:] *= 3.5
w = wave.open('renders/bgm.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(bed, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('bgm', [(round(a, 1), round(b, 1)) for _, a, b, *_ in secs])
