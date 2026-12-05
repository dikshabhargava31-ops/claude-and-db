# Crash Course reel: edit sheet

Third reel in the teacher case-study series, made to `Reel_Editing_Guide.md`.

**v2:** echo removed from the voiceover; screens simplified (plain backgrounds, one chip at a time, nothing that only repeats the subtitle).

| Reel | Final file | Length | Source audio |
|---|---|---|---|
| Crash course (Class 10 Maths, tuition teacher) | `renders/Crash_Course_Reel.mp4` | 1:28 | WhatsApp Audio 2026-12-05 23.29.35 |

**Principle:** Hawthorne effect · **Solution:** a personal plan for every child + 2 minutes one-on-one each week · **CTA:** comment question

## Audio edit (original recording time)
- Trimmed the opening silence (0:00.00–0:00.30).
- **Cut 0:34.45–0:34.82**: a soft false start ("aa…") before "Aapko pata hai".
- **Cut 1:16.75–1:30.35**: two fumbled takes of the closing line: "Badi coaching bachchon ko ek crash course deti hai", a second "Badi coaching bachche ko…", and "Aap **uske saath** apna crash course de sakte hain". The clean third take is kept.
- Crossfades 20 ms. Pause kept between "kahin nahi jaata." and the takeaway: 0.44 s.
- Ends after "bataiye" (1:40.86 original) with a 0.2 s fade. Final voice 1:26.55, plus a 1.4 s music tail = **1:27.95**.
- Spoken wording differs from the written script in places; subtitles follow the recording: "paanch sau **se zyada** bachche", "sabke haath mein ek hi **plan**" (not booklet), "Topper ko bhi wahi **mila hai**", "Rohan Trigonometry mein **atak raha hai**", "agle do hafton mein **in pe focus karo**", "us bachche ke saath **baithiye**", "nahi kar **sakti**".

## Echo removal (v2)
The recording has room echo inside the words (the pauses are already clean). The voice now goes through `tools/voice.sh`:
1. `tools/dereverb.py`: spectral late-reverb suppression (T60 0.5 s, strength 1.5, floor −16 dB).
2. Polish chain (`tools/voice_chain.txt`): the guide's chain with gentler compression (ratio 2.2, makeup 2), less low warmth (+1 dB at 160 Hz), −4 dB at 320 Hz, and a soft downward expander last so the compressor can't lift the room sound back up.

Measured on the edited voice: the room sound between syllables is about 6 dB lower than in v1 (dips at the 75th percentile went from 18.7 to 24.9 dB).

## Look
| Element | Colour / style |
|---|---|
| Tuition room | Plain mint wall #CDEBDF, wooden floor #B9875A, orange table |
| Big coaching | Plain slate hall #2D3446, "TOP RANK CLASSES" sign (fictional), rows of identical students |
| Cards | White cards with a coloured header; sticky notes for what the teacher knows |
| Principle card | Peach background, teal header |
| Accent | Teal #127A73, coral #E8553B, purple #7A3CC8 (Priya), yellow #FFD23F markers |

## Characters
- **The teacher ("Aap"):** black hair in a ponytail, bindi, teal kurta, coral dupatta
- **Rohan:** boy, white shirt, coral tie
- **Priya:** girl, white shirt, teal tie, pink hairband
- **Topper** (glasses, gold tie) and **Kamzor** student (grey tie) in the hall

