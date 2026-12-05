"""Builds tools/timing.json from the whisper word timings and the edit list.

Words come from whisper (Devanagari, original recording time). Each is paired, in order,
with what was actually said in Roman Hindi (ROMAN below; "" merges into the previous word,
"-" marks a word removed by the edit). Times are moved onto the edited voice and snapped
to the speech/silence edges of the edited file.
"""
import json, os, re, subprocess
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = json.load(open(os.path.join(HERE, "tools", "whisper_words.json")))
TAIL = 1.4

ROMAN = """Aapke|bachche|saal|bhar|aap|se|padhe.|Aur|jab|crash course|ka|time|aaya,|toh|badi|coaching|chale|gaye.|
Kyun?|Isliye||nahi|ki|aapne|achha|nahi|padhaya.|Isliye,||kyunki||unke|paas|ek|bada|naam|hai.|Aur|ek|likha hua|plan|hai.|Lekin|woh|plan|kis|ke|liye|hai?|
Wahan|paanch|sau se|zyada|bachche|hain.|Aur|sab|ke|haath|mein|ek|hi|plan|hai.|Topper|ko|bhi|wahi|mila|hai.|Aur|kamzor|bachche|ko|bhi|wahi|mila|hai.|
Wahan|kisi|ko|nahi|pata|ki|Rohan|Trigonometry|mein|atak|raha|hai,|aur|Priya|ko|sirf|Statistics|chahiye.|-|Aapko||pata|hai.|Aur|yahi|aapki||sabse|badi|taakat|hai.|
Psychology|mein|ise|Hawthorne||effect|kehte|hain:|People|do|better|when|they|feel|noticed.||
Toh|badi|coaching ki|copy|mat|kijiye.|Woh|kijiye,|jo|woh|paanch sau|bachchon|ke|saath|nahi|kar|sakti.|Aur|har|bachche|ko|uska|plan|dijiye.|"Rohan,|
tumhare|yeh|teen|chapter|kamzor|hain.|Agle|do|hafton|mein|in|pe|focus|karo."|"Priya,|abhi|tumhare|68|aa rahe|hain.|Hum|80|tak|le|jaayenge.|Yeh|rahe|tumhare|paanch|topic."|
Aur|hafte|mein|ek|baar,|sirf|do|minute|ke|liye,|us|bachche|ke|saath|baith||kyunki|jab|bachchon|ko|lagta|hai|ki|yeh|plan|sirf|mere|liye|bana|hai,|toh|woh|kahin|nahi|jaata.|
-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|
Badi|coaching|bachche|ko|ek|crash|course|deti|hai.|Aap|use|uska|apna|crash|course|de|sakte|hain.|
Aap|apne|bachchon|ke liye|kya|alag|karte|hain?|Comment|mein|bataiye."""

# "baith" + "iye" (हिए) -> "baithiye"
ROMAN = ROMAN.replace("baith||", "baithiye.||")


def to_final(t):
    if t < 34.45:
        return t - 0.30
    if t < 76.75:
        return t - 0.69
    if t >= 89.4:  # clean re-take (whisper pads its first word into the pause)
        return max(t, 90.35) - 14.31
    return None


