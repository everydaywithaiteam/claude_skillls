---
name: ewai-create-yt-script-package
description: First step of every Everyday With AI video. Turn an outline, transcript or notes into a versioned yt_production_package_vN/ — a Sam-voiced, cue-annotated production script, Elgato teleprompter script, Tella edit map, recording notes, visualization and B-roll requirements, thumbnails, upload metadata and a cross-linked 00-index.md — that ewai-create-yt-visualizations, ewai-edit-video and ewai-publish-video then read. Use when Sam wants to start a new video, write or revise a video script, build the production/script package, or says things like "make the package for video 17", "script this outline", "turn this transcript into a video".
---

# EwAI - Create YT Script Package

## Where this fits

This is step 1 of the Everyday With AI production chain. Each later skill reads what this one writes, so keep the filenames below exactly:

1. **`ewai-create-yt-script-package`** (this skill) → `yt_production_package_vN/`
2. **`ewai-create-yt-visualizations`** reads `production_script_vN.md`, `visualization_requirements_vN.md`, `recording_notes_vN.md` and `b_roll_requirements_vN.md` → `yt_video_vizualizations_vN/` (HTML + `NN_name_4k30.mp4`).
3. **`ewai-edit-video`** reads `tella_edit_map_vN.md`, `recording_notes_vN.md`, `b_roll_requirements_vN.md` and the viz clips; records missing screen/B-roll beats itself into `yt_screen_recordings_vN/`; exports to `fcp_export/`.
4. **`ewai-publish-video`** reads `upload_metadata_vN.md` (title, description, chapters, tags, pinned comment, settings), `thumbnail*.png`, `elgato_teleprompter_vN.txt` and `production_script_vN.md` from the newest package, plus `fcp_export/`.

Fixed deliverable names in the package: `production_script_vN.md`, `elgato_teleprompter_vN.txt`, `tella_edit_map_vN.md`, `recording_notes_vN.md`, `automated_capture_vN.md`, `visualization_requirements_vN.md`, `b_roll_requirements_vN.md`, `upload_metadata_vN.md`, `thumbnail_1.png`–`thumbnail_3.png` (the recommended one first). Don't run the next skill automatically; when the package is done, tell Sam the next step is `/ewai-create-yt-visualizations`.

Run bundled scripts by absolute path with `python3 -I ~/.claude/skills/ewai-create-yt-script-package/scripts/<script>.py …`; "from the skill folder" below means this.

## Overview

Turn a transcript and/or outline into a ready-to-publish YouTube package. Always use the Script Voice reference (`references/script-voice.md`) to generate or revise the spoken script. Build one fully annotated `production_script_vN.md` that assigns every narrative beat to on-camera delivery, a screen recording, a named HTML visualization, or named B-roll. Treat that script as the binding source of truth for the Elgato script, asset contracts, visualization requirements, and B-roll requirements. Reuse the established illustrated thumbnail language from the bundled references, derive all copy from the supplied video materials, and preserve factual claims. This skill reserves visualization and B-roll filenames and creates their requirements; it does not create HTML visualizations or record final `.mp4` files unless the user separately asks for that work.

Every completed video package must also be fully cross-linked from a video-level `00-index.md`, with matching section anchors across the Markdown deliverables and paired local/live links for every completed HTML visualization.

## Workflow

### 0. Select the production package

Before reading inputs or creating deliverables, identify the root folder for the current video project. If the current workspace is already dedicated to one video, use it as the project root. Otherwise, use an existing clearly named folder that contains the supplied video materials, or create a clearly named video-project folder in the current workspace. Do not create an unnecessary nested project folder and do not move or rename source materials.

Create these stable sibling folders inside the video-project root before any downstream skill is run:

```text
fcp_export/
yt_shorts/
```

This setup is idempotent: create every missing stable folder and leave existing folders and their contents unchanged. Use the names exactly as shown. Skip `yt_upload_package_vN/` for every version and keep upload deliverables in the selected production package. Do not create recording folders: `ewai-edit-video` creates `yt_screen_recordings_vN/` when it records.

Before writing deliverables, run the selector from the skill folder. It prints a path without creating or changing a folder.

- Default for a new package or any routine revision, rerun, or extension: `python3 scripts/next_output_dir.py <project-directory>`. Create `yt_production_package_v1/` if needed. Otherwise edit it in place and retain the `_v1` filenames, even if other package versions already exist.
- Explicit request for a new version with no number: add `--new-version`. This selects one above the highest existing package number, or v1 when no package exists.
- Explicit request for a specific version: add `--version N`. Select exactly that version. If the user asks to **create** that version and it already exists, surface the collision before replacing it. A version mentioned only as a reference or source does not select the destination.

Before updating a package in place, read its current deliverables and the latest user-approved brief or script that applies. Apply newer decisions even if they were supplied from another folder. Keep existing finished assets and unrelated work when they still fit. Update the production script first, then regenerate the dependent sections, Elgato cues, capture and edit notes, upload metadata and index links as the request requires. Reconcile obsolete generated briefs in the selected package when their last cue is removed and keep actual footage and user-authored files. Keep unselected package folders and their contents intact.

Save every deliverable from the current run in the selected `yt_production_package_vN/` folder. Use the selected number for filenames that include `_vN`.

Do not pre-create any `yt_video_vizualizations_vN/` folder. `ewai-create-yt-visualizations` selects and creates its own versioned output folder when it runs. This prevents an unused empty `_v1` folder from causing the first visualization run to start at `_v2`.

If a legacy `yt_video_vizualizations-v1/` folder already exists, preserve it and do not rename or delete it. Create the underscore-based folder required by `ewai-create-yt-visualizations` for new visualization output.

### 1. Always generate the script with EwAI Script Voice

On every invocation of this package skill, load and use [EwAI - Script Voice](references/script-voice.md) before writing or revising any spoken script text. Read that reference, its required spoken voice guide (`references/spoken-voice-guide.md`) and the examples beside it completely. This is a mandatory generation dependency, not an optional style reference or a final polishing pass.

- If the input is an outline, transcript, notes, or a recording, generate the complete spoken `production_script_vN.md` through the Script Voice reference (`references/script-voice.md`).
- If the input already contains a script, revise its spoken wording through the Script Voice reference (`references/script-voice.md`) while preserving source-backed facts, terminology, uncertainty, intent, timings, and the frozen production cues.
- Generate the Elgato spoken copy from that voice-matched production script. Do not draft a separate generic teleprompter version.
- Use the same voice workflow for hooks, transitions, explanations, calls to action, description, and pinned comment. Apply it to titles and thumbnail headlines where natural without weakening clarity or search intent.

