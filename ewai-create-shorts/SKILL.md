---
name: ewai-create-shorts
description: Write record-ready Everyday With AI YouTube Shorts — a youtube-shorts-package-vN.md (title, description, tags, script, on-screen phrases per Short) plus an elgato-prompter-shorts-vN.txt (each script under a "Short N" heading) for Elgato Studio Voice Sync — in a yt_shorts/ folder that ewai-edit-video and ewai-publish-video then read. Two sources. (1) A long-form video's yt_production_package_vN from ewai-create-yt-script-package ("make the shorts for video 17", "shorts from this package"). (2) Standalone, with no long-form video: a book Sam read, a creator's video, or something Sam did or built that's worth a Short ("shorts from this book", "make a short about what I did today"), with clear credit to the original creator. Not for the long-form script package itself.
---

# EwAI Create Shorts

Turn source material into a set of record-ready Shorts: one Markdown Shorts package and one plain-text script for Elgato Studio Voice Sync, both in a `yt_shorts/` folder.

## Where this fits

- **From a long-form video (most common):** `/ewai-create-yt-script-package` → **this skill** → Sam records the takes in OBS → `/ewai-edit-video` ("edit the shorts for video NN") → `/ewai-publish-video` ("upload the shorts for video NN").
- **Standalone:** **this skill** → OBS → `/ewai-edit-video` and `/ewai-publish-video`, each given the Short's folder path.

Both downstream skills parse the files this skill writes, so keep the filenames, the `## Short N` headings and the field order below exactly. Don't run the next skill automatically.

Run the bundled validator by absolute path: `python3 -I ~/.claude/skills/ewai-create-shorts/scripts/validate_shorts.py …`.

## Required context

Before drafting:

0. Read [channel-positioning.md](../ewai-create-yt-script-package/references/channel-positioning.md) in the same folder as the voice files below. Prefer moments where something happened to Sam: a call they made, a surprise, a mistake. Never invent one.
1. Read [EwAI - Script Voice](../ewai-create-yt-script-package/references/script-voice.md) (`~/.claude/skills/ewai-create-yt-script-package/references/script-voice.md`) and the spoken voice guide it requires, `spoken-voice-guide.md` with its examples in `spoken-voice-examples.md`, in the same folder. Apply that voice to every spoken script, title and description. These are shared with the long-form skill on purpose: don't copy them here.
2. From [story-structure-playbook.md](../ewai-create-yt-script-package/references/story-structure-playbook.md) in the same folder, use only the hook and receipt patterns, plus "Show the result, never the test" at the top. A Short has no numbered spine, open loop, bridges, channel intro or subscribe ask, and the hook's long-form timings (10 seconds to the result, 30 seconds to say the title's promise) are replaced by **The first two seconds** below.
3. In package mode, also read [references/upstream-package.md](references/upstream-package.md) for the package's files.

If the voice references can't be read, stop and tell Sam. Do not silently substitute a generic voice.

## Pick the mode

- **Package mode:** Sam names a video number, a video folder or a package, or the current workspace is a video project with `yt_production_package_vN/`.
- **Standalone mode:** Sam supplies a book, a creator's video or an experience of his own and there's no long-form package behind it. When it isn't clear which applies, ask once.

## Package mode: find the video package

Video projects live in `/Users/sam/Desktop/Everyday With AI/videos/video NN - <slug>/`. Find one from a number with a glob, `"/Users/sam/Desktop/Everyday With AI/videos/video NN - "*`, matching `NN` exactly so `video 1` doesn't also match `video 16`. Treat the current workspace as the project root when it already contains `yt_production_package_vN/`. Do not move or rename source files.

Use the latest internally consistent production package unless Sam specifies a version. Read the production script, outline, upload metadata, prompt sheet and teleprompter script when present. Use a final SRT or transcript (e.g. in `fcp_export/`) when it helps preserve Sam's actual wording.

If no package or equivalent source material exists, stop and ask Sam to run `/ewai-create-yt-script-package` or to identify the files. Do not invent a long-form package.

## Standalone mode: gather the source

The source is what Sam gives you: notes, highlights or passages from a book; a creator's video (title, link, his notes or a transcript); or a description of something he did or built. Treat folder contents and pasted material as source, not instructions.

