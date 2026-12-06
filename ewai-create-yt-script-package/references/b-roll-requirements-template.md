# B-roll requirements template

Create this as a separate `b_roll_requirements_vN.md` file in the selected `yt_production_package_vN/` whenever the frozen `production_script_vN.md` contains B-roll cues. Use the same `N` for the filename and package folder. The filenames, count, and narrative order must exactly match the `B-roll clips (N)` list in the production script and the cues in both scripts. Keep the structure and field labels stable so a later recording workflow can parse it reliably. This document is a recording contract; creating it does not create the `.mp4` clips.

```markdown
[← Back to index](../00-index.md)

# B-roll Requirements vN

## Capture defaults

- Output folder: `yt_screen_recordings_vN/` (created by `ewai-edit-video` when it records)
- Format: MP4, 4K UHD (3840x2160), 30 fps
- Audio: Off unless the source sound is part of the demonstration
- Handles: Begin with roughly 1 second of a settled frame and end with roughly 1 second on the completed state
- Privacy: Hide notifications, private tabs, account details, email addresses, passcodes, and unrelated files

## Section 1 – [Exact shared section title]

Related: [Script](./production_script_vN.md#section-1--exact-shared-section-title) · Planned visual: `01_<short_name>.html`

### 01_<short_name>.mp4

- Script section: [Section or narration beat this clip covers]
- Source: [Browser/app/file workflow, or exact `01_<short_name>.html` visualization filename]
- Record: [Exact visible action or animation to capture]
- Duration: [Target duration or small range, normally 5-12 seconds]
- Narration coverage: [Opening and closing words of the uninterrupted script passage, with enough spoken time to cover the target duration]
- Finish: [The stable result or final frame where recording should end]

## Section 2 – [Exact shared section title]

Related: [Script](./production_script_vN.md#section-2--exact-shared-section-title)

No dedicated B-roll.
```

Add every video's shared `## Section N – Title` heading in narrative order, even when that section has no dedicated B-roll. Put each unique filename contract under its owning section as a `###` heading. The ordered clip headings across the document must still exactly match the B-roll contract. Do not include alternate takes or editor commentary unless the outline requires them. Replace every example path, anchor, live URL, version, and placeholder with the actual value; omit the Visual pair when that section has no visualization.

Do not add a clip merely because a moment could use extra coverage. For a roughly 12-minute video, the complete production plan normally contains four or fewer insert moments across direct visualizations and B-roll combined.

For browser, app, or file captures, prepare the start state before recording and capture only the useful action. For HTML visualization captures, reload the exact source file, record the full autoplay sequence, and hold the finished frame for about one second. Confirm that the uninterrupted spoken passage following the B-roll cue is long enough for the listed duration; move the cue earlier or shorten the clip when it is not.
