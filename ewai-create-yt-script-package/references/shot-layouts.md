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
| `screen-bubble` | The screen fills the frame, Sam in a portrait bubble bottom right | Default for every screen recording and B-roll | Screen recording, B-roll |
| `screen-full` | The screen fills the frame, no Sam | Dense screens where the bubble would hide what matters (wide spreadsheets, terminal output in the bottom right) | Screen recording, B-roll |
| `viz-full` | The visualization fills the frame, no Sam | Dense visuals the narration walks through: flows of 3+ steps, two-panel comparisons, recaps, source receipts, numbered reveals | Visualization |
| `viz-bubble` | The visualization fills the frame, Sam in a portrait bubble bottom right | A medium visual Sam keeps talking over for more than about 20 seconds, or one he gives a personal take on | Visualization |
| `split-right` | Visual framed on the left, Sam framed on the right | A simple fact next to Sam while he talks to camera: one stat, a before → after number, 2–3 short items, one quote. Also a small finished result (a file, a chat answer) Sam reacts to | Visualization, Screen recording, B-roll |
| `split-left` | Mirror of `split-right`, Sam on the left | Variety: at most once per section, never for two splits in a row | Visualization, Screen recording, B-roll |
| `split-half` | Edge-to-edge 50/50: visual on the left half, Sam on the right half | Tall, narrow things: a 3–5 line checklist, a short prompt, one big number, a phone-shaped result | Visualization only |

Overlays (topic, card, stat, pop) go on `camera` shots only. A split or bubble layout already has its visual.

### Picking a layout

1. Start from the coverage. On camera is `camera`. Screen recording and B-roll are `screen-bubble` unless the bubble would cover the content (`screen-full`) or the clip is a small result Sam reacts to (`split-right`).
2. For a visualization, ask how much it holds and who carries the beat:
   - Sam's opinion or reaction carries it and the visual is one fact → `split-right` (or `split-half` if the visual is tall and narrow).
   - The visual carries it and Sam explains its parts → `viz-full`.
   - The visual carries it but Sam talks over it for a long stretch → `viz-bubble`.
3. Then check variety:
   - A video of 8 minutes or more uses at least three layouts besides `camera` and `screen-bubble`.
   - Two visualizations in a row don't share a layout, unless they're a series (one numbered reveal per item keeps one layout, so the series reads as a set).
   - Keep Sam on the same side across a section. `split-left` is a once-a-section change, not an alternation.

### A typical shape

- **Cold open:** `camera` hook, then the result on screen (`screen-bubble`, `viz-full` or a split). One flash under 8 seconds is allowed here.
- **Each item of the body:** `camera` with its topic overlay → demo in `screen-bubble` → result in a split or `viz-full` → `camera` for the takeaway. Leave out steps the item doesn't need, and don't run every item in the same order.
- **Recap:** `viz-full`.
- **Call to action:** `camera`.

## How each layout is built

### Visualizations (`ewai-create-yt-visualizations`)

Every visualization stays a 1920×1080 file rendered at 4K. What changes is where the content may go:

| Layout | Content area | Density |
| --- | --- | --- |
| `viz-full` | The whole canvas, as today | House limits (fewer than 125 visible words) |
| `viz-bubble` | Keep the bottom-right corner clear, from x 1360 and y 560 to the edge. Sam's bubble covers it, and the corner logo with it | House limits |
| `split-right`, `split-left` | The whole canvas, but Tella shrinks it to about 60% | At most 3 main elements and about 60 visible words, card text 28px or larger, headline 6 words or fewer |
| `split-half` | Only the centre column, x 480–1440 with at least 48px inside it. Tella crops everything else, the corner logo included | One vertical stack, about 40 visible words, headline 5 words or fewer |

### Tella (`ewai-edit-video`)

All layouts use `transitionStyle: hardCut`. Visualizations that sit in a layout with Sam go in as layout media (`media {type: video, sourceId, muted: true}`), not as a full-frame overlay.

| Layout | Tella layout |
| --- | --- |
| `camera` | `{kind: camera-only, style: fullscreen, punchIn: true}` |
| `screen-bubble` | `{kind: camera-bubble, position: bottom-right, size: M, shape: portrait}`, `cameraStyle: portrait` (the base layout) |
| `screen-full` | `{kind: screen-only, style: fullscreen}` |
| `viz-full` | Full-frame `add_media_overlay` (1920×1080 at 0,0, `depth: front`), as before |
| `viz-bubble` | Same as `screen-bubble`, with the visualization as layout media |
| `split-right` | `{kind: side-by-side, style: regular, position: right}` with the visual as layout media |
| `split-left` | `{kind: side-by-side, style: regular, position: left}` with the visual as layout media |
| `split-half` | `{kind: side-by-side, style: even, position: right}` with the visual as layout media |

The first time a video uses a split, check one frame (`get_clip_frame`) to confirm that `position` puts Sam on the intended side, and flip it if not. Record the result here.
