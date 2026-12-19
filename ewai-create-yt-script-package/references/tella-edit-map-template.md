# Tella edit map template

Create `tella_edit_map_vN.md` next to the same-version production script. Use its exact section headings in order, and link each heading back to the matching script section. Use the spoken anchors to set timeline boundaries after dialogue cleanup.

```markdown
[← Back to index](../00-index.md)

# Tella edit map vN

## Section 1 – [Exact shared section title]

Related: [Production script](./production_script_vN.md#section-1--exact-shared-section-title)

| Beat | Coverage | Layout | Start anchor | Hold through | Cut / handoff |
| --- | --- | --- | --- | --- | --- |
| 1 | On camera | camera | “First spoken words of this beat” | “Last spoken words of this beat” | Hard cut to B-roll `01_example.mp4` at “first spoken words of the next beat.” |
| 2 | B-roll `01_example.mp4` | screen-bubble | “First spoken words of the covered narration” | “Last spoken words of the covered narration” | Hard cut to visualization `01_one_stat.html` at “first spoken words of the next beat.” |
| 3 | Visualization `01_one_stat.html` | split-right | “First spoken words of the covered narration” | “Last spoken words of the covered narration” | Hard cut back to on camera at “first spoken words of the next beat.” |

#### Overlays

| Overlay | Type | Content | Start anchor | Hold through |
| --- | --- | --- | --- | --- |
| OV01 | topic | 02 / Write a real brief / 5 | “Habit two: write a real brief” | “not a one-liner.” |
| OV02 | card | Say what Claude can't see / Who the client is / What they care about | “There are three things” | “what they care about.” |
```

Add the `#### Overlays` table only to sections whose script has `[OVERLAY: …]` lines, directly under the beat table, one row per overlay in script order. Copy id, type and content exactly from the script line. Overlays never get rows in the beat table and never change its coverage order.

The `Layout` column names one layout from [shot-layouts.md](shot-layouts.md): `camera` for on camera; `screen-bubble`, `screen-full`, `split-right` or `split-left` for a screen recording or B-roll; `viz-full`, `viz-bubble`, `split-right`, `split-left` or `split-half` for a visualization. Pick it by that file's rules, and keep its pacing: each row normally covers at least 18 spoken words.

Use one row for every production cue in the section, in exactly the same order. Keep adjacent on-camera takes as separate rows. For a continuous screen recording, name the prepared view or action; for a direct visualization or B-roll row, name the exact reserved filename. Use `Hard cut` by default. Name another transition only when the source or visual plan clearly needs one.

Do not assign global timecodes before editing: Tella's dialogue cleanup, clips, pauses, and layout-segment handles can change the final timeline. The quoted spoken anchors are the placement authority. Use the separately specified target duration for B-roll and direct visualizations.