def silences(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-32dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    v = [float(x) for x in re.findall(r"silence_(?:start|end): ([0-9.]+)", out)]
    return list(zip(v[0::2], v[1::2]))


def build_words():
    roman = [r.strip() for r in ROMAN.replace("\n", "").split("|")]
    assert len(roman) == len(WORDS), (len(roman), len(WORDS))
    sil = silences(os.path.join(HERE, "raw", "voice_edit.wav"))
    words = []
    for (a, b, dev), r in zip(WORDS, roman):
        if r == "-":
            continue
        fa, fb = to_final(a), to_final(b)
        if fa is None:
            continue
        if fb is None:
            fb = to_final(34.449 if a < 34.45 else 76.749)
        if a < 34.45 <= b:
            fb = to_final(34.449)
        if r == "" and words:
            words[-1]["end"] = fb
            continue
        words.append({"text": r, "start": fa, "end": fb, "dev": dev})
    for w in words:
        for s0, s1 in sil:
            if s0 <= w["start"] < s1:
                w["start"] = s1
            if s0 < w["end"] <= s1:
                w["end"] = s0
        w["end"] = max(w["end"], w["start"] + 0.08)
    return words


# Caption phrases as said. *word* gets the yellow marker (neighbours share one marker).
PHRASES = """Aapke bachche *saal bhar* aapse padhe.
Aur jab *crash course* ka time aaya,
toh *badi coaching* chale gaye.
Kyun?
Isliye nahi ki aapne achha *nahi* padhaya.
Isliye, kyunki unke paas ek *bada naam* hai.
Aur ek *likha hua plan* hai.
Lekin woh plan *kis ke liye* hai?
Wahan *paanch sau* se zyada bachche hain.
Aur sabke haath mein *ek hi plan* hai.
*Topper* ko bhi wahi mila hai.
Aur *kamzor* bachche ko bhi wahi mila hai.
Wahan *kisi ko* nahi pata
ki Rohan *Trigonometry* mein atak raha hai,
aur Priya ko sirf *Statistics* chahiye.
*Aapko* pata hai.
Aur yahi aapki sabse badi *taakat* hai.
Psychology mein ise
*Hawthorne effect* kehte hain:
People do *better*
when they feel *noticed.*
Toh badi coaching ki *copy mat* kijiye.
Woh kijiye, jo woh *paanch sau* bachchon ke saath
nahi kar sakti.
Aur har bachche ko uska *plan* dijiye.
"Rohan, tumhare yeh *teen chapter* kamzor hain.
Agle *do hafton* mein in pe focus karo."
"Priya, abhi tumhare *68* aa rahe hain.
Hum *80* tak le jaayenge.
Yeh rahe tumhare *paanch topic.*"
Aur hafte mein *ek baar*, sirf *do minute* ke liye,
us bachche ke saath baithiye.
Kyunki jab bachchon ko lagta hai
ki yeh plan *sirf mere liye* bana hai,
toh woh *kahin nahi* jaata.
Badi coaching bachche ko *ek* crash course deti hai.
Aap use uska *apna* crash course de sakte hain.
Aap apne bachchon ke liye kya *alag* karte hain?
*Comment* mein bataiye."""


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def caption_groups(words):
    groups = []
    wi = 0
    for ph in PHRASES.split("\n"):
        target = norm(ph.replace("aapse", "aap se").replace("sabke", "sab ke"))
        acc, first = "", wi
        while norm(acc) != target:
            if wi >= len(words) or len(norm(acc)) > len(target):
                raise SystemExit(f"caption mismatch at: {ph!r} got {acc!r}")
            acc += words[wi]["text"]
            wi += 1
        html = re.sub(r"\*([^*]+)\*", r"<mark>\1</mark>", ph)
        html = html.replace("</mark> <mark>", " ")
        groups.append({"start": words[first]["start"], "end": words[wi - 1]["end"], "html": html, "first": first, "last": wi - 1, "text": ph})
    # open slightly early, hold until the next one
    for i, g in enumerate(groups):
        g["start"] = max(0.1, g["start"] - 0.05)
        nxt = groups[i + 1]["start"] - 0.05 if i + 1 < len(groups) else g["end"] + 0.8
        g["end"] = min(max(g["end"] + 0.25, g["end"]), nxt) if nxt - g["end"] < 0.6 else g["end"] + 0.3
    return groups


def find(groups, needle, word=None):
    for g in groups:
        if needle in g["text"]:
            return g["start"]
    raise SystemExit("anchor not found: " + needle)


def lips(t0, t1, scene_start):
    import wave
    w = wave.open(os.path.join(HERE, "raw", "voice_edit.wav"))
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2)[:, 0] / 32768
    out = []
    t = t0
    while t < t1:
        seg = x[int(t * sr): int((t + 1 / 15) * sr)]
        rms = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0
        db = 20 * np.log10(rms + 1e-9)
        v = min(1, max(0, (db + 40) / 22))
        out.append((round(t - scene_start, 3), round(v, 2)))
        t += 1 / 15
    return out


if __name__ == "__main__":
    words = build_words()
    voice_end = words[-1]["end"]
    groups = caption_groups(words)
    total = round(86.55 + TAIL, 2)
    g = lambda s: find(groups, s)
    A = {
        "s1": 0.0, "s1_leave": g("Aur jab *crash"),
        "s2": g("Kyun?"), "s2_x": g("Isliye nahi"),
        "s3": g("Isliye, kyunki"), "s3_plan": g("likha hua"),
        "s4": g("Lekin woh"),
        "s5": g("Wahan *paanch"), "s5_book": g("sabke haath"),
        "s6": g("*Topper*"), "s6_weak": g("*kamzor* bachche ko"),
        "s7": g("*kisi ko*"), "s7_priya": g("aur Priya"),
        "s8": g("*Aapko*"), "s8_power": g("*taakat*"),
        "s9": g("Psychology"), "s9_quote": g("People do"),
        "s10": g("*copy mat*"),
        "s11": g("Woh kijiye"), "s11_plan": g("har bachche ko uska"),
        "s12": g('"Rohan'), "s12_two": g("*do hafton*"),
        "s13": g('"Priya'), "s13_80": g("*80*"), "s13_topics": g("*paanch topic"),
        "s14": g("hafte mein"), "s14_two": g("*do minute*"), "s14_one": g("us bachche ke saath baithiye"),
        "s15": g("Kyunki jab"), "s15_stay": g("*kahin nahi*"),
        "s16": g("Badi coaching bachche"), "s16_you": g("Aap use uska"),
        "s17": g("kya *alag*"), "s17_comment": g("*Comment*"),
    }
    A["s14_two"] = next(w["start"] for w in words if w["text"] == "do" and w["start"] > A["s14"] + 0.5)
    # scene cuts land a touch before the first word of the line
    for k in list(A):
        if k != "s1":
            A[k] = round(max(0, A[k] - 0.08), 3)
    lp = {
        "s12": lips(A["s12"], A["s13"], A["s12"]),
        "s13": lips(A["s13"], A["s14"], A["s13"]),
    }
    json.dump({"total": total, "voice_end": voice_end, "anchors": A, "captions": groups, "lips": lp, "words": words},
              open(os.path.join(HERE, "tools", "timing.json"), "w"), indent=1, ensure_ascii=False)
    for k, v in A.items():
        print(f"{k:12s} {v:7.2f}")
    print("captions", len(groups), "total", total)
