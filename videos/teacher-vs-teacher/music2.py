"""Background music bed for v3: tension under the hook and the Part 5 'honest teacher / trust' stretch,
hopeful piano from 'student ke jagah' to the end card. Tracks are local MusicGen generations in raw/bgm/."""
import sys, wave, numpy as np
from scipy.io import wavfile
sys.argv = ['x']
import render2 as r
SR = 48000
def load(p, a=0, b=None):
    sr, x = wavfile.read(p); x = x.astype(np.float32) / (32768.0 if x.dtype == np.int16 else 1.0)
    if x.ndim > 1: x = x.mean(1)
    n = int(len(x) * SR / sr); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x[int(a * SR): int(b * SR) if b else None]
def loop(x, dur, xf=2.0):
    n, f = int(dur * SR), int(xf * SR)
    out = x.copy()
    while len(out) < n:
        w = np.linspace(0, 1, f, dtype=np.float32)
        out = np.concatenate([out[:-f], out[-f:] * (1 - w) + x[:f] * w, x[f:]])
    return out[:n]
def env(n, fi, fo):
    e = np.ones(n, np.float32); a, b = int(fi * SR), int(fo * SR)
    e[:a] = np.linspace(0, 1, a); e[n - b:] = np.linspace(1, 0, b); return e
ten = load('raw/bgm/tension.wav', 0.3, 13.0); hope = load('raw/bgm/hope.wav', 0.2)
bed = np.zeros(int(r.TOTAL * SR), np.float32)
secs = [(ten, 0.0, r.T('ladai asal') + 1.0, 10 ** (-23 / 20), 0.8, 2.5),
        (ten, r.T('ek naya teacher') - 0.5, r.T('isli mai aan') + 1.0, 10 ** (-23 / 20), 2.0, 2.5),
        (hope, r.T('toh ek minute') - 0.3, r.TOTAL, 10 ** (-17.5 / 20), 2.5, 2.5)]
for src, a, b, g, fi, fo in secs:
    seg = loop(src, b - a) * env(int((b - a) * SR), fi, fo) * g
    i = int(a * SR); bed[i:i + len(seg)] += seg[:len(bed) - i]
# lift the bed on the end card, where nobody is speaking
e0 = int(r.T('agli video') * SR) + int(1.5 * SR)
bed[e0:] *= 4.0
w = wave.open('renders/bgm.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(bed, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('bgm', [(round(a, 1), round(b, 1)) for _, a, b, *_ in secs])
