# Shot layouts and pacing

This reference is shared by the whole Everyday With AI chain. `ewai-create-yt-script-package` picks a layout for every beat and writes it into the `Layout` column of `tella_edit_map_vN.md`. `ewai-create-yt-visualizations` builds each visual to fit the layout it was given, and `ewai-edit-video` builds that layout in Tella. If one of them changes a layout name, rule or Tella setting, it changes this file so the others follow.

The model is Tristen O'Brien's long-form edit: the same handful of framings come back again and again, Sam's face stays on screen for most of the video, and simple facts sit next to him instead of replacing him. We Are No Code cuts every 4–8 seconds. Sam finds that tiring to watch, so this channel holds each picture much longer.

## Pacing

A **shot** is one layout holding on screen. Scrolling or clicking inside a screen recording, a zoom, an overlay appearing or a visualization animating does not start a new shot. A new layout does.

| Rule | Value |
| --- | --- |
| Shortest shot | 8 seconds, about 18 spoken words. The only exception is one quick result flash in the cold open. |
| Typical shot | 12–30 seconds. |
| Average across the video | About 15–20 seconds, so roughly 30–40 shots in a 10-minute video. |
| Longest `camera` shot | About 40 seconds (90 words). Past that, give the next point a split or `viz-bubble`, or an overlay if there is nothing to show. |
| Longest visualization shot | About 30 seconds. If Sam keeps talking over it, switch it to `viz-bubble` or a split for the rest, or cut back to `camera`. |
| Longest screen shot | About 60 seconds. Zooms that follow the action keep it alive in between. |

Word counts assume Sam's pace of about 2.2–2.5 spoken words a second.

- **No ping-pong.** Avoid A → B → A when B lasts under 10 seconds (camera → visual → camera for one sentence). Merge B into a neighbour, move its cue earlier so it covers a full explanation, or drop it.
- **Merge short neighbours.** Two beats in a row that would each run under 8 seconds become one beat.
- **A change has a reason.** Cut when the subject changes: a new item, a result to show, a turn from demo to opinion. Don't cut to "keep it moving".

## Layouts

Each layout has a name the edit map uses. Sam sits on the right by default, as in Tristen's videos.