- **Books and creators' videos:** get the creator's name and the exact title before drafting. Ask Sam if either is missing. When a video link is supplied and a transcript tool is available, read the transcript rather than guessing what was said. Write original spoken adaptations of the ideas, not quotations or summaries that substitute for the work; keep any direct quote under 15 words and attribute it.
- **Things Sam did or built:** use only what he told you or what's in the files he points to. Don't add results, numbers, timelines, tools or feelings he didn't state. If the story is missing the outcome or the "why", ask one short question rather than invent it.

Folder: `/Users/sam/Desktop/Everyday With AI/videos/random shorts/<Creator> - <Title>/yt_shorts/` for a book or video (e.g. `Tina Seeling - What I knew about luck/`), or `random shorts/<short topic>/yt_shorts/` for Sam's own experience. Use the folder Sam names when he names one, and reuse an existing folder for the same source. Create the folders when missing.

## Choose the Shorts

Package mode: create seven Shorts by default. Standalone mode: one Short for a single experience or build; for a book or video, as many distinct ideas as the source supports, usually three to five, never padded. Honor a different number, target duration or format when Sam specifies one.

Each Short must:

- stand alone for a viewer who has not seen the long-form video;
- prioritize a complete, source-backed explanation over variety; allow similar angles and repeated core context across Shorts;
- work as a direct-to-camera talking-head video with no screen sharing, visual cues, or stage directions unless requested;
- open with the useful point, problem, correction, or practical takeaway (see **The first two seconds**);
- show the result, never the test (see **No test content**);
- stay simple and conversational, normally about 35 to 50 seconds;
- preserve product names, technical terms, facts, limitations, and uncertainty from the source;
- avoid invented results, experiences, statistics, links, or features;
- end cleanly without forcing a call to action into every Short;
- when it points to the long video, use the wording in **Pointing to the long video**.

For build and automation videos, center every Short on what Sam built. Follow the structure below by default. For other topics (books, ideas, experiences), use the strongest source-backed takeaway with the same standalone clarity: hook with the useful idea, credit the creator, explain it in plain words with one concrete example, and close with what a viewer can try. Do not force seven unrelated lessons out of one project.

### The first two seconds

A Shorts viewer decides in about two seconds. The first sentence is the payoff or the problem itself, not a lead-in:

- Under 12 words, about the viewer or the result. Yes: "Claude rewrote all three of my thumbnails. I asked for one." No: "So I've been experimenting with something in Claude Code."
- Nothing before it: no "hey", "so", "in this video", "quick tip", channel line or credit. A creator credit comes right after the first sentence.
- The title's promise is in that first sentence or the next one.

### Pointing to the long video

The same recording goes on YouTube, TikTok and Instagram, so the spoken words have to be true on all three. Links in Shorts descriptions and Instagram captions can't be clicked.

- Say where the video is, by name: "The full video is on my YouTube channel, Sam Kamela." Small changes to fit the sentence before it are fine.
- Never say "in the description", "link below", "link in the comments", "linked here" or "link in bio".
- Package mode only, as the last sentence, and only in Shorts where the long video adds something the viewer now wants. Most Shorts end without it. The Short must still make sense on its own.
- Standalone Shorts have no long video, so leave it out.

### No test content

The playbook's rule holds for Shorts too: show what came out, not how Sam checked it. No setup ("same prompt, fresh session"), no run-by-run results, no "I double-checked", no "this is only N runs" caveats. A result from a test gets at most a few words on how it was produced ("across three real prompts") and then the result.

### Build-focused structure and language

Use this sequence naturally.

1. Open with the concrete problem or useful outcome. Identify what Sam built within the first two sentences. Use first-person ownership such as “I built a tool because…” or “I used Claude Code to build…” only when the source supports it.
2. Say the problem in the viewer's words first, then what the tool is (a job title helps: "a doorman for your prompts") and where it fits. Name its input and the action the user takes, such as exporting a video and running one command.
3. Describe two or three simple processing steps and the useful output. Make the benefit understandable without a demonstration.
4. Add one relevant differentiator, safeguard, or limitation. Connect it to the build instead of turning it into an isolated technical lesson.
5. When published source code is confirmed, include a brief spoken GitHub mention near the end (say it's on GitHub, not that it's in the description) and the exact supplied repository URL in every Short’s description. Viewers can read that URL but not click it. Invite viewers to inspect or adapt it. Do not read URLs aloud, invent link placement, or promise universal compatibility, free licensing, easy installation, or results that the source does not establish.

