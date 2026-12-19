# Visualization requirements template

Create this as `visualization_requirements_vN.md` in the selected `yt_production_package_vN/` whenever the frozen production script reserves one or more direct HTML visualizations. This document is the build brief for a later visualization-creation run; it reserves no HTML files and does not create them.

```markdown
[← Back to index](../00-index.md)

# Visualization Requirements vN

## Design defaults

- Deliverable: one self-contained HTML explainer for each listed filename
- Playback: autoplay; each part appears as Sam names it, then the finished frame holds
- Privacy: Do not include private URLs, account details, personal email addresses, passcodes, notifications, or unrelated files

## 01_<short_name>.html

Related: [Script](./production_script_vN.md#section-1--exact-shared-section-title)

- Script section: [Exact shared section title and the narration beat]
- Layout: [`viz-full`, `viz-bubble`, `split-right`, `split-left` or `split-half`, the same as this visual's row in the Tella edit map; see shot-layouts.md for the content area and density each allows]
- Viewer takeaway: [The one idea this visual must make clear]
- Narration coverage: [Opening and closing words of the uninterrupted script passage]
- Visual structure: [The comparison, diagram, process, hierarchy, or result to show]
- Sequence: [Autoplay states in order, each with the spoken words it appears on, then the final hold]
- Duration: [Seconds from the first state to the last, matched to the narration that names them (about 2.3 words a second); the last state should land a few seconds before the shot ends]
- Finish: [The stable final state]
- Constraints: [Source-backed labels, required terminology, and any privacy or accessibility constraints]
```

The `Layout` line tells `ewai-create-yt-visualizations` where content may go: a split visual is shown whole at about 58% size and holds less, a `split-half` visual must fit entirely inside the centre column (x 528–1392) because Tella crops the rest, and a `viz-bubble` visual is shown whole at 75% size. A visual is never shown cut off.

Use one `## <filename>.html` section per reserved visualization, in narrative order. Do not add headings for video sections that have no visualization. The filename headings must match the visualization contract and direct visualization cues exactly. Include a `Related:` link to the owning script section. The Markdown production-script visualization cue links back to this filename heading; do not add a top-of-section `Related:` visualization link in the production script.
