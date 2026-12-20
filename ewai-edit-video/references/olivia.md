# Olivia's videos (Livia Ryder author channel)

Olivia is Sam's daughter. She posts as **Livia Ryder**, a teen author, about her book *What They Don't Know* (and later books). Her videos are long-form, talking to camera, answering a few questions about her book or writing. Her style is **calm, bookish and simple**, far less elaborate than Everyday With AI.

Use this file **instead of** the long-form steps in `SKILL.md` whenever the video is Olivia's: Sam says "Olivia's video", "Livia", "the book video", "What They Don't Know", or the files are under an `Olivia` folder. None of Sam's own channel rules apply to her videos unless this file repeats them.

This section grew out of the Tella skill `olivia-edit-video-lf` (Sam's personal Tella skill library). Her two finished edits in Tella are the reference for the look: **"Book Intro (edited)"** (`vid_cmxmjkqdn004802qf4x116iul`) and **"What They Don't Know – writing process (edited)"** (`vid_cmxb17phu003q08kx6au0fyy9`). When a detail here is unclear, open one of them with `get_timeline` and copy what it does.

## What carries over from Sam's skill, and what doesn't

**Carries over:**
- "Fix it yourself; bring Sam only real decisions." Sam runs these edits for her; questions go to Sam.
- Content cleanup (step 2 of `SKILL.md`): retakes, false starts, stumbles, fillers, `remove_silences` natural, the gap sweep. There are no prompter labels to cut, but she may say notes to herself ("wait, let me redo that"): cut them whole.
- Uploading OBS takes with `tella_upload.py longform`.
- Follow-up edit handling (timestamps, seams).

**Does not apply:** edit maps, production packages, visualizations, B-roll, screen recordings, UI sounds, the EWAI round badge, Paper Studio overlays, background music, layouts like `screen-bubble` / splits, and the `fcp_export/` handoff to `ewai-publish-video`.

## Inputs

- **Recordings:** OBS files named `LongForm_<date> <time>.mp4`, usually in `~/Desktop/Everyday With AI/videos/Olivia/` (she has dropped some into `shorts/` by mistake; go by the name, `LongForm_` is long-form). Older ones are in `~/Olivia/videos/`. Each video gets its own folder: `Olivia/longs/video N - <slug>/`. If the raw file isn't in one yet, ask Sam for the video number and slug only if you can't tell from the content, then move it there.
- **No script.** The structure comes from what she says: she introduces herself, then answers a handful of questions. Find the questions in the transcript.
- **Tella video:** name it `<Title> (edited)`, e.g. "Book Intro (edited)". Upload with:
  ```bash
  python3 ~/.claude/skills/ewai-edit-video/scripts/tella_upload.py longform "<LongForm_….mp4>" --name "<Title> (edited)"
  ```

## The look

| Setting | Value |
|---|---|
| Canvas | 1920×1080, clips are `basicSubject` |
| Background | solid charcoal `#2a2826` (`update_clip` `background`) |
| Base layout | `{kind: middle}`: Olivia framed in the middle of the charcoal frame |
| Fonts / colours on cards | **Lora** serif, off-white text, **dusty-rose** accent line |
| Captions | on: `backdrop` style (black 75% backdrop, white text), Inter 400, size 40 / small, `chunked`, 1 line, word-level highlight on |
| Music, sound effects, Studio Sound | none |
| `shrinkCameraDuringZooms` | false |
| `defaultClipTransition` | `hard_cut` |
| `layoutAnimationStyle` / `zoomAnimationStyle` | `moderate` (her card sections ease in; leave them as Tella makes them, don't force `hardCut` like Sam's) |

## The elements (all Tella Motion documents)

Every graphic is a Tella **motion document**. Don't design new ones from scratch: **`duplicate_motion_document` the matching card from her last edit and change only the text**, so every video looks the same. Check each with `get_motion_frame` after editing.

| Element | How it's placed | When / how long |
|---|---|---|
| **Name tag** | full-frame motion overlay (`point 0,0`, 1920×1080, `depth: front`, `hard_cut`) | from 200 ms, ~5 s. Text: "Livia Ryder" + "Author of *What They Don't Know*" |
| **Question card** | time-ranged layout `{kind: fullscreen, screenFit: cover}` with the motion doc in the `screen` slot | at the start of each topic, 3.6 s (up to 6 s for a long question). The question as she'd ask it: "What's the story about?" |
| **Number callout** | full-frame motion overlay | when she says a number worth seeing ("3 years ago", "60,000 words"), ~4.5 s. At most one per minute |
| **Book lower third** | full-frame motion overlay | the first time she names the book, ~9 s |
| **Book cover b-roll** | fullscreen layout with the cover | when she describes the cover or says where to get it, 4–6 s |
| **Quote card** | fullscreen layout, Lora quote in curly quotes + a small caption under it | when she reads a line from the book or its tagline ("Life doesn't always go the way you want it to."), 4–6 s |
| **End card** | fullscreen layout | the last ~6–8 s, over her sign-off |

Keep it sparse: one name tag, one lower third, a question card per topic, a couple of callouts and quotes at most. The camera shot of Olivia is the video.

## Punch-ins

Gentle `manualZoom` on her face for emphasis, not for reading anything:
- `focusPoint {xPct: 51, yPct: 45}`, `scale` 1.15–1.2, smooth in and out (`hard_cut` intro only when it starts right on a cut);
- 2–9 s each, on a line she leans into (a reveal, a joke, a strong opinion), roughly one every 30–60 s;
- never during a card or overlay.

## Chapters

`set_chapters`: "Intro" at 0, then one chapter per question card at the card's start, titled with the question. YouTube needs at least 3 chapters of 10 s or more.

## Captions

She reads the book's names and her own name; Tella mishears them. Fix in the transcript (`update_transcript_words`) against: Livia Ryder, *What They Don't Know*, her characters' names as she spells them on the cover or in earlier `.srt` files in `Olivia/longs/`. Keep her own wording; don't polish a teenager's voice into an adult's.

## Privacy (she's a minor)

Before finishing, check frames and the transcript for anything that identifies where she lives or goes to school: school name, town, street, a face of a friend, a visible address or a full legal name. Cut or blur it and list it in the report. Keep the Tella video's link private unless Sam says otherwise; never publish.

## Export (when Sam asks)

1. `export_video` 4K, 30 fps (her past exports are 3840×2160), download to `Olivia/longs/video N - <slug>/final edit/<Tella video name>.mp4`.
2. Normalize: `/Users/sam/Claude/audio_normalization/yt_audio_norm.sh "<downloaded>.mp4"` (not on Claude's PATH). It writes `<name>-normalized_audio.mp4` at −14 LUFS beside it and removes the input; that file is the one she uploads. Same caveats as in `shorts.md` step 8 (relay any `CHECK THIS` file; a non-zero exit just under target still wrote the file).
3. `get_captions_file` `srt`, cleaned per the rules above, saved in `final edit/` beside the video.
4. Report the chapter list with times, ready to paste into YouTube.

## Report

Short: before → after length, what was cut, the cards and callouts placed (with their text), punch-in count, caption fixes, privacy findings, and anything that needs Sam.