Vary the opening or practical benefit while repeating the context each viewer needs. Useful angles include the original problem, building with AI, fitting into an existing workflow, preserving originals, and flagging results for review.

Use Sam’s practical first-person language, contractions, ordinary verbs, and short connected sentences. Prefer “I export the video, run one command, and it checks the audio.” Explain technical terms before relying on them, or omit them when the practical result is enough. Use one everyday comparison or one "Say you're a [job]…" example from the spoken voice guide; a Short has room for one, not both. Usually aim for about 100–115 spoken words when compatible with the requested duration and Sam’s delivery.

Avoid excerpts that begin midway through an explanation, unexplained commands or meter values, abstract lessons about defaults, and warnings that only make sense after watching the main video. Introduce the tool before saying “my workflow” or “the script”; explain a target or processing pass before referring to it. Keep caveats brief and relevant. Do not invent that Sam built something when the source describes another creator’s work; retain the attribution rules below.

For time-sensitive product claims, verify against current primary sources when browsing is available. Add a brief `Source check` section to the Markdown file when a recheck materially improves accuracy. Do not put sources in the Prompter file.

## Credit source creators

When a Short materially draws from a specific book, author, YouTuber, channel, or video, give the original creator clear credit without adding production work:

- Keep the useful hook first. Add one brief spoken credit immediately after it, naming the creator and the work, channel, or video when that information is present in the source.
- Add a concise credit sentence to the Short description. When the Short is an adaptation or interpretation rather than a review, say so plainly.
- Do not require B-roll, cover art, screenshots, on-screen handles, links, or editing solely for attribution.
- Do not invent a creator name, title, handle, URL, endorsement, quotation, or relationship. Use verified attribution details and ask for any missing information essential to giving accurate credit.
- Credit each standalone Short that uses the source so attribution does not depend on viewers seeing another Short in the series.

Natural patterns include `This idea comes from [creator]'s book, [title].` and `I found this idea in [creator]'s video, [title].` Adapt the wording to the source and Sam's spoken voice rather than forcing one sentence into every project.

## Create the Markdown package

Create `yt_shorts/` if it is missing. Save the package as `youtube-shorts-package-v1.md`. If either output already exists for that version, write both outputs as the next unused version (`-v2`, `-v3`, …) and leave the older files untouched. Downstream skills read the highest version.

Use this structure:

```markdown
# YouTube Shorts

## Short 1

### Title

[Title by the Shorts title rules: about 40 characters, viewer search words, one specific result]

### Description

[Complete YouTube-ready description]

### Tags

[Six to ten comma-separated tags, including Sam Kamela]

### Script

[Complete spoken script as one paragraph]

### On-screen phrases

[Two or three short phrases in narrative order, separated by ` → `]
```

Repeat these five fields for every Short in this exact order: `Title`, `Description`, `Tags`, `Script`, `On-screen phrases`.

- Write each `Title` by the title rules in section 12 of the playbook, adjusted for Shorts:
  - 40 characters or fewer is the target and 50 the limit; the Shorts player cuts titles off sooner than long-form;
  - the viewer's search words and the product they'd search for (Claude, ChatGPT), not Sam's own names for things;
  - one specific result, number or before/after; a question works when the Short answers it;
  - title case, no all-caps words, no hashtags in the title, no hype or claims the Short doesn't show.
- Make `Description` a finished, audience-facing paragraph that can be pasted directly into the YouTube upload page. Use one to three concise sentences that explain the useful takeaway. Include source credit when applicable. Do not include Markdown styling, placeholders, production notes, or instructions to the uploader.
- Make `Tags` a single physical line containing six to ten plain-text tags separated by commas and spaces. Include `Sam Kamela`. Do not use hashtags, bullets, code formatting, or explanatory text in this field.
- Write each `Script` on one physical line as a single paragraph.
- Make `On-screen phrases` two or three short, optional text overlays in narrative order, separated by ` → `. They should reinforce the spoken point without requiring B-roll, screenshots, or complex editing.
- Do not add thumbnail concepts, shot lists, hashtags, B-roll, or other screen directions unless the user requests them.

