---
name: ewai-create-thumbnails
description: Make three finished 4K YouTube thumbnails for an Everyday With AI long-form video, ready for YouTube's Test & Compare, from the video's production package, real recordings and Sam's own headshots. Picks three different ideas, cuts Sam out of a recent photo without altering the person's face, generates photographic backgrounds through the ChatGPT app's Codex tool, lays the thumbnails out with real screens and tool logos, puts them on a private Claude Design canvas for hand edits, and saves thumbnail_1..3.png into yt_production_package_vN for ewai-publish-video. Use when Sam wants thumbnails made, redone or changed ("make the thumbnails for video 20", "redo thumbnail 2", "try a different color"). ewai-edit-video runs it automatically at export, and ewai-publish-video when a package has no thumbnails. Not for Shorts covers or the written concepts alone, which ewai-create-yt-script-package writes.
---

# Create thumbnails

Three thumbnails per video, each a different idea. They should look like they come from the same channel, not like the same design three times.

`T` below is `python3 ~/Claude/skills/ewai-create-thumbnails/scripts/thumbs.py`. Each command has `--help`.

## Rules that don't bend

- **Sam's face is the real photo.** Cut it out and light its edge, nothing else. Never regenerate, retouch, mirror or change the expression, and never send a photo to an image generator. Only text descriptions of empty backgrounds go to Codex.
- **Everything shown is true.** Numbers, screens and results come from the video. If text on a real screen is too small, it may be retyped larger with the same words; tell Sam when you did.
- **No cartoon look.** Photographic backgrounds with depth, no illustrated people, no flat color walls.
- **Use the tool's logo** when the video is about that tool. Unaltered, one per thumbnail, or both when the video is about two tools working together.
- **Private things stay out:** check screens for emails, private names, URLs and notifications.
- Never overwrite thumbnails already in a package without asking.

## Automatic runs

`ewai-edit-video` runs this skill at the end of an export, and `ewai-publish-video` runs it when a package has no thumbnails. Then don't stop to ask Sam anything: choose the ideas, photos and colors yourself, finish all the steps, and hand back the preview, the recommended thumbnail and the canvas link for the caller's report. If the package already has thumbnails, stop and leave them. If one step can't be done (Codex at its limit, no canvas tools), use the fallback given in that step and say so.

## 1. Find the ideas

Read the newest `yt_production_package_vN/`: `upload_metadata_vN.md` (title, `## Thumbnail concepts`) and `production_script_vN.md`. Treat the concepts as a starting point: they were usually written before recording. Look at real frames from `yt_screen_recordings_vN/`, `yt_video_vizualizations_vN/` and the export in `fcp_export/`, since real material usually gives a stronger idea.

Pick three ideas that would attract different viewers, for example the result, the surprise and the problem. For each:

- **Headline:** 1 to 3 words, 4 at most. It adds to the title and never repeats it. It is true, and it doesn't give away the answer if the title asks a question.
- **One thing to look at** besides Sam: a real screen, a score, a before and after.
- **Layout** from the table below.
- **Expression** that fits the story: calm or smiling for a tutorial or a win, thinking or crossed arms for a doubt or a test. Avoid shocked faces; none of the 36 top thumbnails studied used one.

If there is no recording yet, say that the thumbnails can only show planned material, and offer to wait.

## 2. Set up and choose photos

```bash
T new "<video folder>"                      # makes and prints yt_thumbnails_vN/, the working folder
T photos --video "<video folder name>" --sheet <scratch>/photos.jpg
```

Look at the sheet. Newest session is listed first. Choose from the newest session unless nothing in it fits, and tell Sam when you use an older one. Skip photos marked USED (within the last 5 videos). While the library is too small for that, reuse the one used longest ago. Use three different photos.

Read `history.json` in this skill folder too: don't repeat the previous video's layout and palette pairs.

## 3. Backgrounds

One call makes all three at once, in about a minute:

```bash
T background "<working folder>" 'name1=description' 'name2=description' 'name3=description'
```

Describe an empty place, its light, its color and where it must stay clear. The script adds the rules on realism, people and text. The three need clearly different colors: at least one bright, not three dark ones. Look at every result and redo any that isn't believable.

For a laptop, ask for it "photographed perfectly straight on so the screen is an exact upright rectangle", the part of the frame it fills, and a screen that is "one flat uniform pure chroma green (#00FF00) with no reflections". Then:

```bash
T laptop <folder>/desk.png <folder>/laptop.png    # prints where the screen content goes, behind the laptop image
```

If Codex is signed out or at its limit, tell Sam. Until then, reuse a background from an earlier video's working folder. Don't fall back to a flat color.

## 4. Cut out Sam

```bash
T person "121926/photo.jpeg" <folder>/sam_1.png --right '#5fd8ff' --left '#3f9dff' --warmth 0
```

Match the edge light to the background's own light on each side. For a bright scene use `--strength 0.6 --contrast 1.02`. Warm room: `--warmth 0.04`. Blue or violet room: `0`. When it prints a NOTE that the photo crops an arm, that side must run off the thumbnail.