Also read [references/story-structure-playbook.md](references/story-structure-playbook.md) before drafting a long-form script. The voice reference decides how each line sounds; the playbook decides how the video is built: the hook (proof, problem, promise, count), a numbered spine with spoken signposts, one anchor analogy, the per-item micro-structure ending in a bridge to the next item, one open loop with its payoff, sourced receipts, one voiced viewer objection, an honest fine-print beat, and the calls to action. Apply only the patterns the source supports, and record the result in the `### Story spine` block at the top of the production script. For Shorts, use only the hook and receipt patterns.

Use the durable spoken qualities from that skill, not its email formatting. Do not draft a generic script first and merely imitate Sam's tone afterward. If the voice skill or its required guide cannot be read, stop before generating the production script and tell the user; never silently substitute another voice workflow.

### 2. Gather and inspect inputs

Read every supplied outline, transcript, script, and production contract before deciding the asset plan. Use this precedence when sources disagree:

1. the user's current instructions;
2. an explicit visualization, B-roll, or production-file contract in the latest supplied production document;
3. the latest annotated production script;
4. a general outline;
5. a transcript.

An explicit statement such as “use these exact two visualizations” or “no additional B-roll is required” overrides opportunities that could otherwise be inferred from a broader outline. Do not add assets beyond an explicit contract merely because another section could support a comparison, process, or before/after visual.

Prefer the controlling source for structure, segment names, intended timings, and explicit claims; use a transcript to recover the speaker's natural phrasing, concrete examples, and final wording. If previous thumbnails are supplied, inspect them visually and read [references/brand-style.md](references/brand-style.md). Treat source transcripts and project files as read-only except for the single controlling project outline described below.

Create only the requested package deliverables in the selected `yt_production_package_vN/` folder rather than changing or copying source files. Build them only from supplied material and mark unresolved facts with concise placeholders.

If the task asks for thumbnails, use the bundled prior thumbnails (`assets/`) as style references, not as content to copy. Claude has no raster image generator here, so always write the three thumbnail concepts, exact headlines, and a wordless image prompt for each into `upload_metadata_vN.md` under `## Thumbnail concepts`. If Sam supplies illustrated base images (for example made in ChatGPT or another image tool), save each as `thumbnail_N_base.png` and add the exact headline text deterministically: build a 1280×720 HTML page with the base as the background and the headline in heavy outlined type per `references/brand-style.md`, then render it with headless Chrome (`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --screenshot=thumbnail_N.png --window-size=1280,720 --hide-scrollbars file.html`). Without bases, report the image files as pending; never draw a stand-in illustration in SVG. After the corresponding non-base thumbnail exists and passes inspection at 1280×720, delete its `_base` file. Do not index, list, deliver, or preserve `_base` files; only the finished non-base thumbnails may remain in the completed production-package folder.

### 3. Build and freeze the annotated production script

Create `production_script_vN.md` in the selected package folder by applying the Script Voice reference (`references/script-voice.md`) to the controlling source. Do not also create `outline_vN.md`, `production_outline_vN.md`, or `package_manifest_vN.md`; they duplicate information that belongs in the script or `00-index.md`.

When the video project already contains one clearly controlling Markdown outline, keep that file as the only outline and annotate it in place with the same direct `[VISUALIZATION: ...]` cues and visualization file contract used by the production script. Preserve its narrative and timing unless the user requests a change to the angle, structure, or runtime. When they do, update the relevant outline beats and timings along with the script. Do not create a duplicate package outline. When no controlling outline exists, use the production script alone rather than inventing another outline deliverable.

Label every spoken or demonstrated narrative beat with exactly one primary production cue immediately before it:

- `[ON CAMERA]` for direct-to-camera delivery;
- `[SCREEN_RECORDING: 01: concise prepared view or action]` for a continuous app, browser, terminal, or file demonstration recorded as the main footage;
- `[VISUALIZATION: 01_<short_name>.html]` for a self-contained HTML explainer shown directly;
- `[B-ROLL: 01_<short_name>.mp4]` for a prerecorded insert placed over narration.

Split a section into smaller beats when its recording mode changes. Do not leave ordinary spoken paragraphs unlabeled. Primary screen demonstrations stay under screen-recording cues even if the automation handoff specifies MP4 exports.

#### Make screen-recording cues actionable

When the script contains screen recordings, create `recording_notes_vN.md` as the practical capture guide. Use the script's exact `## Section N – Title` headings in narrative order; for sections without screen footage, write `No primary screen recording.` Give every recording its own level-three heading.

- Number screen recordings in script order across the entire video as `01`, `02`, and so on, including multiple captures in the same section. Link `[SCREEN_RECORDING: 01: concise prepared view or action](./recording_notes_vN.md#recording-01)` to the literal heading `### recording-01` in the same-version notes under the cue’s owning section. Put the human-readable capture title on a separate line below that heading. The lowercase ID with a literal hyphen is both the Obsidian heading text and the web viewer’s generated ID. Use this literal ID for every link to that capture, including links within the notes.
- Each capture entry must contain **Open**, **Prepare**, **Record**, **Stop when**, and **Missing**. Under **Open**, give clickable source URLs or portable links to existing files, not merely an app name or a research citation. Prefer the actual item/page over a homepage when its URL is known. For terminal or native-app footage, give the exact verified local working directory, file, and command or navigation; do not invent a browser URL for terminal output.
- State the visible fields and actions in recording order and the finished frame to hold. Identify the narration window by linking back to the script section and quoting its exact start/end words. Keep preparation separate from the on-screen actions.
- If a private item URL, completed export, or successful run is unavailable, mark it under **Missing** and provide the available entry URL plus the specific navigation or preparation needed. Never fabricate item IDs, success output, results, or links to nonexistent files. Ask only when the missing input prevents a usable capture guide.
- For a result reused across sections, explicitly require the same item throughout. A homepage is an entry point, not proof that the needed item exists. Keep private URLs out of public-facing metadata and identify any access needed.
- Start the capture guide directly with its section headings and omit a table of contents or recording checklist table. Keep research, caveats, and editorial material below the capture guide. In the index’s Recording notes column, link each recording number to its literal capture heading. Use an em dash when the section has no screen recording.

For a request to improve links or recording notes, use the version selection above and edit the selected package in place. Preserve spoken text, cue order, and asset contracts. Update affected cue labels, Elgato callouts, and index links together; this documentation-only update does not require a voice rewrite.

#### Plan Claude-operated capture