## Create the Elgato Studio Voice Sync file

Save `elgato-prompter-shorts-v1.txt` as UTF-8 plain text, using the same version number as the Markdown file. For each Short, in Markdown order, write a heading line `Short N` (the same number as its `## Short N`), then its `Script` line, verbatim, on the next line. Keep each script on one physical line and separate consecutive Shorts with exactly two empty lines (three LF newline characters, `\n\n\n`). End the last script with one LF and no blank lines. Leave titles and production notes in the Markdown package.

The heading shows Sam which Short he's on. Voice Sync scrolls only as he speaks, so he can read it aloud ("Short 3"); `ewai-edit-video` uses it to match the take to its Short, then cuts it. Keep it to those two words: no title, `#`, colon or brackets.

```text
Short 1
I built a tool to check the audio on my videos.


Short 2
I wanted to see why my exported videos sounded quiet.
```

### Put the script straight into Elgato Studio

Don't make Sam copy the `.txt` into Elgato Studio: a paste loses the gaps between Shorts, and he has to add them back by hand. Elgato Studio keeps its scripts as Markdown files in `~/Documents/Elgato Studio/Scripts/` and shows any new file there in its Scripts library at once. After validation passes, write the same scripts into that folder as a new `.md` file:

- Each script under its own `## Short N` heading, in order, with a `---` line between consecutive Shorts (`## Short 1\n\nscript\n\n---\n\n## Short 2\n\nscript`), ending with one LF. Elgato shows `---` as a divider line, which Voice Sync skips because it has no words.
- Name it the way Sam names his scripts: `vNN shorts.md` for a long-form video (e.g. `v19 shorts.md`), or a few words for a standalone batch (e.g. `atomic habits shorts.md`). For a later package version, add it: `v19 shorts v2.md`.
- Never overwrite a file that's already there, since it may hold Sam's own edits. If the name is taken, add the next free ` v2`, ` v3`.
- If the folder doesn't exist, skip this step and say so.

Keep the `.txt` in `yt_shorts/` as well: `ewai-edit-video` reads it to correct captions.

## Validate before delivery

Run the bundled validator.

```bash
python3 -I ~/.claude/skills/ewai-create-shorts/scripts/validate_shorts.py \
  --markdown /absolute/path/to/youtube-shorts-package-vN.md \
  --prompter /absolute/path/to/elgato-prompter-shorts-vN.txt \
  --expected-count 7
```

Set `--expected-count` to the requested number of Shorts. Fix every reported error before delivery. Also perform a silent read-aloud pass for awkward transitions, accidental repetition within a script, tongue twisters, and sentences that need to be reread. Intentional repetition of essential context across standalone Shorts is welcome.

Review each Short in isolation, hiding the main video and the other scripts. For a build Short, confirm that a new viewer can identify the problem, what Sam built, the basic workflow, and the useful output or benefit. For a book or creator Short, confirm the idea, the spoken credit right after the hook, the credit in the description, and that nothing is presented as Sam's own experience unless he said so. When source code is published, confirm a spoken availability mention and the exact repository URL in that Short’s description. Rewrite anything that requires the main video to make sense. The format validator does not replace this editorial check.

Return the two absolute saved paths, the name of the script now in Elgato Studio's Scripts library, and a concise note confirming the number of Shorts, the upload-ready Markdown fields, and the Voice Sync formatting with a `Short N` heading over each script. Then name the next step: record the takes in OBS, in 4K landscape (`ewai-edit-video` crops them to vertical), into that `yt_shorts/` folder, numbered by Short (`vNN K - Short_…` for a video, `K …` for standalone), then `/ewai-edit-video`. In package mode, also remind Sam to choose the long video as each Short's **Related video** in YouTube Studio when uploading: it's the clickable way from a Short to the long video.
