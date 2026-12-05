"""Removes room echo from the voice: spectral late-reverb suppression (Lebart / Habets model).

The room's reverb tail is estimated from the signal itself (an exponential decay with
reverb time T60) and subtracted per frequency band, with a floor so the voice never thins out.

Usage: python3 tools/dereverb.py in.(mp3|wav) out.wav [T60=0.45] [strength=1.2] [floor_db=-14]
"""
import subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import stft, istft

SR = 48000
src, dst = sys.argv[1], sys.argv[2]
T60 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.45
ALPHA = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2
FLOOR = 10 ** ((float(sys.argv[5]) if len(sys.argv) > 5 else -14) / 20)

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)

n, hop = 1024, 256
f, t, X = stft(x, SR, nperseg=n, noverlap=n - hop)
P = np.abs(X) ** 2
# smooth power a little over time
Ps = P.copy()
for i in range(1, P.shape[1]):
    Ps[:, i] = 0.6 * Ps[:, i - 1] + 0.4 * P[:, i]
Td = 0.05                                   # direct sound + early reflections kept
d = int(round(Td * SR / hop))
delta = 3 * np.log(10) / T60
late = np.zeros_like(P)
late[:, d:] = np.exp(-2 * delta * Td) * Ps[:, :-d]
G = 1 - ALPHA * late / (P + 1e-12)
G = np.maximum(G, FLOOR)
# smooth the gain over time to avoid "musical noise"
for i in range(1, G.shape[1]):
    G[:, i] = np.maximum(G[:, i], 0.5 * G[:, i - 1])
_, y = istft(X * np.sqrt(G), SR, nperseg=n, noverlap=n - hop)
y = y[: len(x)]
y = y / (np.max(np.abs(y)) + 1e-9) * 0.9
sf.write(dst, y.astype(np.float32), SR, subtype="FLOAT")
print("wrote", dst)