Default to Claude-operated capture for every primary screen recording and every B-roll clip requiring a recording or render. Sam's speaking and camera cues are separate. For any package with those assets, create `automated_capture_vN.md` and link it from `00-index.md` and the corresponding recording notes or B-roll brief. For a package-only request, prepare the handoff. When the user also requests recording and a local capture route is available, use it to run the preflight, capture and deliver the clips.

- Write the handoff for `ewai-edit-video`'s recording pass ("do the recordings for video NN"), which records real browser and Mac-app footage at 3840×2160/30fps into `yt_screen_recordings_vN/<NN>_<name>_4k30.mp4`, runs one preflight checklist for Sam, and retakes automatically. Give the exact request to type and note anything it cannot record (camera, phone, stock footage). Make requested user sign-in, permissions or install confirmations explicit. The production plan should not rely on Sam performing the shots or operating recording controls.
- List each script cue or reserved B-roll clip in execution order. Give its source URL or launch path, required state or data, control method, recording method, ordered actions, observable checkpoints and final hold, output filename, and status. Use `<NN>_<short_name>_4k30.mp4` (NN = recording number) for primary recordings and the exact reserved name for B-roll. Share one recorder setup across clips when practical. Derive any opener from real later footage and record state-dependent sequences in order, using markers if captured continuously.
- Pick the route by surface. For websites or browser apps, use available browser automation and a tested video capture or export path. For authored HTML compositions, use the existing HTML-to-video renderer where suitable. Native app, Dock, and OS-dialog proof needs a real capture from the local computer with a tested input method. An HTML recreation can illustrate a concept when labeled but cannot prove native behavior.
- Verify current product and platform limits, then smoke-test a representative action on each distinct route when the target and permissions are available. Require an actual UI state change and playable footage from that surface before labeling it **Verified**. Use **Pending smoke test** when still untested and **Blocked** when a required action cannot run. An app built by Claude is still a separate capture target. Anthropic's [installed Artifact guide](https://support.claude.com/en/articles/18516354-install-an-artifact-as-an-app) documents a macOS input limitation for Claude's built-in computer use. Where appropriate, test approved local app automation and a native recorder; keep any required confirmations with the user.
- Verify actual footage for playback, framing, visible action, duration, resolution and frame rate before calling a clip complete. A synthetic test export verifies encoding only. When a route fails, keep valid partial footage, name the exact blocked action, and revise the plan to a demonstrably supported shot or narrow the claim. If the original proof is essential and there is no supported route, mark it blocked and do not turn it into an implicit manual recording assignment.

#### Pace the shots and pick layouts

Read [references/shot-layouts.md](references/shot-layouts.md) before placing cues. It holds the layout names, which content each one suits, and the pacing rules that every package follows. The short version:

- A shot is one layout on screen. Hold each one for at least 8 seconds (about 18 spoken words), usually 12–30 seconds, averaging 15–20 seconds. Sam finds faster cutting tiring to watch.
- No camera → visual → camera ping-pong for a single sentence. Merge beats that would each run under 8 seconds, or move the cue so the visual covers a whole explanation.
- Break an on-camera stretch longer than about 40 seconds (90 words) with a split or `viz-bubble` at the next point worth showing, or with an overlay.
- Vary the framing. Simple facts go next to Sam (`split-right`, or `split-half` for tall, narrow content), dense explainers go full frame (`viz-full`), and long talk over a visual keeps Sam in a bubble (`viz-bubble`). A video of 8 minutes or more uses at least three layouts besides `camera` and `screen-bubble`.

#### Tella edit coverage map

After freezing the production script, create a same-version `tella_edit_map_vN.md` in the production package. Read [references/tella-edit-map-template.md](references/tella-edit-map-template.md). Copy the exact production-script section headings in order and put each section’s table beneath its heading. Link to the map from the production script near the top and from `00-index.md`.

- Add one row for every production cue in that section, in the same order. Do not merge adjacent on-camera takes: each camera, screen-recording, direct-visualization, and B-roll beat needs its own row.
- Identify the coverage with its production mode and exact reserved filename when an asset is involved. Give each row a layout from [references/shot-layouts.md](references/shot-layouts.md) (`camera`, `screen-bubble`, `screen-full`, `viz-full`, `viz-bubble`, `split-right`, `split-left`, `split-half`) that fits its coverage, picked by that file's rules. Give the exact first and last spoken words that the beat covers, then state the next cut destination and the first spoken words at that destination.
- Use a hard cut by default. Specify another transition only when it is source-backed or genuinely needed by the visual.
- Use the map's spoken anchors to place and size Tella timeline segments after dialogue cleanup. Do not invent global timecodes before editing: removing pauses, trimming takes, and adjusting timeline handles changes them. B-roll and visualization target durations remain the duration authority for those inserts.
- Keep the tables in the standalone map. Use its same-version filename as the entry point for a downstream Tella editing workflow.

#### Plan on-camera overlays

Overlays are the Paper Studio graphics that sit on top of Sam's on-camera footage (approved design language, see `ewai-create-yt-visualizations/references/visual-system.md#on-camera-overlays`). They are not production cues: they never change the cue order, the beat tables or the Elgato script. Add them after the cues are frozen.

- Put each one on its own line inside an `[ON CAMERA]` beat, immediately before the sentence it supports: `[OVERLAY: OV01 topic — 02 / Write a real brief / 5]`. Number `OV01`, `OV02`, … in script order across the video. Separate fields with ` / ` (spaces around the slash).
- Four types:
  - `topic` — `NN / Title / total`. One per numbered item of the Story spine's `Count`, at the item's first on-camera beat. Title ≤ 5 words, the same wording Sam says in the spoken signpost. Every topic uses the same total.
  - `card` — `Label / item / item [/ item]`. 2–3 items, label ≤ 5 words, items ≤ 6 words. Use for a short list Sam says out loud on camera.
  - `stat` — `value / caption`, value either one number or `before -> after`. Only numbers the script states (and `analysis/` confirms). Caption ≤ 6 words.
  - `pop` — 2–5 words Sam actually says in that beat; wrap the one or two words to highlight in `*asterisks*`. At most one per minute of on-camera time.
- Budget: a 10-minute video normally has one topic per item plus 3–6 other overlays. Leave plain stretches; an overlay should land a point, not decorate every sentence. Don't plan a card or stat for a beat that a visualization already covers.
- Under each section's beat table in `tella_edit_map_vN.md`, add a `#### Overlays` table (only in sections that have overlays) with one row per overlay in script order: `| Overlay | Type | Content | Start anchor | Hold through |`. Copy id, type and content exactly from the script line. The start anchor is the first words of the sentence the overlay supports; hold through is the last words it should stay up for (keep cards and stats up 4–10 s, pops 2–3 s, topics through the item's first on-camera beat or 8 s, whichever is shorter).
- Shorts keep their own `On-screen phrases` style and get no overlays.

