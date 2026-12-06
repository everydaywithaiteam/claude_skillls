# Everyday with AI long-form production package

`ewai-create-yt-script-package` writes it (full contract: `~/.claude/skills/ewai-create-yt-script-package/SKILL.md`). The video project normally contains a root-level `00-index.md`, an outline when available (often `video_outline.md`), and one or more `yt_production_package_vN/` folders. Use the index and the user's instructions to identify related files. Keep the selected version consistent across sources.

- `production_script_vN.md` contains the spoken script, the `### Story spine` block and production cues. Use the narration as source material and leave the cue labels (`[ON CAMERA]`, `[VISUALIZATION: …]`, `[SCREEN RECORDING: …]`, `[B-ROLL: …]`, `[OVERLAY: …]`) out of the Shorts.
- `elgato_teleprompter_vN.txt` (older packages: `elgato_script_vN.txt`) is the spoken copy derived from the production script. Use it for Sam's wording where helpful.
- `upload_metadata_vN.md` (older packages: `youtube_upload_package_vN.md`) supplies verified source and repository URLs, the public description and any attribution.
- The controlling outline may live outside the package folder. It supplies the demo sequence, topic and intent. Read any prompt sheet, and the final transcript or `.srt` in `fcp_export/` when present: it holds what Sam actually said.
- Screen, visualization, B-roll and overlay cues serve the long-form edit only.
- The Shorts pair belongs in the video project's `yt_shorts/` folder, which the package skill creates. Use the Shorts skill's naming and versioning rules.