## Scene timeline (final video time)
| Time | Voiceover (summary) | Visual |
|---|---|---|
| 0:00 | "Aapke bachche saal bhar aapse padhe…" | Teacher with Rohan and Priya; calendar flips APR→JAN; chip "Saal bhar AAPSE padhe" |
| 0:02.9 | "…badi coaching chale gaye." | Chip "Crash course? BADI COACHING"; the kids walk out to a "BADI COACHING →" door; teacher sad |
| 0:06.6 | "Kyun? Isliye nahi ki aapne achha nahi padhaya." | "KYUN?" chip; card "Aapne achha nahi padhaya?" gets a red ✕; chip "Galti aapki NAHI" |
| 0:11.0 | Big name, written plan | Coaching building with flickering "TOP RANK CLASSES" sign; "CRASH COURSE PLAN" drops in |
| 0:16.0 | "Lekin woh plan kis ke liye hai?" | The plan card with "FOR: ____" and a swinging "?" |
| 0:18.8 | 500+ students, one plan | Hall of identical students, counter to 500; one "CRASH COURSE" booklet |
| 0:23.5 | Topper and weak child get the same | TOPPER and KAMZOR side by side, same booklet, "=" and chip "SAME booklet" |
| 0:27.8 | Nobody knows Rohan / Priya | Rohan ("Trigonometry, sin θ? cos θ?") and Priya ("Sirf STATISTICS") in the crowd |
| 0:34.1 | "Aapko pata hai… sabse badi taakat" | Back in the room; sticky notes "Rohan: Trigo mein atakta", "Priya: sirf Stats"; chip "Sabse badi TAAKAT" |
| 0:37.7 | Hawthorne effect | Principle card, quote typed word by word, "better" coral and "noticed" purple, eye icon |
| 0:43.6 | "Copy mat kijiye" | Big-coaching plan booklet stamped with a red ✕ |
| 0:46.3 | Do what they can't: a plan per child | Chip "Har bachcha = APNA PLAN"; plan cards for Rohan, Priya, Aman |
| 0:52.7 | Rohan's plan (lip-sync) | Card "ROHAN · 3 kamzor chapter: Trigonometry, Heights & Distances, Coordinate Geometry"; chip "Agle 2 HAFTE" |
| 0:58.8 | Priya's plan (lip-sync) | Score bar 68 → 80 with target line; card "PRIYA · 5 topics: Mean, Median, Mode, Ogive, Probability" |
| 1:05.1 | Once a week, 2 minutes, one child | Week strip with W circled; 2:00 timer counts down; teacher with one student; chip "Sirf 1 bachcha" |
| 1:09.8 | "Yeh plan sirf mere liye bana hai" → stays | Rohan with "MERA PLAN" card and bubble; the big-coaching door gets a ✕; chip "Woh KAHIN NAHI jaata" |
| 1:16.2 | Takeaway | Cards "Badi coaching → EK crash course (sabke liye same)" vs "Aap → uska APNA crash course" |
| 1:22.6 | CTA | Question card "Aap apne bachchon ke liye kya ALAG karte hain?" + "Comment mein bataiye 👇" |

The maths is correct: Trigonometry, Heights & Distances, Coordinate Geometry, and Statistics topics (mean, median, mode, ogive) are all Class 10 chapters; 68 → 80 matches the line.

## Music map (final video time)
| Section | Mood |
|---|---|
| 0:00–0:06 | Tense |
| 0:06–0:16 | Emotional ("Kyun?") |
| 0:16–0:27 | Tense (500 kids, one plan) |
| 0:27–0:34 | Half-time (nobody knows) |
| 0:34–0:37 | Building (your strength) |
| 0:37–0:43 | Emotional (principle) |
| 0:43–1:05 | Building (plans) |
| 1:05–1:09 | Story (2 minutes) |
| 1:09–1:16 | Emotional (made for me) |
| 1:16–1:22 | Building |
| 1:22–end | Bright |

Stingers at 0:03.7, 0:21.5 and 0:25.8. Risers into 0:43.6 and 1:22.6. Bells at 0:38.0, 1:01.4 and 1:14.8.

## Key sound effects
Whoosh on every scene change (three takes rotated) · pops on chips, cards and bubbles · thuds on the plan drop and the ✕ stamps · buzz on the red ✕'s · rapid clicks as the 500 counter rolls · typing on the Hawthorne quote · clock ticks on the 2:00 timer · ding on "Galti aapki NAHI", "Agle 2 hafte" and the takeaway.

## How it's built
HyperFrames project. `tools/timing.py` (word timings → subtitles, scene anchors, lip-sync) → `tools/build.py` (writes `compositions/` and `index.html`) → `tools/mix.py` (music bed, SFX, final mix into `assets/mix.wav`). The music bed is generated by `tools/music.py`.

## Caption, hashtags and cover
```
They studied with you all year. Then, for the crash course, they went to the big coaching. 😶

Not because you taught badly. The big coaching has 500 students and one booklet. You know that Rohan gets stuck on Trigonometry and Priya only needs Statistics. Give every child their own plan.

What do you do differently for your students? Tell us in the comments 👇

#teachersofindia #tuitionteacher #coachingclasses #boardexams #studentpsychology

[Hawthorne effect, personal study plan, crash course, board exam preparation, class 10 maths, CBSE, tuition teacher, coaching institute, student retention, one on one mentoring, weak students, teacher tips, student psychology]
```
Cover: **CASE STUDY: Maths Teacher** · "Badi coaching **EK** crash course deti hai. Aap **APNA**."

## Before posting
- Listen at 0:48–0:50: whisper heard "nahi kar **sakti**" (the subtitle says that); the script says "sakte".