Treat every direct visualization and B-roll cue as the **start of an on-screen coverage window**, not as a point marker or end-of-section label. Place the cue immediately before the first spoken sentence that the asset supports, then keep the asset on screen through a complete explanation, example, comparison, or result. Do not place an insert cue before only a short concluding sentence when the asset itself needs more time to play.

Match the narration block to the planned asset duration:

- At a typical delivery pace, allow roughly 18-30 spoken words for an 8-12 second insert. Use more when the visual needs time to develop or the presenter speaks slowly.
- A direct HTML visualization with a 4-6 second autoplay sequence should normally receive at least 8 seconds of relevant narration, including the final hold.
- Begin the insert while the concept is being introduced or explained, not after the explanation is already complete.
- End or cut away from the insert at the next production cue. Do not rely on silence, padding, or a frozen final frame to cover a narration shortfall.
- If the available narration is shorter than the planned asset, move the cue earlier, shorten the asset, expand the source-backed explanation, or remove the insert. Do not add filler just to satisfy a duration target.

Before freezing the script, read each insert block aloud and confirm the asset has enough relevant narration to cover its target runtime. A visualization or B-roll cue followed by fewer than 18 spoken words before the next production cue requires a concise filename-specific line in the production asset contract, such as `Coverage exception: 01_quick_result.mp4 — intentional five-second result sting.`

At the end of the production script, add a `Production asset contract` with:

- `Visualizations (N)` — each exact `.html` filename, purpose, and script location in narrative order;
- `B-roll clips (N)` — each exact `.mp4` filename, purpose, source, and script location in narrative order;
- `Primary screen recordings` — list the recording numbers and descriptions in cue order, with their owning sections;
- `Recording-mode summary` — the total number of on-camera, screen-recording, direct-visualization, and B-roll beats.

Keep the editing plan purposeful, not artificially sparse. For a video up to roughly 12 minutes, normally plan five to eight direct HTML visualizations when the source contains enough useful comparisons, processes, handoffs, safety rules, results, or recap structures to support them. About half of them should be light visuals for a split layout (one stat, a before → after number, 2–3 short items, one quote) that sit next to Sam while he talks, instead of more full-frame explainers. Spread them across the video instead of clustering them in one section. Use fewer when additional visuals would merely duplicate the interface or narration; use more when the user or an explicit production contract calls for them. B-roll is a separate editorial tool and does not reduce this visualization allowance, although a direct visualization and B-roll should not repeat the same beat without a clear reason.

Prefer the real interface for software demonstrations. Reserve an HTML visualization only for a relationship that the interface or narration cannot explain cleanly. Reserve B-roll only for a decisive action or result that would otherwise be awkward to record in the main demonstration. Do not create both a direct visualization and separate B-roll for the same point unless the script explicitly needs both.

Freeze this annotated script before producing downstream files. Its spoken wording, cue types, filenames, counts, and narrative order are binding. Do not add, remove, rename, or renumber a visualization or B-roll asset later without updating the production script first and then regenerating every dependent reference.

### 4. Choose the video hook

Select the clearest truthful hook from the source material and build the first ~20 seconds per section 1 of the story-structure playbook: open on the result or the sharpest true problem, frame the problem as a pattern the viewer recognises, state a concrete outcome promise, and say the item count when the body is a list. Follow the playbook's first-ten-seconds rules: the result or the viewer's problem on screen first (a quote or announcement is not a result), a first sentence under 15 words, and nothing before the hook. Check after drafting that every promise in the hook is paid off in the body. Place the single subscribe ask about 35–45% of the way in, right after the first payoff, and keep every full prompt off screen behind one resource mention (playbook section 10). For technical build logs, favor one of these angles:

1. Problem → solution: a real obstacle the build had to overcome, such as a broken API or a failed approach that led to a better solution.
2. Measurable payoff: time, size, accuracy, cost, or steps saved.
3. Automation outcome: a link or input goes in and the unattended pipeline handles the rest.

If the main story is a software capability, use the data or example to motivate one task and show the result. Keep what was built and what it does for the viewer central. For crowded topics, prefer a specific outcome viewers can see, such as changing an app after installing it: show the before, make the change, and show the same surface afterward. Use a success title only when the footage supports it.

Follow the requested runtime. When extending a software demo toward roughly 12 minutes, budget for both spoken copy and real on-screen actions. Spend that time showing the capability in use, a meaningful before-and-after comparison, or a visible result that pays off the hook. Trim generation waits and avoid padding with data analysis, test procedures or tangential product tours.

Keep all testing and verification off camera. The audience wants the result and what to do with it, not how Sam checked Claude's work. Do the checks during preflight: bad-input, error-message, recovery and regression checks, re-runs, comparisons of Claude's output against a source, and any scored test. On camera, show only the outcome. For example, rehearse importing a malformed snapshot privately and film the valid import and the channel switch.

- Do not write sections, beats or screen recordings whose job is to set up a test, explain fairness controls or a scoring rubric, read out individual runs, re-run something, or check Claude's output for errors. When a result came from a test, say how it was produced in one sentence at most and show the result (a scorecard visualization or one stat is fine).
- Do not add "I double-checked…", "let's verify…", "to be fair…" or "this is only N runs, not a study" lines. Put the method and its caveats in the description or on the companion page when they matter.
- Show a failure or recovery only when it teaches the viewer a concrete fix they will need. State that takeaway before reserving the shot, then show the shortest sequence that delivers it. Omit staged failures used only to prove error handling or fill time.

Create three thumbnail concepts around different hooks. Recommend one primary option and identify the strongest A/B alternative.

### 5. Reserve exact visualization filenames

Reserve visualization filenames only from the frozen production script. A filename is warranted only when an HTML visualization materially clarifies a comparison, process, architecture, hierarchy, before/after relationship, or compact results summary. Do not assign HTML filenames to ordinary screen recordings, B-roll, lower thirds, code listings, or editor notes.

For each required visualization:

- Reserve its final filename in narrative order using `01_<short_name>.html`, `02_<short_name>.html`, and so on. Use lowercase ASCII words joined by underscores, matching the naming convention of `ewai-create-yt-visualizations`.
- Do not create an empty or placeholder HTML file. At this stage, the filename is a binding reservation for the later visualization run.
- In the Markdown production script, link a direct visualization cue to its owning visualization-brief section: `[VISUALIZATION: 01_<short_name>.html](./visualization_requirements_vN.md#01shortnamehtml)`. Place it immediately before the first spoken line of the sustained explanation it covers. The narration block after the cue must be long enough for the visualization's autoplay and final hold; do not reserve the cue for a one-sentence recap at the end of the section.
- When the HTML file will first be recorded as B-roll, put only the `.mp4` B-roll cue in the production script (and its `[B-roll N]` label in the teleprompter script). Connect that B-roll filename to the exact source HTML filename in the separate B-roll requirements document.
- Use the exact filename-only label `[VISUALIZATION: 01_<short_name>.html]` in the production script and controlling outline. The Elgato script gets the speakable label `[Visualization 1]` instead (see "Format Elgato teleprompter scripts"). Keep descriptions in the visualization file contract and requirements brief. Add the Markdown link in the production script only.
- Never use a bare all-caps cue such as `[SHOW ARCHITECTURE DIAGRAM]`. Every required HTML visualization cue must name its `.html` file.

When one or more direct HTML visualizations are reserved, read [references/visualization-requirements-template.md](references/visualization-requirements-template.md) and create `visualization_requirements_vN.md` in the selected production-package folder. Use one filename-heading section per visualization in narrative order. This is the build brief for the later visualization run: state the viewer takeaway, narration coverage, visual structure, autoplay sequence, duration, final hold, and source-backed constraints. Link each brief to its owning script section. Do not add headings for sections that have no visualization. When no HTML visualization is required, do not create an empty visualization-requirements file.

Add a `Visualization file contract` to `production_script_vN.md`. State that a separate, explicitly requested run of `ewai-create-yt-visualizations` must create only the listed files, with those exact names, in its next versioned `yt_video_vizualizations_vN/` folder. List each filename and its purpose in narrative order. Each file must be used either by one direct inline visualization cue or as the named source for one B-roll requirement. When no HTML visualization is required, state `Visualizations (0): none` in the production asset contract and omit the separate visualization file contract.

Treat the reserved names as stable handoff identifiers. Renumber or rename them only when the narrative order or visualization set changes, and update every inline cue, B-roll source reference, and `00-index.md` entry together.

### 6. Plan B-roll and reserve exact clip filenames

B-roll is a prerecorded visual inserted over narration. Use it when a short browser or app action, file result, or recorded HTML visualization communicates the point more clearly than the talking head or primary screen recording. Reserve filenames only from the frozen production script. Do not turn every screen-recording segment into B-roll; reserve only the smallest useful set of clips and keep the overall edit focused.

Treat the B-roll requirements document as a stable handoff for a later recording workflow such as Hyperframes or Claude Code. It must be complete enough to create each clip without reopening the production script to infer missing capture details.

#### Browser substitutes for unavailable device footage

When the user says that a phone, camera, or other device cannot be recorded, do not require that unavailable footage or change the video's underlying promise. Assess whether a short browser capture can communicate the same result, access flow, or deployed outcome.

- Use a named browser B-roll clip for a short, self-contained insert that will sit over narration; keep a continuous browser demonstration as a primary screen recording.
- Treat the browser as the capture method, not a replacement for the product claim. For example, a browser walkthrough can stand in for unavailable phone footage while the narration accurately preserves that the private site works on any device.
- For an identity or email-code flow, capture only the safe visible state needed to make the point: a protected sign-in page, a code-sent confirmation, or an already-authorized test session. Never show an email address, one-time code, passcode, private URL, account details, notifications, or unrelated tabs.
- When making this substitution in an existing package, update the production script before its Elgato script, B-roll requirements, production asset contract, controlling-outline recording notes, and `00-index.md`. The new browser clip must be counted as B-roll and removed from the primary-screen-recording list.

For each required clip:

- Reserve its final filename in narrative order using `01_<short_name>.mp4`, `02_<short_name>.mp4`, and so on. Use lowercase ASCII words joined by underscores, with no gaps in numbering.
- In the Markdown production script, link the cue to its owning B-roll-requirements section: `[B-ROLL: 01_<short_name>.mp4](./b_roll_requirements_vN.md#section-n--exact-shared-section-title)`. Put it immediately before the first spoken line the clip covers. The uninterrupted narration before the next production cue must match the clip's target duration in `b_roll_requirements_vN.md`; move the cue earlier or shorten the clip when it does not.
- Do not add a description, duration, source path, or editor note to the cue label. The Markdown link target is the sole permitted addition.
- In the plain-text Elgato script, use the speakable label `[B-roll 1]` (the number from the filename, no leading zero), never the filename.
- `ewai-edit-video` records the final clip into `yt_screen_recordings_vN/`. At this stage, do not create empty or placeholder `.mp4` files.

Unless the user specifies another delivery format, require every B-roll clip to be recorded as 4K UHD MP4 at `3840x2160`, 30 fps.

When one or more B-roll clips are planned, read [references/b-roll-requirements-template.md](references/b-roll-requirements-template.md) and create `b_roll_requirements_vN.md` in the selected `yt_production_package_vN/`, using the same `N` as the package folder. Never place a newer requirements file in an earlier production-package folder.

Use one section per unique B-roll filename and keep the field labels from the template stable. This document is the handoff for later recording automation, so it must state what to record, the source, the target duration, and the finished end state without relying on the script for missing details.

- For browser, app, or file B-roll, describe the exact visible action. Start from a prepared, settled screen; omit login, setup, loading, and dead time unless the narration specifically discusses them.
- For visualization B-roll, name the exact reserved `.html` source file. Record from a fresh load through its 4-6 second autoplay sequence, then hold the finished frame for about one second.
- Prefer 5-12 second clips. Use a longer duration only when the narrated passage requires a continuous action, and state that target explicitly.
- Keep recording directions practical. Do not add shot lists, transitions, camera moves, or alternate takes unless the controlling source requires them.

If no B-roll is needed, do not create an empty requirements file and do not add placeholder B-roll cues.

### 7. Produce the upload package

Use [references/upload-package-template.md](references/upload-package-template.md) for the output shape. Include:

- an annotated `production_script_vN.md` generated or revised through the Script Voice reference (`references/script-voice.md`), containing the frozen cues, production asset contract, and visualization file contract when needed;
- a standalone `tella_edit_map_vN.md` containing all editing tables and links back to the matching script sections;
- a plain-text `elgato_teleprompter_vN.txt` derived from that voice-matched production script, with the same ordered transitions as short speakable labels;
- a separate `visualization_requirements_vN.md` whenever the script contains one or more direct `[VISUALIZATION: ...]` cues;
- a separate `recording_notes_vN.md` whenever the script contains screen recordings, with source links and capture instructions for each cue;
- a linked `automated_capture_vN.md` whenever the script requires primary screen recordings or recorded/rendered B-roll, including B-roll-only packages;
- a separate `b_roll_requirements_vN.md` whenever the script contains one or more `[B-ROLL: ...]` cues;
- `upload_metadata_vN.md`, built from the upload template headings exactly (`ewai-publish-video` parses them), containing:
- one recommended title and three alternatives, drawn from the title patterns in section 12 of the story-structure playbook (number + outcome, experiment, time-boxed promise, plain how-to with the result, new feature explained) and worded by its rules: the viewer's search words rather than Sam's own names for things, one specific number or result, 60 characters or fewer with the hook in the first 40, no all-caps or claims the video doesn't prove. The recommended title's promise must be spoken in the first 30 seconds;
- a description whose first two lines communicate the hook in the viewer's words, followed by the video summary, key topics, source/code links, and any necessary disclosure, all written by the spoken voice guide (plain words, no unexplained acronyms);
- chapters beginning at `00:00`, based on outline timings and adjusted for the actual edit when known;
- search tags, three or fewer hashtags, and a natural pinned comment;
- category, audience setting, captions, playlist, cards, end screen, and privacy checks.

Do not invent results, timings, links, guest names, product features, or performance numbers. Preserve the user's exact technical terminology where it matters. If the video includes stocks or financial examples, add a brief “not investment advice” disclosure unless the user says not to.

#### Propagate the frozen production map

Use `production_script_vN.md` as the binding cue authority for downstream files, while keeping any controlling project outline synchronized for planning:

- Preserve all transitions in the same order in the plain-text Elgato script, as the speakable labels `[On camera]`, `[Screen recording 1]`, `[Visualization 1]` and `[B-roll 1]`. Omit filenames, descriptions and links.
- Use the standalone Tella edit map for post-cleanup timeline placement. When cues or spoken anchors change, regenerate the affected rows from the production script.
- Copy every direct visualization cue and the visualization file contract into the controlling project outline when one exists. Do not require on-camera, screen-recording, or B-roll cues in that outline unless they are already part of its planning format.
- Copy the visualization list and count into `visualization_requirements_vN.md`, with one filename-heading brief per reserved visualization.
- Copy the B-roll list and count into `b_roll_requirements_vN.md`.
- Keep upload metadata audience-facing; it does not need production cues.

If the script wording changes without changing the production plan, keep the cue map unchanged. If a cue or asset changes, revise the production script first and propagate that exact change everywhere.

#### Format Elgato teleprompter scripts for continuous reading

When the package includes a plain-text Elgato teleprompter script, format it by recording setup rather than by sentence:

- Keep every uninterrupted spoken passage compact. Put consecutive spoken sentences on consecutive lines with no empty lines between them.
- Use one empty line before and after a production cue only when it marks a real transition in what is being recorded or shown, such as moving between on-camera delivery, a screen recording, an HTML visualization, B-roll, or another demo/action segment. Keep the cue on its own line.
- Do not insert empty lines for rhetorical pauses, paragraph breaks, or emphasis within the same recording setup.
- **Write every cue as a short label Sam can read aloud.** Sam records with Elgato Prompter's Voice Sync, which scrolls only as he speaks, so he reads every line on the prompter, cue lines included. He says the label out loud as a slate, and `ewai-edit-video` uses it to find the beat and then cuts it. So:
  - map `[ON CAMERA]` → `[On camera]`, `[SCREEN RECORDING: 01: …]` → `[Screen recording 1]`, `[VISUALIZATION: 03_runs_vs_edits.html]` → `[Visualization 3]`, `[B-ROLL: 02_cover_redesign.mp4]` → `[B-roll 2]`;
  - take the number from the recording number or the filename's `NN_` prefix and drop the leading zero (Sam would say "zero one" otherwise);
  - sentence case, never all caps; no filenames, extensions, underscores, links, colons or descriptions;
  - keep every transition, in order, exactly one label per production cue.
- `[OVERLAY: …]` lines and anything else that isn't spoken stay out of the prompter.

Use this spacing pattern:

```text
[On camera]

First spoken sentence.
Second spoken sentence.

[Screen recording 1]

Next spoken sentence.
Another spoken sentence.

[Visualization 1]

Sentence the visualization covers.
```

### 8. Build the cross-linked video package

Treat `Everyday With AI/` as the publishing root. Every video project must be a subfolder beneath `Everyday With AI/videos/`, such as `Everyday With AI/videos/video 11 - 5 Claude Features You Should Be Using/`. Its public URL path is the video's full path relative to `Everyday With AI/`, so every published video path begins with `videos/`. Do not include the `Everyday With AI` directory name in a public URL. The Cloudflare Pages base URL is `https://videos-c06.pages.dev`.

The publishing root already contains the site shell and generated file catalog. Do not create or edit `index.html`, `viewer.html`, `build_index.py`, or `files.json`. This skill creates and edits only files inside the current video's subfolder and its normal package directories.

Build the cross-links after the production-package deliverables are in place. The package skill must not create or invoke HTML visualizations unless the user explicitly requests that separate work. Reserved visualization filenames are a plan, not broken links: show them as planned text in `00-index.md` until matching HTML files actually exist. Add local/live links only for existing visualization files.

#### Use one section identity everywhere

Before writing cross-links, freeze one ordered section list from the production script. Use the exact same level-two heading in every section-addressable Markdown deliverable, including the production script and B-roll requirements file:

```markdown
## Section 2 – Setup
```

Keep the section number, title, capitalization, and en dash identical across files. In a B-roll requirements file, include every video section as a level-two heading, even when a section has no dedicated B-roll; write `No dedicated B-roll.` for that section. Keep each clip contract beneath its owning video section as a level-three filename heading such as `### 01_setup_result.mp4`. If the complete video has no B-roll, preserve the existing rule not to create an empty B-roll requirements file, and use an em dash in the index's B-roll cells.

For capture entries, use the literal `#recording-XX` fragment. For other section headings, follow the web viewer: lowercase the heading, replace each space with `-`, and keep letters, numbers, and existing hyphens. For example, `## Section 2 – Setup` becomes `#section-2--setup`. Write the fragment explicitly and verify it against the destination heading; do not guess from a differently worded section label.

Immediately below each shared section heading in the B-roll requirements file, add one `Related:` line linking to the owning production-script section. In the production script, do not use top-of-section `Related:` links for B-roll or direct visualizations: link each Markdown B-roll cue and direct-visualization cue directly to its own requirements section instead. Mention reserved-but-unbuilt visualization files as plain planned text in the index. Omit a destination that does not exist instead of creating a dead link. Typical lines are:

```markdown
Related: [Script](./production_script_v1.md#section-2--setup) · Planned visual: `01_setup_flow.html`
```

Start every generated Markdown file other than `00-index.md` with a standard Markdown back-link to the video-level index. Compute the relative path from the file's own directory; for example, a file in `yt_production_package_v1/` begins with:

```markdown
[← Back to index](../00-index.md)
```

This back-link must be the first non-blank line. Keep the Elgato `.txt` script plain text; the Markdown-only back-link and section-link rules do not apply to it.

#### Create `00-index.md`

Create `<video-project>/00-index.md`, directly inside the video's subfolder rather than inside a versioned production or visualization folder. It must contain:

- the video title and a one-line summary;
- a `Live:` line linking to this `00-index.md` in the hosted Markdown viewer, using the index-only URL format defined below;
- links to every generated deliverable, grouped by type. Include scripts, the Tella edit map, recording notes and applicable automation handoff, visualization requirements, B-roll requirements, upload metadata/checklists, finished non-base thumbnails, and every completed visualization. Do not list source files, temporary thumbnail bases, or other intermediate assets as generated deliverables;
- a `Sections` table with one row per video section and these columns in this order: `Section | Duration | Script | Recording notes | B-roll | Visual`;
- section-table links to the exact matching heading in each Markdown file. In the Recording notes column, link each capture by number to its literal `#recording-XX` fragment, or use an em dash when the section has no captures.
- paired local/live links in the Visual cell for every completed visualization assigned to that section; for a reserved visualization that has not been built, use plain text such as `Planned: 01_setup_flow.html` with no link.

When more than one file of a type exists, label links precisely enough to distinguish them. Use the best source-backed section duration or time range; do not invent timing. If a section has multiple visuals, include a local/live pair for each one.

#### Use portable links only

Use only standard relative Markdown links for local files and headings. Never use Obsidian wikilinks, absolute filesystem paths, or `file://` URLs. Compute every target relative to the Markdown file containing the link. Encode spaces in link paths as `%20`; keep `/` path separators unencoded.

For every HTML visualization reference, always place these two links together:

```markdown
[Open file](./yt_video_vizualizations_v1/01_example.html) | [Open live](https://videos-c06.pages.dev/videos/video%2011%20-%205%20Claude%20Features%20You%20Should%20Be%20Using/yt_video_vizualizations_v1/01_example.html)
```

Build the live URL as `https://videos-c06.pages.dev/` plus the visualization's full path relative to the `Everyday With AI/` root. That relative path must begin with `videos/`. Percent-encode spaces in every path segment while keeping `/` separators literal. Do not include `Everyday With AI` itself in the URL. Apply the paired-link rule in `00-index.md` and every `Related:` line or other Markdown location that references the visualization.

#### Add the index-only live viewer link

In `00-index.md` only, place a `Live:` line immediately after the title and one-line summary. Link to the hosted Markdown viewer with this exact structure:

```markdown
Live: [Open in web viewer](https://videos-c06.pages.dev/viewer.html?f=videos%2Fvideo%2011%20-%205%20Claude%20Features%20You%20Should%20Be%20Using%2F00-index.md)
```

Build the `f` value from the index file's full path relative to `Everyday With AI/`, including the leading `videos/`. Encode the entire relative path with JavaScript `encodeURIComponent` rules: spaces become `%20` and `/` becomes `%2F`. Do not use this viewer URL for cross-links between package files; those remain standard relative Markdown links so Obsidian, GitHub, and the web viewer all resolve them correctly.

### 9. Save and validate

Save all deliverables in the selected `yt_production_package_vN/` folder. Keep unselected package folders unchanged. Validate that every finished thumbnail is 1280×720, its text is legible, its main subject is not hidden, and no passcodes, private URLs, email addresses, or private identities appear. Confirm that no filename containing `_base` remains in the selected production-package folder after all final thumbnails pass inspection. Report the production-package version, finished thumbnail paths and recommendation, and final title choice. When screen or B-roll capture is planned, also link the automation handoff and report approval or test blockers that affect the footage.

Run `python3 scripts/validate_production_cues.py <selected-production-package> --outline <controlling-project-outline>` from the skill folder when a controlling outline exists; omit `--outline` otherwise. Fix every error before delivery. This check validates literal recording headings and their owning sections, on-camera overlay lines and their `#### Overlays` tables, compares the ordered production cues with the speakable Elgato labels, verifies visualization and B-roll filename contracts, checks B-roll requirement headings, and confirms that direct visualization cues match the controlling outline when supplied.

Run `python3 scripts/validate_package_links.py <video-project> --generated-dir <selected-production-package>` from the skill folder after every production deliverable is in place. Add `--generated-dir <selected-visualization-folder>` only when that completed visualization folder already exists and is in scope. Use `--content-root <path-to-Everyday-With-AI>` only when the script cannot infer that root from an ancestor named `Everyday With AI`. Fix every reported unindexed deliverable, local-file, heading, back-link, section-heading, visual-pair, viewer-link, URL-mapping, raw-space, absolute-path, or wikilink error before delivery. The validator ignores planned visualization filenames that are not links, checks the local file behind every live visualization URL, and verifies the exact encoded viewer URL for `00-index.md`; it does not require an already deployed Cloudflare page. It scopes checks to the current generated directories and files linked from the index, leaving unselected package versions unchanged.

Report link validation explicitly as `Broken links: none` when the validator passes. If an actual broken link cannot be fixed, list each broken source and destination in the final response and state that the package is incomplete. A correctly labeled planned visualization is not a broken link and does not make the production package incomplete.

Verify that a standard iteration selected v1 and that a new version was selected only by explicit request. Verify that every required primary screen recording and recorded/rendered B-roll clip is in the automation handoff with an export name, capture route, visible checkpoint and accurate test status. If recording was requested, verify the exported clips and report any blocked shots.

Also validate that the two stable sibling folders and the selected production-package folder exist in the video-project root, no `fcp_export_normalized_audio/` folder was created by this skill, no empty visualization-version folder was pre-created, and no pre-existing contents were overwritten during initialization.

Review the production script, Elgato script, recording notes, automated capture handoff, and Tella edit map for testing or verification that slipped into the filmed sequence: test setup, fairness or scoring explanations, run-by-run readouts, re-runs, output checks, and method caveats. Cut them or reduce them to one sentence before a result, and keep the checks themselves in preflight. Verify that each filmed failure or recovery teaches a concrete fix the viewer will need.

Validate the frozen production map across files before delivery:

- the Script Voice reference (`references/script-voice.md`), the spoken voice guide (`references/spoken-voice-guide.md`) and its examples were read before any spoken script text was drafted or revised, and every spoken line passes the guide's read-aloud check. `validate_production_cues.py` warns on spoken length over 1,900 words, sentences over 22 words, spoken quotes over 12 words and spoken acronyms: fix each or say in the handoff why it stays;
- `production_script_vN.md` was generated or revised through that voice workflow, every narrative beat has one primary production cue, and the Elgato script was derived from it rather than drafted independently;
- for long-form videos, the production script has a `### Story spine` block above the first section; every hook promise, the open loop and the objection are paid off where the spine says; each numbered item is signposted aloud and, except the last, ends with a bridge to the next problem; every quoted source is word-for-word and paired with a source cue; no title or line uses hype the footage doesn't support; the first shot shows a result or the viewer's problem and the first sentence is under 15 words; there is exactly one subscribe ask, about 35–45% in. `validate_production_cues.py` warns on the first sentence, opening filler, the subscribe ask's count and position, and a title over 60 characters or with all-caps words: fix each warning or say in the handoff why it stays;
- the standalone Tella edit map has every production-script section in order, with one row per cue, a layout, exact spoken start/end anchors, and the explicit next cut or handoff;
- every `[OVERLAY: …]` line sits inside an on-camera beat, uses a valid type and stays within its word limits, is missing from the Elgato script, and appears with the same id, type and content in its section's `#### Overlays` table; list videos have one `topic` overlay per numbered item;
- the Elgato script preserves every transition in order as a speakable label (`[On camera]`, `[Screen recording N]`, `[Visualization N]`, `[B-roll N]`), with no filenames, all-caps cues, links or descriptions;
- every Markdown screen-recording cue links to its exact capture entry, with an actionable Open destination or verified native-app/terminal instructions, preparation, visible actions, end state, and explicit missing inputs; recording notes retain the script’s section headings, and index recording links use the literal capture IDs;
- the counts and filenames in the visualization contract, visualization-requirements file, and B-roll requirements file match the production asset contract in the script;
- no downstream file contains a visualization or B-roll filename absent from the production script;
- no asset named in the production script is missing from its required downstream files;
- a video up to roughly 12 minutes normally has five to eight direct visualizations when the source supports that many useful concepts, with fewer only when additional visuals would be redundant;
- every edit-map row has a layout that fits its coverage, and the pacing follows `references/shot-layouts.md`: no beat under about 18 spoken words except one cold-open flash, no camera → visual → camera ping-pong for a single sentence, no on-camera beat over about 90 words without a split, bubble or overlay, two visualizations in a row don't share a layout unless they're a series, and a video of 8 minutes or more uses at least three layouts besides `camera` and `screen-bubble`. Resolve every pacing warning from `validate_production_cues.py` or say in the report why it stays;
- every visualization and B-roll cue begins a narration coverage window rather than landing at the end of a completed explanation;
- each insert has at least 18 relevant spoken words before the next production cue, unless the production asset contract contains a filename-specific, source-backed `Coverage exception:` for the intentionally shorter treatment;
- each B-roll narration block fits the target duration in `b_roll_requirements_vN.md`, and each direct visualization has enough narration for its animation plus final hold.

When visualizations are reserved, also validate that:

- the visualization count matches `Visualizations (N)` in the production asset contract;
- every direct inline visualization cue uses exactly `[VISUALIZATION: 01_<short_name>.html]` as its label;
- every Markdown direct-visualization cue links to its owning section in `visualization_requirements_vN.md`; the Elgato cue is `[Visualization N]`, and the outline retains the production label without the Markdown link;
- exactly one `visualization_requirements_vN.md` exists, every filename heading matches one reserved visualization in narrative order, and each brief contains a script section, takeaway, narration coverage, visual structure, sequence, duration, finish, and constraints;
- every reserved filename appears exactly once in the visualization file contract and is used either by a direct inline cue or as the source of one B-roll requirement;
- when a controlling project outline exists, its ordered direct visualization cues exactly match the production script;
- numbering follows narrative order without gaps;
- no alternate, descriptive-only, or all-caps visualization cue can be mistaken for the file to show;
- the filenames conform to the visualization skill's naming rules so that its later run can create them unchanged.

When B-roll is reserved, also validate that:

- the B-roll count matches `B-roll clips (N)` in the production asset contract;
- every script cue uses the exact `[B-ROLL: 01_<short_name>.mp4]` form and contains only the filename;
- every Markdown B-roll cue links to its owning section in `b_roll_requirements_vN.md`; the matching Elgato cue is `[B-roll N]`;
- every unique B-roll filename appears exactly once in `b_roll_requirements_vN.md` and at least once in the production script, with its `[B-roll N]` label in the teleprompter script;
- numbering follows narrative order without gaps;
- every requirement names a source, visible recording action, target duration, and finished end state;
- every visualization-based clip names an exact reserved `.html` source file;
- no generic cue such as `[SHOW B-ROLL]` or `[SCREEN RECORDING HERE]` can be mistaken for a required clip.

Validate the cross-linked package across files before delivery:

- `<video-project>/00-index.md` exists and links to every generated deliverable;
- the video project is below `Everyday With AI/videos/`, and the index contains exactly one `Live:` line whose `f` parameter is the fully encoded root-relative path to its own `00-index.md`;
- every generated Markdown file except the index begins with a working `← Back to index` link;
- the production script and B-roll requirements use identical `## Section N – Title` headings in the same order;
- every B-roll-requirements section heading is followed by a `Related:` line whose local script target exists; every production-script visualization and B-roll cue link resolves;
- every screen-recording cue uses the literal `#recording-XX` heading of its same-numbered capture under the owning section in the same-version notes. Check that the fragment matches both the heading text Obsidian resolves and the web viewer’s generated ID.
- every index section row links to the matching existing heading or numbered capture in each applicable Markdown file;
- every HTML visualization reference includes adjacent `Open file` and `Open live` links;
- every live visualization URL uses `https://videos-c06.pages.dev`, exactly mirrors the local file's `videos/...` path from the `Everyday With AI/` root, excludes the root folder name, and encodes spaces as `%20`;
- no local link uses a wikilink, an absolute filesystem path, a `file://` URL, or an unencoded space;
- `index.html`, `viewer.html`, `build_index.py`, and `files.json` were not created or edited;
- the link validator reports no broken files or heading anchors.

When an Elgato teleprompter script is included, also validate that spoken lines within each uninterrupted recording setup have no empty lines between them, transition cues are separated by exactly one empty line on each side, and there are no runs of multiple empty lines.

When image generation is used, report how the raster bases were generated and include the concise prompt set or summarize the visual spec. Keep the final response focused on the ready-to-use files.
