# Tella edit map template

Create `tella_edit_map_vN.md` next to the same-version production script. Use its exact section headings in order, and link each heading back to the matching script section. Use the spoken anchors to set timeline boundaries after dialogue cleanup.

```markdown
[← Back to index](../00-index.md)

# Tella edit map vN

## Section 1 – [Exact shared section title]

Related: [Production script](./production_script_vN.md#section-1--exact-shared-section-title)

| Beat | Coverage | Start anchor | Hold through | Cut / handoff |
| --- | --- | --- | --- | --- |
| 1 | On camera | “First spoken words of this beat” | “Last spoken words of this beat” | Hard cut to B-roll `01_example.mp4` at “first spoken words of the next beat.” |
| 2 | B-roll `01_example.mp4` | “First spoken words of the covered narration” | “Last spoken words of the covered narration” | Hard cut back to on camera at “first spoken words of the next beat.” |
```

Use one row for every production cue in the section, in exactly the same order. Keep adjacent on-camera takes as separate rows. For a continuous screen recording, name the prepared view or action; for a direct visualization or B-roll row, name the exact reserved filename. Use `Hard cut` by default. Name another transition only when the source or visual plan clearly needs one.

Do not assign global timecodes before editing: Tella's dialogue cleanup, clips, pauses, and layout-segment handles can change the final timeline. The quoted spoken anchors are the placement authority. Use the separately specified target duration for B-roll and direct visualizations.
