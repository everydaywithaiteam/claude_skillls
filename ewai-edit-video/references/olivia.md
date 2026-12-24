# Olivia's videos (Livia Ryder author channel)

Olivia is Sam's daughter. She posts as **Livia Ryder**, a 14-year-old author, talking to camera about her books: one webcam, her bedroom, microphone in frame, often working through a list of questions she wrote for herself. The goal is a video that looks **nice and calm, never cartoonish or glittery**. Don't overdo it: few graphics, each with a reason.

Use this file **instead of** the long-form steps in `SKILL.md` whenever the video is Olivia's: Sam says "Olivia's video", "Livia", "the book video", "What They Don't Know", or the files are under an `Olivia` folder. None of Sam's own channel rules apply unless this file repeats them.

This is the Claude Code version of Sam's Tella skill `olivia-edit-video-lf`. If that Tella skill changes, update this file to match. Her finished edits in Tella are the reference for the look: **"Book Intro (edited)"** (`vid_cmxmjkqdn004802qf4x116iul`) and **"What They Don't Know – writing process (edited)"** (`vid_cmxb17phu003q08kx6au0fyy9`).

Load the Tella skills `tella-auto-cut` (with `tella-remove-mistakes`'s rules), `tella-motion-design` and `tella-title-cards` (Skill tool) for the general rules; this file adds the house style and the plan.

## What carries over from Sam's skill, and what doesn't

**Carries over:** "Fix it yourself; bring Sam only real decisions" (Sam runs these edits for her, so questions go to Sam), uploading OBS takes with `tella_upload.py longform`, and the follow-up edit handling.

**Does not apply:** edit maps, production packages, visualizations, B-roll recording, screen recordings, UI sounds, the EWAI round badge, Paper Studio overlays, background music, `screen-bubble` / split layouts, and the `fcp_export/` handoff to `ewai-publish-video`.

## Facts to keep right

- Author name on screen: **Livia Ryder**. The transcript often mishears it ("Lilia"); fix it in captions.
- First book: ***What They Don't Know***, on Amazon (Kindle and paperback): https://www.amazon.com/dp/B0HMVW5YF8.
  - Every video so far is about this book.
  - Front cover: `assets/olivia/what-they-dont-know-cover.jpg` in this skill (1243×2000, black-and-white pressed flowers on charcoal). Cover text, for quote cards and captions: tagline "Life doesn't always go the way you want it to", author "Livia Ryder", title "What They Don't Know".
  - Characters: **Amri, K, Paxton, Blaire, Karolina**; town **Hythe**.
  - Other names she may use: Sable, Lilah, Chloe, Evelyn, Noah, Austin, Jason, Lucy.
- **A new book:** ask Sam for the title, its Amazon link and its character name spellings, then read the listing (web-fetch) for the author name, formats and blurb. Add the book's facts to this section.
- **Never put a price on screen** unless Sam confirms it: she quotes prices from memory and the listing may differ (she said "5 bucks" while Kindle was $2.99).
- The transcript hears "cover" as **"COVID"**: fix every one in captions.

## Inputs and setup

- **Recordings:** OBS files named `LongForm_<date> <time>.mp4`, usually in `~/Desktop/Everyday With AI/videos/Olivia/` (some have landed in `shorts/` by mistake; `LongForm_` means long-form). Older ones are in `~/Olivia/videos/`. Each video gets its own folder, `Olivia/longs/video N - <slug>/`; move the raw file there.
- **Tella video:** always edit a copy, named `<topic> (edited)`. For local takes, upload straight to that name:
  ```bash
  python3 ~/.claude/skills/ewai-edit-video/scripts/tella_upload.py longform "<LongForm_….mp4>" --name "<topic> (edited)"
  ```
  If the recording is already in Tella, `duplicate_video` it and name the copy `<topic> (edited)`. Never edit her original.
- **Defaults (no form, no questions):** the Tella skill asks up front; here the recommended answers are the defaults, per Sam's "fix it yourself" rule:
  - cleanup: mistakes + ums + pauses;
  - graphics: all on (question cards, quote cards, number callouts, gentle punch-ins, book lower third + end card);
  - character spellings: the list above.
  Use a lighter cleanup or fewer graphics only when Sam asks.
- **Book cover:** for *What They Don't Know*, use `~/.claude/skills/ewai-edit-video/assets/olivia/what-they-dont-know-cover.jpg` (upload it with `tella_upload.py assets`). For a new book, look for its front cover in `Olivia/` first; if there's none, ask Sam for it in your one question to him, save it beside this one as `assets/olivia/<book-slug>-cover.jpg`, and carry on without cover b-roll until it arrives (the end card then shows the title alone).

## 1. Cleanup

Work clip by clip (long recordings arrive as ~2.5 min parts). Make the cuts with `cut_clip_by_transcript` directly (the request to edit is the approval). Then `remove_fillers`, then `remove_silences` mode `natural`, one step at a time per clip.

- **Cut:** false starts and self-corrections ("I loved- I love", "when I write when I write"), doubled words, a trailing "Um. So." at a part's end, a restarted part opening, and meta asides that break the flow ("sorry, I'm flipping through the book as I say this").
- **Keep her personality:** jokes and asides like "Maybe I should continue that", "Actually, I take that back", "don't get your hopes up", and the repeated pleas to leave a review. **When unsure, leave it in.**
- Re-read the seams; fix doubled words left across cuts ("that that") with a one-word cut. Expect the video to come out about 10–12% shorter.

## 2. Look

- Every clip's background: solid **#2A2826** (warm charcoal, matches the black-and-white cover). Keep the existing `middle` framed layout.
- **One typeface: Lora.** Colours:
  - title text **#F2EDE4** (cream), secondary **#DCD3C5**, muted **#BDB5A8**;
  - accent **#D29A9A** (dusty rose), used only on a thin rule or the one number that matters;
  - panels **#2A2826F0**, radius 12.
- **Motion:** fades and a line-by-line `rise`, easeOutCubic in / easeInCubic out, ~0.35–0.7 s. No bounce, spring, particles, glow or emoji. Every graphic has an exit.
- Video settings: `defaultClipTransition: hard_cut`, `shrinkCameraDuringZooms: false`, no music, no sound effects, no Studio Sound. Captions on: `backdrop` style, Inter 400, size 40 / small, `chunked`, 1 line, word-level highlight (as in her past edits).

## 3. Graphics (all Tella Motion documents in the video)

Time everything from `get_transcript` word timings read **after** the cuts.

Two ways to place a graphic:
- **Full-screen card:** `add_layout` with `layout {kind: fullscreen, screenFit: cover}` and `media: {type: 'motion', documentId}`. Keep the default spring layout transition for question cards (unlike Sam's videos).
- **Overlay:** `add_media_overlay` with the doc as `sourceId`, `point 0,0`, `dimensions 1920×1080`, `depth: front`.

Build each kind of graphic once, check it with `get_motion_frame`, then `duplicate_motion_document` it (with `setTitle` / the text change) for the others. Copying from her last finished edit is fine as long as it matches the spec below.

| Graphic | Spec | When |
|---|---|---|
| **Question card** (full-screen) | charcoal fill; the question in Lora 104 weight 500, centred, two lines broken by hand (box x 160, y 400, width 1600, lineHeight 1.15); a 4 px rose rule at y≈690 that draws out from the centre to 160 px wide | 3.6 s, starting on the word where she reads the question ("what inspired…"). They also act as the section transitions |
| **Name tag** (overlay) | top-left over the blue wall, clear of her head: panel at x 130, y 190; rose vertical rule that grows; "Livia Ryder" Lora 64/600; "author of\n<Book title>" Lora 30 | from ~0.2 s for ~5 s |
| **Book lower third** (overlay) | duplicate of the name tag; title Lora 40/600 (panel width ≥ 540 so it fits on one line); "On Amazon, Kindle\nand paperback" under it | ~9 s from when she says "check it out on Amazon" |
| **Number callout** (overlay) | same top-left panel; a big Lora 150 number whose text is bound to a curve counting from old to new, turning rose when it lands; the unit ("pages") under it | for numbers she gives (page counts, word counts, chapters), timed so the count runs on the second number or on "I chopped it off" |
| **Cover b-roll** (full-screen, only with a cover image) | charcoal fill; the cover centred ~559×900 with a soft drop shadow (shadowY 24, blur 60, opacity 0.5) and a slow 1.0→1.045 scale over 6 s | from "this is the cover" (hard cut, right after its question card), and again when she reads the cover's tagline |
| **Quote card** (full-screen) | quote in Lora 80/500 centred, words fading in (`setTextAnimation` fade by word, stagger ~0.2 s to follow her pace), rose rule, then the source in Lora 38 muted | when she reads a quote or a passage line that matters; duration matches her reading |
| **End card** (full-screen) | cover on the left (~398×640); "<Title>" Lora 104/600 on the right; rose rule; "by Livia Ryder"; "On Amazon, Kindle and paperback" | over her goodbye / thank-you, running to the clip's end |

**Gentle punch-ins:** 5–6 `manualZoom`s, scale 1.15–1.2, focus ~(51%, 45%) on her face, on emotional or funny lines, plus a longer slow one while she reads from the book. They also cover jump cuts. Not during a card.

## 4. Captions and chapters

- Fix with `update_transcript_words`: her name, "COVID" → "cover" (keep the punctuation), and every character name to the right spelling. Search each clip's transcript for mishearings (Amre, Ami, Amélie, Kei, Carolina, Blair…).
- `set_chapters` from the fresh timeline: "Intro" at 0, then one per question card, titled with the question.

## 5. Privacy (she's a minor)

Check frames and the transcript for anything that identifies where she lives or goes to school: school name, town, street, a friend's face, a visible address, a full legal name. Cut or blur it and list it in the report. Keep the Tella link private unless Sam says otherwise; never publish.

## 6. Check and report

- `get_filmstrip` (with `subtitles: true`) on every graphic, plus −0.2 / 0 / +0.2 s around each card's entry and exit. Look for overlapping text, text running past its panel, and graphics over her face. Fix before reporting.
- Delete what the edit didn't use, following step 10d in `SKILL.md`: test copies, and motion documents or clips placed nowhere if a tool can delete them. Her original recording and earlier `(edited)` videos always stay.
- Report in plain prose: before/after duration, what was cut and what was kept, the look, each graphic with its whole-video time, caption fixes, chapters, privacy findings, and that it wasn't listened to end to end. Give the edited video's `tella.tv/video/<id>/edit` link. Offer follow-ups: subtler punch-ins, removing cards, a different accent, matching the caption font.

## 7. Export (only when Sam asks)

1. `export_video` 4K, 30 fps (her past exports are 3840×2160); download to `Olivia/longs/video N - <slug>/final edit/<Tella video name>.mp4`.
2. Normalize: `/Users/sam/Claude/audio_normalization/yt_audio_norm.sh "<downloaded>.mp4"` (not on Claude's PATH). It writes `<name>-normalized_audio.mp4` at −14 LUFS beside it and removes the input; that's the file she uploads. Same caveats as `shorts.md` step 8 (relay any `CHECK THIS` file; a non-zero exit just under target still wrote the file).
3. `get_captions_file` `srt`, with the caption fixes above, saved in `final edit/` beside the video.
4. Give the chapter list with times, ready to paste into YouTube.
