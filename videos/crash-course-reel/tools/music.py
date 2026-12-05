"""Soft piano / lo-fi music bed whose mood follows the reel's sections.

Usage: python3 tools/music.py sections.json out.wav
sections.json: [{"start": 0, "end": 6.5, "mood": "tense"}, ...]
Moods: tense, story, halftime, emotional, building, bright.
Everything is synthesised with numpy (seeded), so a re-run gives the same file.
"""
import json, sys
import numpy as np

SR = 48000
rng = np.random.default_rng(7)

def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)

def piano(freq, dur, vel=0.5):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * (2.2 + freq / 900)) * (1 - np.exp(-t * 300))
    w = sum(a * np.sin(2 * np.pi * freq * k * t + 0.3 * k) for k, a in
            [(1, 1.0), (2, 0.45), (3, 0.18), (4, 0.09), (5, 0.04)])
    # slight detuned copy for warmth
    w += 0.25 * np.sin(2 * np.pi * freq * 1.003 * t)
    return vel * env * w

def pad(freqs, dur, vel=0.12):
    t = np.arange(int(SR * dur)) / SR
    att = min(0.6, dur / 3)
    env = np.minimum(1, t / att) * np.minimum(1, (dur - t) / att)
    w = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.002 * t) for f in freqs)
    return vel * env * w / len(freqs)

def kick(vel=0.6):
    t = np.arange(int(SR * 0.35)) / SR
    f = 110 * np.exp(-t * 18) + 45
    return vel * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

def hat(vel=0.08):
    n = int(SR * 0.05)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))  # crude high-pass
    return vel * x * np.exp(-t * 80)

def snap(vel=0.12):
    n = int(SR * 0.18)
    t = np.arange(n) / SR
    return vel * rng.standard_normal(n) * np.exp(-t * 28)

# chord progressions (midi roots of triads/7ths), per mood
PROG = {
    "tense":     [[45, 52, 57, 60], [45, 52, 56, 60], [41, 48, 53, 57], [44, 51, 56, 59]],  # Am, Am(maj), F, G#dim
    "story":     [[48, 55, 60, 64], [45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59]],  # C Am F G
    "halftime":  [[45, 52, 55, 60], [41, 48, 52, 57], [43, 50, 53, 59], [40, 47, 52, 55]],
    "emotional": [[41, 48, 57, 64], [43, 50, 59, 62], [45, 52, 60, 64], [40, 47, 55, 62]],  # Fmaj7 G Am Em
    "building":  [[48, 55, 64, 67], [43, 50, 62, 67], [45, 52, 60, 64], [41, 48, 57, 65]],
    "bright":    [[48, 55, 64, 72], [41, 48, 60, 69], [43, 50, 62, 71], [48, 55, 64, 67]],
}
BPM = {"tense": 84, "story": 88, "halftime": 72, "emotional": 76, "building": 92, "bright": 96}

def render(sections, total):
    out = np.zeros(int(SR * (total + 3)) + SR)
    def add(sig, at):
        i = int(at * SR)
        j = min(len(out), i + len(sig))
        if j > i:
            out[i:j] += sig[: j - i]
    for sec in sections:
        mood, s, e = sec["mood"], sec["start"], sec["end"]
        beat = 60 / BPM[mood]
        bar = beat * 4
        prog = PROG[mood]
        t, ci = s, 0
        while t < e - 0.05:
            chord = prog[ci % len(prog)]
            bar_end = min(t + bar, e)
            d = bar_end - t
            add(pad([midi(n) for n in chord[:3]], d + 0.3, 0.10 if mood != "tense" else 0.13), t)
            add(piano(midi(chord[0] - 12), min(d + 1.5, 4), 0.32), t)
            # arpeggio pattern
            if mood in ("story", "building", "bright", "emotional"):
                step = beat / 2 if mood in ("building", "bright") else beat
                k = 0
                tt = t
                while tt < bar_end - 0.02:
                    n = chord[1:][k % 3] + (12 if mood == "bright" else 0)
                    add(piano(midi(n), 1.6, 0.16 if k % 2 else 0.2), tt)
                    k += 1
                    tt += step
            elif mood == "tense":
                for b in range(4):
                    tt = t + b * beat
                    if tt < bar_end:
                        add(piano(midi(chord[3] + 12), 1.0, 0.07), tt + beat / 2)
                add(kick(0.25), t)
            elif mood == "halftime":
                add(piano(midi(chord[2] + 12), 2.0, 0.12), t + beat * 2)
            # drums
            if mood in ("building", "bright", "story", "halftime"):
                for b in range(4):
                    tt = t + b * beat
                    if tt >= bar_end:
                        break
                    if mood == "halftime":
                        if b == 0: add(kick(0.45), tt)
                        if b == 2: add(snap(0.08), tt)
                    else:
                        if b in (0, 2) or (mood == "bright" and b == 3):
                            add(kick(0.5 if mood != "story" else 0.3), tt)
                        if b in (1, 3) and mood != "story":
                            add(snap(0.07), tt)
                        add(hat(0.05), tt + beat / 2)
            t = bar_end
            ci += 1
    out = out[: int(SR * (total))]
    # gentle lo-fi tone: one-pole low-pass
    a = 0.35
    y = np.empty_like(out)
    acc = 0.0
    for i in range(0, len(out), SR):
        pass
    from scipy.signal import lfilter  # noqa
    y = lfilter([a], [1, -(1 - a)], out)
    # fades
    fi = int(0.3 * SR); fo = int(1.2 * SR)
    y[:fi] *= np.linspace(0, 1, fi)
    y[-fo:] *= np.linspace(1, 0, fo)
    y /= np.max(np.abs(y)) + 1e-9
    return (y * 0.7).astype(np.float32)

if __name__ == "__main__":
    secs = json.load(open(sys.argv[1]))
    total = float(sys.argv[3]) if len(sys.argv) > 3 else secs[-1]["end"]
    y = render(secs, total)
    import wave
    st = np.stack([y, y], 1)
    pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", sys.argv[2], len(y) / SR, "s")
