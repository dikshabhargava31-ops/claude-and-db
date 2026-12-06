# DRT reel: edit sheet

Everything needed to rebuild or re-edit the IPA "DRT" reel in any editor (CapCut, Premiere, Resolve) or in this HyperFrames project.

| | |
| --- | --- |
| Format | 1080 × 1920 (9:16), 30 fps, SDR Rec.709 |
| Length | 14.0 s |
| Footage | 14 iPhone clips (`IMG_8342`–`IMG_8365`, 4K-class portrait, 59.94 fps, HDR/HLG) from the shared Google Drive folder |
| Music | LOVIXX & STOSLIV, "Don't tell your dreams", **0:29 → 0:43** |
| Final render | `renders/drt-reel-14s.mp4` (not in git) |

## 1. Story in one line

Hook line → students revising → the board showing **Day 2** → "we call it DRT (Daily Revision Test)" → collage + "Consistency beats talent."

| Time | Beat | On screen |
| --- | --- | --- |
| 0.0–6.4 s | Hook | "This is your sign / to start revising daily, / not just before exams." |
| 6.4–10.8 s | Reveal | "At IPA, we call it DRT. 📝 / Daily Revision Test" + board zoom to "Day 2" |
| 10.9–14.0 s | Payoff | 2 × 2 collage + "Consistency beats talent." |

## 2. Video timeline (V1)

All shots play at **50 % speed** (60 fps source → smooth slow motion at 30 fps). Each shot also has a slow **push-in from 100 % to 107 %** over its length, except shot 6, which has its own zoom.
Every shot from 2 onward starts with a **0.35 s cross-dissolve** over the one before.

| # | Timeline in → out | Source clip | Source in | What it shows | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.00 → 1.90 | IMG_8349 | 0.60 s | Open book, pen and notes, close-up | Frame 0 = thumbnail; hook text already on screen |
| 2 | 1.55 → 3.45 | IMG_8362 | 1.00 s | Girl writing, close-up | |
| 3 | 3.10 → 5.00 | IMG_8357 | 4.00 s | Classroom wide, students from behind | |
| 4 | 4.65 → 6.55 | IMG_8363 | 3.00 s | Student writing, over the shoulder | |
| 5 | 6.20 → 8.10 | IMG_8364 | 2.00 s | Class facing camera, writing | |
| 6 | 7.75 → 10.15 | IMG_8359 | 1.30 s | **Digital board → zoom to "Day 2 · Wednesday, 28 Oct"** | See 2.1 |
| 7 | 9.80 → 11.20 | IMG_8360 | 1.00 s | Boys writing, wide | Sits under the collage as it builds |

### 2.1 Board shot (shot 6)