| Layout | What the viewer sees | Use it for | Coverage it can carry |
| --- | --- | --- | --- |
| `camera` | Sam full frame | Hook delivery, opinions, stories, section turns, the call to action | On camera |
| `screen-bubble` | The screen large on the left (75% wide), Sam in a framed card bottom right | A screen whose text reads at 75% size without a zoom, from a clip that starts at the right moment (Claude's own recordings do), when Sam's face adds something | Screen recording, B-roll |
| `screen-full` | The screen fills the frame, no Sam | Default for screen recordings: anything with small text that needs a zoom, any clip that has to start mid-recording, and dense screens the card would cover | Screen recording, B-roll |
| `viz-full` | The visualization fills the frame, no Sam | Dense visuals the narration walks through: flows of 3+ steps, two-panel comparisons, recaps, source receipts, numbered reveals | Visualization |
| `viz-bubble` | The visualization large on the left (75% wide), Sam in a framed card bottom right | A medium visual Sam keeps talking over for more than about 20 seconds, or one he gives a personal take on | Visualization |
| `split-right` | Visual framed on the left (about 58% wide), Sam in a tall framed card on the right | A simple fact next to Sam while he talks to camera: one stat, a before → after number, 2–3 short items, one quote. Also a small finished result (a file, a chat answer) Sam reacts to | Visualization, Screen recording, B-roll |
| `split-left` | Mirror of `split-right`, Sam on the left | Variety: at most once per section, never for two splits in a row | Visualization, Screen recording, B-roll |
| `split-half` | Edge-to-edge 50/50: visual on the left half, Sam on the right half | Tall, narrow things: a 3–5 line checklist, a short prompt, one big number, a phone-shaped result | Visualization only |

Overlays (topic, card, stat, pop) go on `camera` shots only. A split or bubble layout already has its visual.

### Picking a layout

1. Start from the coverage. On camera is `camera`. Screen recording and B-roll are `screen-full`. Use `screen-bubble` instead only when the text reads at 75% with no zoom and the clip starts at the right moment (on Sam's OBS clips the screen sits in an overlay, which can't be zoomed or started mid-clip; see the Tella table). Use `split-right` for a small result Sam reacts to.
2. For a visualization, ask how much it holds and who carries the beat:
   - Sam's opinion or reaction carries it and the visual is one fact → `split-right` (or `split-half` if the visual is tall and narrow).
   - The visual carries it and Sam explains its parts → `viz-full`.
   - The visual carries it but Sam talks over it for a long stretch → `viz-bubble`.
3. Then check variety:
   - A video of 8 minutes or more uses at least three layouts besides `camera`, `screen-full` and `screen-bubble`.
   - Two visualizations in a row don't share a layout, unless they're a series (one numbered reveal per item keeps one layout, so the series reads as a set).
   - Keep Sam on the same side across a section. `split-left` is a once-a-section change, not an alternation.

### A typical shape

- **Cold open:** the result on screen (`screen-full`, `viz-full` or a split), then the `camera` hook. One flash under 8 seconds is allowed here.
- **Each item of the body:** `camera` with its topic overlay → demo in `screen-full` (or `screen-bubble`) → result in a split or `viz-full` → `camera` for the takeaway. Leave out steps the item doesn't need, and don't run every item in the same order.
- **Recap:** `viz-full`.
- **Call to action:** `camera`.

## How each layout is built

### Visualizations (`ewai-create-yt-visualizations`)

**A visual is never shown cut off.** Whatever the layout, the whole visual must be visible. A visual goes into a cropping layout (`split-half`) only when it was built for it and passed `check_layout_bounds.py`; otherwise the beat uses a layout that shows the whole canvas.

Every visualization stays a 1920×1080 file rendered at 4K. What changes is how big it is shown and what part of it is visible:

| Layout | How it is shown | Content area and density |
| --- | --- | --- |
| `viz-full` | Full frame | The whole canvas, house limits (fewer than 125 visible words) |
| `viz-bubble` | Whole, at 75% size | The whole canvas, house limits |
| `split-right`, `split-left` | Whole, at about 58% size | The whole canvas. At most 3 main elements and about 60 visible words, headline 6 words or fewer, card titles 28px or larger |
| `split-half` | Cropped to its centre column, x 480–1440 (measured on video 19's test) | Only that column, with 48px inside it. One vertical stack, about 40 visible words, headline 5 words or fewer. The corner logo is cropped off |

### Tella (`ewai-edit-video`)

Tested on 2026-12-19 on a copy of video 19 ("LAYOUT TEST – v19 first 4 min"). Sam records long-form in OBS, so in Tella his camera is the clip's own uploaded footage (`layoutSceneType: basicSubject`), not a separate camera track. Tella's own camera layouts (`camera-bubble`, `side-by-side` with the visual in the screen slot) then show the visual with **no Sam at all**, and `cameraStyle` is refused. Build the layouts like this instead. All use `transitionStyle: hardCut`; the 3840×2160 footage is cropped to a portrait card with `crop {left: 1104, right: 1104}`. That is only the starting crop: Sam rarely sits exactly centre frame, so **centre his face in the card every time** (Sam's note on video 22, where he sat at 60%):

1. Get a 1920px `get_clip_frame` in the shot and run `swift ~/.claude/skills/ewai-edit-video/scripts/face_center.swift <frame.jpg>`. Face position across the card, in % = (face x − card left) ÷ card width × 100.
2. Shift the crop by `(face % − 50) ÷ 100 × 1632` source pixels: add it to `left`, take it off `right`, so the two still total 2208. Video 22: 60.4% → `left: 1275, right: 933`.
3. **Leave `subject.point` alone.** Tella keeps the card where it is when the crop shifts; moving the point too slides the card under the visual. Send `layout` and `crop` together in one `update_layout`.
4. **`split-half`** starts uncropped and shows the middle 1920 source pixels, so crop one side only: `(face % − 50) ÷ 100 × 3840` pixels off `left` when his face is right of centre, off `right` when it is left of centre. Video 22: 59.8% → `left: 360`.
5. Check a storyboard of the whole shot. His face must average 45–55% across the card, and the card must not touch the visual. If he moves for good partway through, split the layout there and give each part its own crop.

| Layout | How to build it on an OBS clip |
| --- | --- |
| `camera` | `{kind: fullscreen, style: stretch}`, the base (a 1.15× punch-in) |
| `screen-full` | `add_layout` `{kind: fullscreen, screenFit: cover}` with the recording as `media {type: video, sourceId, startTimeMs: <in-point>, muted: true}` |
| `viz-full` | Full-frame `add_media_overlay` (1920×1080 at 0,0, `depth: front`) |
| `split-right` | `add_layout` `{kind: custom, subject: {point: {x: 740, y: 90}, dimensions: {width: 1600, height: 900}, corners: regular}}` with the crop above (Sam's card lands at x 1200–1880, y 90–990), plus the visual as `add_media_overlay` at `point {xPct: 2.083, yPct: 20.83}`, `dimensions {width: 1120, height: 630}`, `depth: front` |
| `split-left` | The same with the subject at `point {x: -420, y: 90}` (card at x 40–720) and the overlay at `xPct: 39.583` |
| `viz-bubble`, `screen-bubble` | `add_layout` `{kind: custom, subject: {point: {x: 1271, y: 530}, dimensions: {width: 853, height: 480}, corners: regular}}` with the crop above (card at x 1520–1883, y 530–1010), plus the visual or screen as `add_media_overlay` at `point {xPct: 2.083, yPct: 3.7}`, `dimensions {width: 1440, height: 810}`, `depth: front` |
| `split-half` | `add_layout` `{kind: side-by-side, style: even, position: left}` with the visual as `media {type: video, sourceId, muted: true, slot: camera}` (only the camera slot: the visual on the left half, Sam's footage centre-cropped on the right half) |

- Custom layouts don't go through `apply_video_edits`: add each with `add_layout`. A custom subject's `dimensions` are refitted to 16:9 around their centre, which is why the boxes above are given as 16:9 sizes; the crop then narrows them.
- A media overlay has no in-point. `screen-bubble` and the screen splits therefore need a clip whose useful part starts at 0, which Claude-recorded clips do (they're paced to the beat). For a source that needs an in-point, use `screen-full`.
- Remove any zoom on a range that becomes a custom layout: a zoom there zooms Sam's card. Screens shown in an overlay can't be zoomed, so use `screen-bubble` only for screens readable at 75%.
- Tella flips the sections after a new layout back to `spring`; set them to `hardCut` again.
- No round badge on these layouts (the viz clip carries its own corner logo).

#### Background and visual card

Behind the framed layouts (`viz-bubble`, `screen-bubble`, `split-right`, `split-left`) the clip's background shows. Never leave it a plain solid colour: Sam found the flat grey in video 20 out of place. On 2026-12-23 he approved two backgrounds:

| Background | `update_clip` `background` | Look |
| --- | --- | --- |
| Soft drift | `{type: video, sourceId: su_cmy10og3000rh08jq60349zzn}` | Pale blue, teal, peach and lavender, moving slowly |
| Room blur | `{type: ambient}` | Sam's own camera picture, heavily blurred |

**One background per video.** `ewai-edit-video` picks one at random and uses it on every clip. Never mix the two in one video.

On an OBS clip, put a rounded card behind each framed visual or screen, so it matches Sam's card. `add_shape_overlay`: `shapeType: square`, `fill {type: solid, color: "#f7f8fa"}` (the visuals' paper colour), `corners: regular`, `cornerRadius: 20`, `shadow: deep`, with the same start and duration as the visual. It is 10px larger on every side:

| Layout | Card `point` | Card `dimensions` |
| --- | --- | --- |
| `viz-bubble`, `screen-bubble` | `{xPct: 1.5625, yPct: 2.778}` | `{width: 1460, height: 830}` |
| `split-right` | `{xPct: 1.5625, yPct: 19.907}` | `{width: 1140, height: 650}` |
| `split-left` | `{xPct: 39.0625, yPct: 19.907}` | `{width: 1140, height: 650}` |

- Add the card before the visual in the batch, so the visual sits on top.
- Don't fill the shape with the visual itself: Tella shows only its first frame.
- `viz-full`, `screen-full`, `split-half` and `camera` need no card.
- Tested with visualizations. With a dark screen recording the card shows as a thin light border; check one frame the first time.

**Tella-recorded clips** (`layoutSceneType: combi`, a screen plus a separate camera) can use Tella's own layouts: `camera-bubble` (bottom-right, M, portrait) for `screen-bubble` and `viz-bubble`, and `side-by-side` `regular` with the visual in the screen slot for splits. These weren't re-tested on 2026-12-19; check one frame the first time.
