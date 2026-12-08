# Hero assets: shot list, prompts and how to drop them in

The hero currently scrubs through 150 **placeholder** frames (labelled "PLACEHOLDER"). This file is everything you need to make the real ones in Higgsfield (or any image + image-to-video tool) and swap them in.

The story has one hero object, and the camera never leaves it: **an open study notebook on a wooden desk.** Four stills (keyframes A to D) become three clips (A→B, B→C, C→D), and the clips become one image sequence.

| Beat | Headline on the page | Keyframe | What the viewer sees |
| --- | --- | --- | --- |
| 1 | Learn it from the people who teach it. | **A** | A clean, empty ruled notebook page; the camera slowly pushes in |
| 2 | Notes you keep coming back to. | **B** | The page is filled with neat handwritten notes |
| 3 | Then test yourself. | **C** | Red-pen ticks appear beside each answer; the camera starts to rise |
| 4 | Know exactly what to fix. | **D** | Straight top-down view of the finished, marked page; evening light |

The score dial (7/10) and the day-to-night sky are drawn by the page on top of the frames, not baked into the images. Keep the top-right of keyframe D calm so nothing competes with them.

## 1. The style lock (paste this into every prompt)

> Photorealistic product photograph. One open hardbound school notebook with cream ruled pages and a thin red margin line, lying slightly angled on a warm light-oak desk, centred in the frame. A plain uncluttered background that falls off to soft warm cream. Soft overcast daylight from the upper left, gentle soft contact shadow under the notebook. Shallow depth of field, calm and premium, natural colours. No other objects, no hands, no people, no logos, no text overlays. 16:9, 4K.

Keep the **same notebook, desk, background and light** in every image. If your tool supports a reference image, give it keyframe A for B, C and D.

## 2. Keyframe prompts

**Keyframe A: empty page (beat 1)**
> [style lock] The notebook is open to a clean, unused ruled page. Camera at a three-quarter view about 35° above the desk, medium distance, the notebook filling about half the frame width.

**Keyframe B: notes written (beat 2)**
> [style lock] Same notebook, same camera angle, camera pushed in about 12%. The right-hand page is filled with neat blue-ink handwritten study notes in an Indian school hand: short headings, ruled two-column journal-entry tables (Dr. and Cr.), a few underlined lines. Handwriting looks real but does not need to be readable.

**Keyframe C: checked (beat 3)**
> [style lock] Same notebook and notes as before. Neat red-pen tick marks beside each answer, and a small red score written at the top corner of the page. Camera raised to about 70° above the desk, looking down at the page.

**Keyframe D: top-down, evening (beat 4)**
> [style lock] Same notebook, notes and red ticks, seen from directly above (perfect top-down, page square to the frame). The light is slightly warmer, like early evening. Leave clear empty desk space on the right of the frame.

> **Known risk:** image models often garble handwriting and numbers. Ticks and believable "unreadable" handwriting come out fine. If a frame shows nonsense words that look like real text, regenerate it or ask for "handwriting too small to read". Never rely on words inside the image: all real copy is page text.

## 3. Clip prompts (image-to-video)

Each clip **starts on the last frame of the previous clip** and **ends on the next keyframe**. 5 seconds each, 24 fps, no cuts.

**Clip 1: A → B** (start image: A, end image: B)
> The camera pushes in very slowly. Blue-ink handwriting appears on the empty page line by line, as if being written by an unseen pen, from top to bottom. No hand visible. The notebook and desk stay perfectly still. Soft daylight, realistic motion.

**Clip 2: B → C** (start: last frame of clip 1, end image: C)
> The camera rises smoothly and slowly from a three-quarter view toward an overhead view. Red-pen ticks appear one by one beside each answer, top to bottom. No hand visible. Nothing else moves. Realistic, calm motion.

**Clip 3: C → D** (start: last frame of clip 2, end image: D)
> The camera finishes rising to a perfect top-down view and settles. The daylight slowly warms toward early evening. Nothing else changes. Static, calm, realistic.

## 4. Turn the clips into frames

Put the three clips in `hero-story/raw/` as `clip1.mp4`, `clip2.mp4` and `clip3.mp4` (that folder is git-ignored), then run from the repository root:

```bash
bash hero-story/scripts/extract-frames.sh
```

It joins the clips, drops the duplicate frame at each join, takes 10 frames a second (about 150 frames), and writes WebP frames at 1600 px wide (desktop) and 800 px wide (mobile) into `hero-story/hero-frames/`. Then set `frames.count` in `hero-config.js` to the number it prints.

Doing it by hand:

```bash
ffmpeg -i joined.mp4 -vf "fps=10,scale=1600:-2" -c:v libwebp -quality 78 hero-story/hero-frames/desktop/f_%04d.webp
```

```bash
ffmpeg -i joined.mp4 -vf "fps=10,scale=800:-2" -c:v libwebp -quality 72 hero-story/hero-frames/mobile/f_%04d.webp
```

### If you'd rather scrub a video than frames

Frames on a canvas are smoother on phones, so the page uses them. If you ever switch to a `<video>`, re-encode it so every frame is a keyframe, or scrubbing stutters:

```bash
ffmpeg -i joined.mp4 -an -c:v libx264 -g 1 -keyint_min 1 -sc_threshold 0 -crf 20 -pix_fmt yuv420p -movflags +faststart hero-scrub.mp4
```

## 5. Checklist after dropping in real frames

- `frames.count` in `hero-config.js` matches the number of files in each folder.
- `f_0001.webp` (keyframe A) is the image that paints first; it's preloaded in `index.html`.
- The last frame looks right on its own: it's the still shown to people who turn off motion.
- Update the `alt` text on `.object-img` in `index.html` if the object changes.
- Check the page edges: the frame fades into the page colour through a soft oval mask (`.object` in `hero-story.css`). A frame background close to cream blends best.
