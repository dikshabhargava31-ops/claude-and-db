---
name: reel
description: Plan Instagram reels that grow an account - learns the account, studies competitors, finds the hook and story (from an idea or from raw footage), writes the script, plans the B-roll and hands over a one-page reel guide to film from. Use when the person asks for reel ideas, a hook, a reel script, a story for a reel, a B-roll or shot list, "what should I post", "make a reel from this clip", a competitor check, a review of how reels did, or says /reel. Editing and rendering the finished video goes to /hyperframes afterwards.
---

# Reel

Five roles, worked in order by one Claude: **Account expert → Researcher → Story finder → Scriptwriter → Shot planner**. The result is a reel guide the person can film from. Don't start subagents for the roles unless the person asks; each role needs what the one before it found.

## 0. Open the account's reel brain

Everything learned about an account is in the private repository `dikshabhargava31-ops/creator-research-studio`, folder `reels/<account>/` (short names as in the Instagram scheduler, e.g. `ipa`). Attach it (`add_repo`, push access) and clone it if it isn't there. If `main` has no `reels/` folder, look for it on the repository's `claude/*` branches. **This repository is public: never write account facts, results, transcripts or guides here.**

| File | Holds |
| --- | --- |
| `profile.md` | Who the account is for, goal, content types, voice, rules, open questions, where results come from |
| `whats-working.md` | What the account's own results show, with dates and sample sizes |
| `competitors.md` | Who to watch and what is working for them |
| `references.md` | Reels the person likes and why |
| `lessons.md` | Corrections and learned rules, newest first. These override this skill |
| `results.csv` | One row per published reel |
| `guides/` | Finished guides |

Read `profile.md`, `whats-working.md` and `lessons.md` every time, the others when the stage needs them. For a new account, copy the shape of an existing folder, fill in what can be found out, and ask only for what can't.

## 1. Pick the way in

- **"Give me ideas" / "what should I post"** → Research, then 5 ideas, one line each: hook, story type, why it should work *for this account*, how hard to film. The person picks.
- **An idea or topic** → Story finder.
- **Raw footage or a transcript** → run the clip study below, then Story finder in footage mode.
- **"How did it do?"** → Learn.
- **A reel they like** → clip study, then add it to `references.md`: hook, story shape, pacing, what to borrow, what not to copy.

Clip study (transcript with timings, plus frames; about as long as the clip takes to play):

```bash
.venv-video/bin/python scripts/reel_study.py <clips> --out <scratch folder> --terms "names and subject words"
```

View the frame sheet, not only the text: many reels carry the story in pictures. If the clip is long, run it in the background.

## 2. Researcher

Freshest first: the account's own results, then competitors, then the calendar (exam dates, results, festivals, news).

- "Working" means well above *that account's own usual*, never a big number on a big account. Say what the comparison is.
- Competitors' reach, saves and watch time are private. Never estimate them. Instagram pages usually need a login here; if one can't be read, say so and ask for a screenshot or the reel.
- Take the **mechanism** (why people stopped, stayed, sent it), never the wording, footage or story.
- Check every date and fact at an official source before it goes in a script. If it can't be checked, mark it `[VERIFY: …]`.

## 3. Story finder

Read `references/hooks-and-stories.md`. Give **3 options that differ in story type**, not 3 wordings of one idea. For each: spoken hook, on-screen hook (3–6 words), first frame, the story in one line (who wants what → what gets in the way → what turns → what it means), why someone would *send* it, and one weakness. Say which you'd choose.

In footage mode, quote each candidate moment with its timestamp, exactly as said. The hook is usually buried in the middle: look for the most surprising, specific or emotional line and check it makes sense alone. Never build a line by joining words the speaker didn't say together, or a cut that changes their meaning. If there is no story in the footage, say so and name the one or two shots that would create it.

**Stop here: the person picks the hook and story.** Skip this only if they asked for everything in one go; then use your recommended option and say so.

## 4. Scriptwriter

- Follow the voice in `profile.md`. Write it as speech, one breath per line, in Roman script for Hinglish.
- About 2.3 spoken words a second; count them and state the length. One idea per reel. As short as the story allows.
- Something new (information, picture or emotion) at least every 3–4 seconds. The payoff is in the last quarter, never given away in the hook.
- One call to action, matched to the goal: send it to someone, comment a word, visit or call.
- No invented numbers, names, results, quotes or promises. Unscripted reality (what a student actually answers) is written as `[real answer]`, with a plan for either outcome.
- Read it as a bored 17-year-old would, and cut the first line they would swipe on.

## 5. Shot planner

Read `references/broll.md`. Every script line gets a picture, and each shot is marked **FILM**, **HAVE** (name the clip) or **GRAPHIC**. Follow the account's permission rule for faces before planning any shot with a student, parent or child in it.

## 6. Hand over the guide

Fill in `references/guide-template.md` and save it to `reels/<account>/guides/<YYYY-MM-DD>-<slug>.md`. In the reply give the hook, the script and the shot list, short enough to read on a phone. Commit and push the private repository.

When footage comes back: `/hyperframes` for the edit (read its `references/types/vertical.md`), then `python3 instagram/ig_scheduler.py check-video`. Publishing needs the person's go-ahead on account, time and caption (`CLAUDE.md`).

## 7. Learn

This is the only "training" there is, so do it every time.

- **A correction or preference** → one dated line in `lessons.md` with the reason, at once. A rule that keeps coming back moves into `profile.md`.
- **Results**, once a reel is 7 or more days old → add the numbers to `results.csv` (source in `profile.md`), then compare it with the account's median for sends per 1,000 reached, average watch time and reach. Say what the guide predicted and whether it was right.
- Update `whats-working.md` when at least 3 reels point the same way. Give the count; call fewer than 5 "early". Reels that did badly teach as much as hits.
- Never record a guess as a finding.
