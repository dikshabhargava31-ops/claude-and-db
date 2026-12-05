"""Makes assets/mix.wav: polished voice + sound effects (+4 dB) + ducked music bed.

Run after timing.py and build.py:  python3 tools/mix.py
"""
import json, os, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFXDIR = os.path.join(HERE, "..", "..", ".claude", "skills", "media-use", "audio", "assets", "sfx")
TMP = os.path.join(HERE, "raw")
SR = 48000
T = json.load(open(os.path.join(HERE, "tools", "timing.json")))
A, TOTAL = T["anchors"], T["total"]
EV = json.load(open(os.path.join(HERE, "tools", "sfx.json")))
rng = np.random.default_rng(3)

# ------------------------------------------------------------------ music map
MUSIC = [
    ("s1", "tense"),       # kids leave for the big coaching
    ("s2", "emotional"),   # "Kyun?" - not your fault
    ("s4", "tense"),       # 500 kids, one plan
    ("s7", "halftime"),    # nobody there knows Rohan / Priya
    ("s8", "building"),    # you know: your strength
    ("s9", "emotional"),   # Hawthorne effect
    ("s10", "building"),   # own plan per child
    ("s14", "story"),      # once a week, 2 minutes
    ("s15", "emotional"),  # made just for me
    ("s16", "building"),   # takeaway
    ("s17", "bright"),     # CTA
]


def load(path):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).copy()


def save(path, x):
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def norm_peak(x, db):
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (db / 20)


def stinger():
    t = np.arange(int(SR * 2.2)) / SR
    env = np.exp(-t * 1.6) * (1 - np.exp(-t * 200))
    ch = sum(np.sin(2 * np.pi * 440 * 2 ** ((n - 69) / 12) * t) for n in (33, 45, 48, 52))  # low A minor
    f = 120 * np.exp(-t * 16) + 42
    kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    return norm_peak(0.6 * env * ch / 4 + kick, -6)


def bell():
    t = np.arange(int(SR * 2.5)) / SR
    x = sum(a * np.sin(2 * np.pi * 1318.5 * r * t) * np.exp(-t * d) for a, r, d in
            [(1, 1, 2.2), (.5, 2.76, 4), (.3, 5.4, 7), (.2, 0.5, 1.8)])
    return norm_peak(x * (1 - np.exp(-t * 400)), -10)


def ticks(n, gap, base):
    out = np.zeros(int(SR * (n * gap + 0.2)))
    for i in range(n):
        i0 = int(i * gap * SR)
        out[i0:i0 + len(base)] += base[: len(out) - i0]
    return out


def sfx_bank():
    f = lambda n: load(os.path.join(SFXDIR, n))
    pop, click = norm_peak(f("pop.mp3"), -9), norm_peak(f("click-soft.mp3"), -14)
    return {
        "pop": [pop, norm_peak(f("click.mp3"), -11)],
        "whoosh": [norm_peak(f("whoosh.mp3"), -10), norm_peak(f("whoosh-short.mp3"), -10), norm_peak(f("whoosh-cinematic.mp3"), -12)],
        "swish": [norm_peak(f("whoosh-short.mp3"), -13)],
        "thud": [norm_peak(f("impact-bass-1.mp3"), -7), norm_peak(f("impact-bass-2.mp3"), -7)],
        "ding": [norm_peak(f("ping.mp3"), -10)],
        "buzz": [norm_peak(f("error.mp3"), -10)],
        "bell": [bell()],
        "riser": [norm_peak(f("riser.mp3"), -11)],
        "stinger": [stinger()],
        "type": [norm_peak(f("typing.mp3"), -16)[: int(SR * 2.2)]],
        "ticks": [ticks(12, 0.09, click)],
        "clock": [ticks(10, 0.5, click)],
    }


def peak_offset(x):
    """Seconds from the file start to its loudest point (to land the hit on the picture)."""
    env = np.abs(x)
    return float(np.argmax(env[: int(SR * 1.5)]) / SR)


def build_sfx():
    bank = sfx_bank()
    out = np.zeros(int(SR * (TOTAL + 3)))
    last = {}
    use = {}
    for kind, t in EV:
        if kind == "pop" and t - last.get("pop", -9) < 0.15:
            continue  # several things popping at once: one sound
        last[kind] = t
        takes = bank[kind]
        x = takes[use.get(kind, 0) % len(takes)]
        use[kind] = use.get(kind, 0) + 1
        lead = peak_offset(x) if kind in ("pop", "thud", "ding", "buzz", "whoosh", "swish") else 0
        if kind == "riser":
            lead = len(x) / SR - 1.6  # riser peaks into the cut 1.6 s later
            lead = max(0, lead)
        i0 = int(max(0, t + 1 / 30 - lead) * SR)
        if kind == "riser":
            i0 = int(max(0, t + 1.6 - len(x) / SR) * SR)
        j = min(len(out), i0 + len(x))
        out[i0:j] += x[: j - i0]
    out = out[: int(SR * TOTAL)]
    save(os.path.join(TMP, "sfx.wav"), out)


def build_music():
    secs = []
    keys = [k for k, _ in MUSIC]
    for i, (k, mood) in enumerate(MUSIC):
        s = A[k]
        e = A[keys[i + 1]] if i + 1 < len(keys) else TOTAL
        secs.append({"start": s, "end": e, "mood": mood})
    json.dump(secs, open(os.path.join(TMP, "music_sections.json"), "w"))
    py = os.path.join(HERE, "..", "..", ".venv-video", "bin", "python")
    subprocess.run([py, os.path.join(HERE, "tools", "music.py"), os.path.join(TMP, "music_sections.json"),
                    os.path.join(TMP, "music_raw.wav"), str(TOTAL)], check=True)
    # bed level: about 10 dB under the voice before ducking
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(TMP, "music_raw.wav"),
                    "-af", "loudnorm=I=-26:TP=-6:LRA=11", "-ar", str(SR), os.path.join(TMP, "music.wav")], check=True)


def final_mix():
    v, s, m = (os.path.join(TMP, n) for n in ("voice_edit.wav", "sfx.wav", "music.wav"))
    fc = (
        f"[0]apad=whole_dur={TOTAL},asplit=2[v][vk];"
        "[1]volume=4dB[s];"
        "[2][vk]sidechaincompress=threshold=0.06:ratio=2:attack=30:release=450[m];"
        "[v][s][m]amix=inputs=3:normalize=0:duration=first,"
        f"atrim=0:{TOTAL}"
    )
    pre = os.path.join(TMP, "premix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", s, "-i", m, "-filter_complex", fc,
                    "-ar", str(SR), "-ac", "2", "-c:a", "pcm_f32le", pre], check=True)
    # two-pass loudnorm (one pass overshoots on short clips), then the limiter
    ln = "loudnorm=I=-14.5:TP=-3.5:LRA=9"
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", ln + ":print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    j = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    ln2 = (ln + f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
           f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", ln2 + ",alimiter=limit=0.65:level=0",
                    "-ar", str(SR), "-ac", "2", os.path.join(HERE, "assets", "mix.wav")], check=True)


if __name__ == "__main__":
    build_music()
    build_sfx()
    final_mix()
    print("wrote assets/mix.wav")
