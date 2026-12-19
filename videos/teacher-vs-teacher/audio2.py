"""v3 audio: raw speech laid on the render2 timeline (pause cuts only), soft whooshes on full-screen graphics."""
import subprocess, wave, numpy as np, sys
sys.argv = ['x']
import render2 as r
SR = 48000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'raw/raw.mp4', '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True).stdout
R = np.frombuffer(raw, np.float32).reshape(-1, 2)
out = np.zeros((int(r.TOTAL * SR), 2), np.float32)
fd = int(0.02 * SR); rp = np.linspace(0, 1, fd)[:, None]
for s in r.SEG2:
    a = int(round(s['o0'] * SR)); b = int(round(s['r0'] * SR)); n = int(round((s['o1'] - s['o0']) * SR))
    n = min(n, len(R) - b, len(out) - a)
    ch = R[b:b + n].copy(); ch[:fd] *= rp; ch[-fd:] *= rp[::-1]
    out[a:a + n] += ch
rng = np.random.default_rng(1)
def whoosh(dur=0.7, gain=0.05):
    n = int(dur * SR); x = rng.normal(0, 1, n); y = np.zeros(n); c = 0.0
    for i in range(n):
        k = 0.02 + 0.25 * np.sin(np.pi * i / n) ** 2; c += k * (x[i] - c); y[i] = c
    y *= np.sin(np.pi * np.linspace(0, 1, n)) ** 2; y /= np.abs(y).max(); return (y * gain).astype(np.float32)
Wh = whoosh()
for s, e, l, fn, sd in r.G:
    if l == 'full' or fn.__name__ == '_' and False:
        a = int(max(0, s - 0.25) * SR); n = min(len(Wh), len(out) - a)
        out[a:a + n, 0] += Wh[:n] * 0.9; out[a:a + n, 1] += Wh[:n]
w = wave.open('renders/mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('mix ok', r.TOTAL)