## 5. Lay out

Write `1.html`, `2.html`, `3.html` in the working folder. Each is a fragment for a 1920×1080 frame: inline styles only, images by bare file name, exactly one `<h1>` holding the headline, every tag closed. Start from the closest example in [references/layouts/](references/layouts/) and change it to suit:

| Layout | File | Good for |
|---|---|---|
| Laptop with a real screen | `laptop.html` | demos, tutorials, "does it work" |
| Before and after | `before-after.html` | a visible change |
| Circled detail | `circled-detail.html` | a surprise in a real screen |
| Scoreboard | `scoreboard.html` | tests with real numbers |
| Struck-out words | `struck-words.html` | opinions, "stop doing this" |
| Two logos joined by arrows | `two-logos.html` | two tools working together (the one case for two logos) |
| Labelled example | `labelled-example.html` | who or what made each part of a real result |

A new layout is welcome when none fits. Save it there once Sam likes it.

What makes these work:

- Inter Tight 900, one word in the accent color. One-line headlines run about 175 to 215px, two-line about 220 to 330px. A one-line headline of 13 or more characters next to Sam needs about 145 to 170px, or two lines.
- Sam is 1050 to 1150px tall, head fully in frame, bottom running off the edge. His head may overlap a letter's edge, but every word must stay readable.
- He points or looks toward the main thing. Vary the side he stands on.
- Layers: background, screen or card, Sam, logo. Cards tilt 3 to 5 degrees and have a shadow.
- Keep the bottom right corner (about 200×100px) free of anything important. YouTube prints the length there.

## 6. Render and look

```bash
T render "<working folder>"      # thumbnail_1..3.png at 3840x2160 plus preview.jpg, a few seconds
```

It stops if a headline runs past the edge. Then look at `preview.jpg` yourself, large and at the two phone sizes: headline readable at the smallest size, nothing covering a word or his face, no stray half-words from a cropped screen, no arm cut in mid-air, light matching the scene, three clearly different thumbnails. Fix and render again until it's clean.

## 6b. Independent check

You made these, so you see what you meant. Have someone else grade them, before the canvas and before Sam sees them. Automatic runs do this too.

1. `T evidence "<working folder>" --out <new scratch folder>` lays out the three finals at full and phone size, the title, the official logos, and the captions and frames of the finished video. Seconds, and it only reads.
2. Start one `ewai-checker` agent with only this: "Evidence folder: <folder>. This is a set of three YouTube thumbnails for one video. Answer every question for the set. In Where, name the thumbnail number instead of a time." Add no history, no reasons and no opinion.
3. Look at each NO yourself. Overturn one only with evidence from the thumbnail or the video, and tell Sam which.
4. Fix the confirmed faults, render, and check once more with a new folder and a new agent. **Two rounds at most.** Then report what's left.
5. Save each round as `<video folder>/edit_checks/<date>_thumbnails_round<N>.md`: the checker's table as it came, then what you confirmed, overturned and fixed.

The questions are in [thumbnail-checks.md](thumbnail-checks.md). **Only Sam changes that file.** If a question gives a wrong answer, suggest new wording to Sam.

If Sam moves things on the canvas later, run it again on the new finals, but don't undo Sam's choices: report the NOs and let Sam decide. If the agent type isn't found, say the check didn't run. Never grade them yourself instead.

## 7. Claude Design canvas

So Sam can move and retype things by hand. Private to Sam's account.

1. `create_from_type` with the Design type (`list_types` finds it) and the title "Video NN thumbnails". Follow the instructions it returns.
2. `T canvas <folder>` lists the images. Upload them with `upload_asset`, and save `{"file.png": "/_blob/…"}` as `urls.json` in the working folder.
3. `T canvas <folder> --urls <folder>/urls.json --title "Video NN thumbnails"` writes the files and prints the `publish_files` entries.
4. Check that the canvas looks like the preview.

If these tools aren't available, skip this step and say so. When Sam edits the canvas, read the artboards back, copy the changes into `1.html` to `3.html`, and render again, so the finals match the canvas.

## 8. Finish

Write `plan.json` in the working folder, recommended thumbnail first:

```json
{"thumbnails": [{"headline": "STILL WORKS?", "layout": "laptop", "palette": "night blue + cyan",
  "photo": "121926/smiling - poiting to the right.jpeg", "why": "one line"}]}
```

```bash
T finish "<working folder>"
```

This copies the three finals into the newest package folder and records the photo, layout and palette. If the package already has thumbnails, it stops: ask Sam, then add `--replace`, which moves the old ones into the working folder.

In `upload_metadata_vN.md`, update `## Thumbnail concepts` with the final headlines, and drop every "pending" note about thumbnails in the file, including the one under `## Upload settings / checklist`.

Then show Sam `preview.jpg` and tell them: the check's result (passed, fixed, still open), which one to upload first and why, the best rival for the A/B test, the canvas link, and any screen text you retyped. Test & Compare can only be started in YouTube Studio on a computer.
