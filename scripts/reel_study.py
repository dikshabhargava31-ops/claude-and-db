#!/usr/bin/env python3
"""Read a reel or raw clip: a timed Hindi/Hinglish transcript and a contact sheet of its frames.

    .venv-video/bin/python scripts/reel_study.py clip.mp4 [more.mp4 ...] [--out DIR]
        [--language hi|en|auto] [--terms "CA Foundation, ICAI, ..."] [--no-speech]

For each clip it writes, in --out (default: a "study" folder next to the clip):
    <name>.txt    one line per phrase with start and end seconds
    <name>.json   the same with word timings: [{"text", "start", "end"}] under "words"
    <name>.jpg    frames at 0, 1, 2 and 3 s (the hook), then 8 more spread over the clip

Speech uses Whisper large-v3-turbo on the CPU, at about the clip's own length, after a one-time
1.6 GB model download from huggingface.co. The smaller models garble Hinglish.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

MODEL = "large-v3-turbo"
# An English-only prompt (or none) makes Whisper translate whole stretches of Hinglish into English.
HINGLISH = "यह वीडियो Hindi और English mix में है, जैसे बोला गया वैसे ही लिखो।"


def run(*cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, check=True).stdout


def probe(path):
    info = json.loads(run("ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
                          "-of", "json", path))
    kinds = {s["codec_type"] for s in info["streams"]}
    return float(info["format"]["duration"]), "video" in kinds, "audio" in kinds


def frame_times(duration):
    last = max(0.0, duration - 0.2)
    hook = [t for t in (0.0, 1.0, 2.0, 3.0) if t <= last]
    if last <= 3:
        return hook
    return hook + [3 + (last - 3) * i / 8 for i in range(1, 9)]


def sheet(path, duration, out):
    with tempfile.TemporaryDirectory() as tmp:
        n = 0
        for t in frame_times(duration):
            shot = Path(tmp) / f"{n:03d}.jpg"
            run("ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf",
                "scale=270:480:force_original_aspect_ratio=decrease,pad=270:480:-1:-1", shot)
            n += shot.exists()
        if n:
            run("ffmpeg", "-v", "error", "-y", "-i", Path(tmp) / "%03d.jpg", "-vf",
                f"tile=4x{-(-n // 4)}", "-frames:v", "1", out)


def phrases(words, max_words=12, gap=0.45):
    """Group words into short lines, breaking at punctuation, pauses and length."""
    lines, line = [], []
    for i, w in enumerate(words):
        line.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if (nxt is None or nxt["start"] - w["end"] > gap or len(line) >= max_words
                or w["text"][-1:] in "।.?!" or (w["text"][-1:] == "," and len(line) >= 5)):
            lines.append({"start": line[0]["start"], "end": w["end"], "text": " ".join(x["text"] for x in line)})
            line = []
    return lines


def transcribe(model, path, language, terms):
    import numpy as np
    pcm = run("ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-")
    prompt = " ".join(x for x in (HINGLISH if language == "hi" else "", terms) if x)
    # Clips are cut at pauses into pieces of up to 20 s. In Whisper's usual 30 s windows, fast Hindi overruns
    # the text limit and words go missing; fixed shorter windows cut mid-word and garble what follows.
    segments, _ = model.transcribe(np.frombuffer(pcm, np.float32), language=language, vad_filter=True,
                                   chunk_length=20, batch_size=2, condition_on_previous_text=False,
                                   word_timestamps=True, initial_prompt=prompt or None,
                                   vad_parameters={"min_silence_duration_ms": 160, "max_speech_duration_s": 20})
    return [{"text": w.word.strip(), "start": round(float(w.start), 2), "end": round(float(w.end), 2)}
            for s in segments for w in s.words or [] if w.word.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clips", nargs="+", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--language", default="hi", help="hi (default, also right for Hinglish), en, or auto")
    ap.add_argument("--terms", default="", help="names and subject words to spell correctly")
    ap.add_argument("--no-speech", action="store_true", help="contact sheet only")
    a = ap.parse_args()

    model, failed = None, False
    for clip in a.clips:
        try:
            duration, has_video, has_audio = probe(clip)
            out = a.out or clip.parent / "study"
            out.mkdir(parents=True, exist_ok=True)
            base = out / clip.stem
            if has_video:
                sheet(clip, duration, f"{base}.jpg")
            print(f"\n## {clip.name} ({duration:.1f} s)" + (f"  frames: {base}.jpg" if has_video else ""))
            if a.no_speech:
                continue
            words = []
            if has_audio:
                if model is None:
                    from faster_whisper import BatchedInferencePipeline, WhisperModel
                    model = BatchedInferencePipeline(WhisperModel(MODEL, device="cpu", compute_type="int8"))
                words = transcribe(model, clip, None if a.language == "auto" else a.language, a.terms)
            segments = phrases(words)
            Path(f"{base}.json").write_text(json.dumps(
                {"clip": clip.name, "duration": duration, "segments": segments, "words": words},
                ensure_ascii=False, indent=1), encoding="utf-8")
            lines = [f"[{s['start']:.1f}-{s['end']:.1f}] {s['text']}" for s in segments]
            Path(f"{base}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            print("\n".join(lines) or "(no speech found)")
            spoken = sum(s["end"] - s["start"] for s in segments)
            if spoken < 0.3 * duration:
                print("NOTE: little or no clear speech. Any lines above may be song lyrics or misheard music; "
                      "judge this clip by its frames.")
        except subprocess.CalledProcessError as e:
            failed = True
            print(f"{clip}: {e.stderr.decode(errors='replace').strip()[:300]}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