- Source IMG_8359 from 1.30 s, 50 % speed, 2.4 s long.
- **Zoom:** starts at the full frame (100 %) and eases in and out to **300 %** by 1.5 s, then creeps slowly on.
- **Zoom target:** the "Day 2 · Wednesday, 28 Oct" pill on the board, which ends about 300 px from the top of the frame (below Instagram's top bar).
- **Privacy:** the browser's tab and address bar above the test (a Gmail link and a personal tab name) is **blurred** before the zoom. Keep this blur in any re-edit.
- The source is small on the board, so the zoomed text is slightly soft. A 3-second close-up of the board, filmed next time, would make it crisp.

### 2.2 Outro collage (10.9–14.0 s)

A 2 × 2 grid on a near-black background (`#0b0a09`). Each tile is 522 × 942 px with 12 px gaps and 18 px rounded corners, all clips at 50 % speed. The tiles fade in one after another (0.3 s fade each, 0.12 s apart).

| Tile | Position | Starts | Source clip | Source in | Shows |
| --- | --- | --- | --- | --- | --- |
| 1 | top-left | 10.90 | IMG_8345 | 1.20 s | Bag, pen and answer sheet on a desk |
| 2 | top-right | 11.02 | IMG_8361 | 3.00 s | Class from behind, writing |
| 3 | bottom-left | 11.14 | IMG_8343 | 1.50 s | Desks with papers |
| 4 | bottom-right | 11.26 | IMG_8358 | 5.00 s | Class facing the board |

A **fade to black** runs 13.40 → 13.95 s.

## 3. Text (V2)

**Fonts**
- Serif lines: Playfair Display Italic, weight 500.
- Capital lines: Montserrat SemiBold, tracking 0.14 em.
- "DRT.": Montserrat ExtraBold.

**Colours**
- Text: cream `#f6f1e7`, with a soft drop shadow (0 6 px 30 px, black at 55 %).
- Highlights: gold `#f2c14e`.
- A 120 × 3 px gold rule separates the serif line from the capital lines.

**Animation**
- Every line comes in with a "blur-up": fade in, rise 30 px and blur 10 px → 0, over 0.6–0.7 s with an ease-out.
- Cards leave with a 0.45 s fade-up and blur.

### Card 1: hook (0.00–6.40 s), centred (text block between y 520 and 1280 px)

| In at | Line | Style |
| --- | --- | --- |
| 0.00 (already visible) | This is your sign | Serif 104 px, slow 100 → 104 % scale |
| 0.60 | gold rule | |
| 1.35 | TO START **REVISING DAILY,** | Capitals 50 px, "revising daily," in gold |
| 2.10 | NOT JUST BEFORE EXAMS. | Capitals 50 px |
| 5.90 → 6.35 | fade out | |

### Card 2: reveal (6.40–10.80 s), lower third (y 840–1330 px)

| In at | Line | Style |
| --- | --- | --- |
| 6.45 | At IPA, | Serif 96 px |
| 6.85 | WE CALL IT | Capitals 50 px |
| 7.25 | **DRT.** 📝 | Montserrat ExtraBold 140 px, gold; emoji 90 px; scales 130 → 100 % over 1.2 s |
| 7.65 | DAILY REVISION TEST | Capitals 44 px, tracking 0.22 em |
| 10.30 → 10.75 | fade out | |

There is a dark gradient band behind card 2 (black at 62 % across the middle, fading to clear above and below) so it reads over bright footage.

### Card 3: quote (11.20–14.00 s), centred on a dark panel

The panel is black at 72 % opacity (`rgba(11,10,9,0.72)`) with a 28 px corner radius and 56–70 px padding. It fades in over 0.4 s.

| In at | Line | Style |
| --- | --- | --- |
| 11.20 | Consistency | Serif 128 px, slow 100 → 105 % scale |
| 11.40 | gold rule | |
| 11.60 | BEATS **TALENT.** | Capitals 60 px, "talent." in gold |

### Safe zones (Instagram)

- Keep all words between **y 168 and y 1330 px**.
- Keep words away from the right-hand button rail.
- The top 168 px and everything below 1330 px are covered by Instagram's interface.

## 4. Audio (A1)

| | |
| --- | --- |
| Track | LOVIXX & STOSLIV, "Don't tell your dreams" |
| Section | 0:29.0 → 0:43.0 (14 s) |
| Gain | 0 dB (peaks at −1.5 dBFS in the render) |
| Fade in | 0.3 s |
| Fade out | 2.5 s (11.5 → 14.0 s), ending together with the fade to black |
| Clip audio | All footage is muted |

**Rights:** this is a commercial track. On a business Instagram account, Instagram may mute or block it. To be safe, post with this song from Instagram's own audio library, or swap in a royalty-free track.

## 5. Colour

1. **HDR → SDR first.** The iPhone clips are HLG (BT.2020). Convert them to Rec.709 with a tone map (Hable) before grading, or they look washed out or blown out.
2. **Grade:** HyperFrames' "muted-editorial" look, tuned. All values are on a −1 to 1 scale:

| Control | Value |
| --- | --- |
| Exposure | −0.06 |
| Contrast | +0.14 |
| Highlights | −0.14 |
| Shadows | +0.06 |
| Blacks | −0.08 |
| Temperature | +0.06 (slightly warm) |
| Saturation | −0.08 |
| Vignette | 0.32 |
| Film grain | 0.18 (size 0.25) |

3. A soft radial shadow behind the centre text (black at 58 % in the middle, clear at the edges) keeps card 1 readable.

**In CapCut, Premiere or Resolve:**
- Pull contrast up a little.
- Bring highlights down.
- Cool the saturation slightly and warm the temperature.
- Add a light vignette and fine grain.

## 6. Export

- **Format:** MP4, H.264, 1080 × 1920, 30 fps, high quality (about 15–20 Mbps), AAC 256 kbps.
- **Output:** SDR, not HDR. HDR uploads look wrong on most phones.

## 7. Re-editing in this project (HyperFrames)

Everything lives in `index.html`:

- **Shot order and timing:** the `<video class="clip shot">` tags (`data-start`, `data-duration`). The cross-dissolves are the `tl.fromTo("#shotN", { opacity: 0 } …)` lines.
- **Text:** the `#card1`, `#card2` and `#card3` blocks. Their timings are the `tl.` lines under each card.
- **Music:** the `<audio id="music">` tag (`data-fade-in`, `data-fade-out`). The section of the song is cut into `assets/music.m4a`.
- **Grade:** the `data-color-grading` attribute on each video. Change it with `npx hyperframes media-treatment --selector ".shot" …`.

Commands, from `videos/drt-reel/`:

```bash
npx hyperframes check
```

```bash
npx hyperframes snapshot --at 0,7.5,9.4,12.8
```

```bash
npx hyperframes render --quality delivery --sdr -o renders/drt-reel-14s.mp4
```

### Rebuilding the media (not in git)

**Footage**
1. Download the clips into `raw/` from the Drive folder.
2. Each shot in `assets/` was cut with ffmpeg. For example, shot 1:

```bash
ffmpeg -ss 0.6 -t 1.0 -i raw/IMG_8349.MOV -an -vf "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,setpts=2*PTS,fps=30,scale=w='trunc(1080*(1.0+0.07*t/1.9)/2)*2':h=-2:eval=frame:flags=lanczos,crop=1080:1920" -t 1.9 -c:v libx264 -crf 16 assets/shot1.mp4
```

For the other shots, change the clip and the source in-point (`-ss`).
- The collage tiles use the same chain, with `scale=522:942:force_original_aspect_ratio=increase,crop=522:942` in place of the push-in.
- The board shot uses a `zoompan` toward the "Day 2" pill, with a `boxblur` over the browser bar.

**Music**

```bash
ffmpeg -ss 29 -t 14 -i "<song>.mp3" -c:a aac -b:a 256k assets/music.m4a
```

## 8. Ideas for the next cut

- Film a **3 s close-up of the board** so "Day 2" is sharp.
- A **series**: "DRT Day 3, Day 4…" using the same template; only the board shot and date change.
- A **15 s student testimonial** at the start ("I used to cram the night before…") with word-by-word captions.
