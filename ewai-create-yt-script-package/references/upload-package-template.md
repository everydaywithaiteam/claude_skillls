# YouTube upload package template

Use this structure for the saved Markdown package. Replace every bracketed field with source-backed content.

## Production script

Create `production_script_vN.md` through the Script Voice reference (`references/script-voice.md`). This is both the spoken script and the binding production map. Do not create separate `outline_vN.md`, `production_outline_vN.md`, or `package_manifest_vN.md` files.

For long-form videos, put the `### Story spine` block from `references/story-structure-playbook.md` below the title and the Tella edit map link, above the first `## Section`.

Every spoken or demonstrated beat must begin with one primary cue:

`[ON CAMERA]`

`[SCREEN_RECORDING: 01: concise prepared view or action]`

`[VISUALIZATION: 01_<short_name>.html]`

`[B-ROLL: 01_<short_name>.mp4]`

Treat a visualization or B-roll cue as the start of its on-screen coverage window. Put it before the first sentence the asset supports and follow it with enough relevant narration for the complete asset, normally at least 18 spoken words for an 8-12 second insert. Do not place an insert cue before only a short final recap sentence. If an intentionally shorter insert is required, record a filename-specific exception such as `Coverage exception: 01_quick_result.mp4 — intentional five-second result sting.` in the production asset contract.

End the production script with this contract:

```markdown
## Production asset contract

### Visualizations (N)

- `01_<short_name>.html` — [Purpose and script location]

### B-roll clips (N)

- `01_<short_name>.mp4` — [Purpose, source, and script location]

### Primary screen recordings

1. [Prepared demonstration and section]

### Recording-mode summary

- On camera: [N beats]
- Screen recording: [N beats]
- Direct visualization: [N beats]
- B-roll: [N beats]
```

For a video up to roughly 12 minutes, normally plan four or five direct HTML visualizations when the source supports useful comparisons, processes, handoffs, safety rules, or recap structures. Spread them across the video and place each cue at the beginning of its narration coverage window. B-roll is separate and does not reduce this visualization allowance, but avoid redundant treatments of the same beat. Use `Visualizations (0): none` or `B-roll clips (0): none` only when that category is genuinely not useful.

Use the Script Voice reference (`references/script-voice.md`) as the mandatory script-generation workflow. Do not draft generic spoken copy and apply the voice as a final tone pass. Put each visualization cue immediately before the spoken passage it supports, using this exact form:

`[VISUALIZATION: 01_<short_name>.html]`

Link the label to its requirements heading in the Markdown production script. Put the purpose in the asset contract and requirements brief.

For a prerecorded B-roll insert, use this exact form in the production script (the teleprompter gets `[B-roll 1]`):

`[B-ROLL: 01_<short_name>.mp4]`

Keep B-roll capture details out of the cue. Put them in the separate `b_roll_requirements_vN.md` document.

Read each visualization and B-roll block aloud. The words between its cue and the next production cue are the narration available to cover that asset; their estimated delivery time must meet the asset's planned runtime.

## Elgato teleprompter script

Derive the plain-text Elgato script from the voice-matched production script created through the Script Voice reference (`references/script-voice.md`). Do not rewrite it independently. Preserve the ordered transitions as speakable labels Sam reads aloud with Voice Sync: `[On camera]`, `[Screen recording 1]`, `[Visualization 1]`, `[B-roll 1]`. Numbers without leading zeros; no filenames, all-caps cues, links or descriptions. Keep uninterrupted spoken passages compact, with one empty line before and after each genuine recording transition.

## Visualization file contract

Place the exact visualization list in `production_script_vN.md`. When the user separately asks to generate visualizations with `ewai-create-yt-visualizations`, create only these exact filenames in its next versioned `yt_video_vizualizations_vN/` folder:

- `01_<short_name>.html` — [Purpose and the point in the script where it appears]

Omit the visualization file contract when the production asset contract says `Visualizations (0): none`. If a visualization will be captured as B-roll, map its `.html` filename to the required `.mp4` filename in `b_roll_requirements_vN.md`.

## Recommended title

[One truthful, searchable title, preferably under 100 characters]

## Alternate titles

1. [Problem/solution angle]
2. [Measurable-payoff angle]
3. [Automation/outcome angle]

## Description

[Two opening lines in the viewer's words: the everyday problem, then what they'll be able to do]

[One short paragraph on what the video shows and the result, in plain words a non-developer follows; any acronym gets its plain meaning beside it]

In this video:

- [Topic]
- [Topic]
- [Topic]

Code / resources: [source-backed link]

[Disclosure when needed]

## Chapters

00:00 [Opening hook]
[Outline-backed timestamps and concise labels]

## Tags

[Comma-separated search phrases]

## Hashtags

#[Hashtag] #[Hashtag] #[Hashtag]

## Suggested pinned comment

[A natural comment in Sam's spoken voice that restates the lesson and asks the viewer one useful question about their own work]

## Upload settings / checklist

- Category: [Choose based on topic]
- Audience: [Usually “not made for kids” for developer build logs]
- Language: English unless source indicates otherwise
- Captions: attach and review the supplied SRT/VTT
- Playlist: [Relevant playlist]
- Cards / end screen: [Source-backed destinations]
- Privacy: blur passcodes, private URLs, email addresses, Discord identities, and non-public messages
