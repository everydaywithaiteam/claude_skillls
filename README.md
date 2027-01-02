# Claude Code skills

Personal Claude Code skills for the Everyday With AI channel.

| Skill | Purpose |
|---|---|
| `ewai-find-video-ideas` | Reads Reddit, YouTube and other forums for ideas that fit the channel's positioning, each with the thread behind it |
| `ewai-research-video-topic` | Step 0: research coverage, pick a testable angle and hook, write/refine the controlling `video-plan.md` outline |
| `ewai-create-yt-script-package` | Step 1: outline/transcript → Sam-voiced production script + full package (`yt_production_package_vN/`) |
| `ewai-create-yt-visualizations` | HyperFrames-ready HTML visualizations + 4K b-roll clips |
| `ewai-edit-video` | Edit recordings in Tella, record missing screen/B-roll beats, export |
| `ewai-check-edit` | Independent check of a finished edit: a script measures it, then a separate read-only agent answers Sam's yes/no questions in `checks.md`. Keeps the score history, learns from what Sam changed after each handover, and holds practice edits |
| `ewai-coach-edits` | The coach: reads the edit scores and lessons, suggests one small change to `ewai-edit-video`, tests it on a copy against past edits, and changes nothing until Sam says yes. Never edits `checks.md` |
| `ewai-scout-tella` | Monthly: reads Tella's changelog, tries the best new features on a private one-minute copy of the latest published video, and adds only what Sam approves to `ewai-edit-video` |
| `ewai-create-thumbnails` | Three finished 4K thumbnails per video from Sam's headshots, real screens and generated backgrounds, checked by `ewai-checker` against the questions in `thumbnail-checks.md`, plus a Claude Design canvas |
| `ewai-create-shorts` | Shorts package + Elgato prompter file in `yt_shorts/`, from a long-form package or standalone (a book, a creator's video, something Sam did) |

`ewai-publish-video` lives in the `yt_uploader` repo, next to the code it drives.

The channel's angle lives in one file, `ewai-create-yt-script-package/references/channel-positioning.md`. The idea, research, script and Shorts skills all read it.

Production order: `/ewai-find-video-ideas` (when you need an idea) → `/ewai-research-video-topic` → `/ewai-create-yt-script-package` → `/ewai-create-yt-visualizations` → `/ewai-edit-video` → `/ewai-publish-video`. `ewai-create-thumbnails` runs by itself at the end of the edit's export, or before publishing if the package has no thumbnails.

Shorts: `/ewai-create-shorts` → record in OBS → `/ewai-edit-video` → `/ewai-publish-video`.

## How it's wired

Each skill folder here is symlinked into `~/.claude/skills/` so Claude Code picks it up:

```bash
ln -s ~/Claude/skills/<skill-name> ~/.claude/skills/<skill-name>
```

The checker is an agent, so it needs its own link:

```bash
mkdir -p ~/.claude/agents
ln -s ~/Claude/skills/ewai-check-edit/agents/ewai-checker.md ~/.claude/agents/ewai-checker.md
```

Claude Projects threads run in the cloud and can't see `~/.claude/skills/`. They load skills from this repo's `.claude/skills/` instead, so each skill is also linked there. When you add a skill, add its link and commit it:

```bash
cd ~/Claude/skills && ln -s ../../<skill-name> .claude/skills/<skill-name>
```

On a new machine: clone this repo to `~/Claude/skills`, then create the symlinks above.
