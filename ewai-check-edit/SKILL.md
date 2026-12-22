---
name: ewai-check-edit
description: Independently check a finished Everyday With AI edit (long-form or Shorts) against Sam's fixed yes/no questions. A script measures the edit (fresh transcript, repeats, clipped words, pauses, shot lengths, captions, frames, head position), then a separate read-only agent that never saw the editing chat answers each question with timestamps, and a scorecard is saved with the video. ewai-edit-video runs it before reporting an edit and after an export. Also use when Sam says "check video 20", "grade this edit", "run the checker" or "/ewai-check-edit".
---

# Check an edit

The editor never grades its own work. This skill collects evidence, hands it to the `ewai-checker` agent, and saves the score. It changes nothing in Tella, in the export or on YouTube.

- [checks.md](checks.md): the questions. Only Sam adds, removes or rewords one. Never edit it to make an edit pass.
- [agents/ewai-checker.md](agents/ewai-checker.md): the read-only grader (Read, Grep, Glob).
- [scripts/collect_evidence.py](scripts/collect_evidence.py): the measurements. About 60–90 seconds for a 14-minute video.

## 1. Collect the evidence

Use a new, empty folder in the scratchpad for each round, with a neutral name such as `check_a`. Don't put "fixed", "v2" or "after" in it: the checker must not know which version it is grading.

**Long-form.** Save Tella's `get_timeline` with `include: ["all"]` to a file. A large result is saved to a file by itself, and the script reads that file as is. Then:

```bash
python3 ~/.claude/skills/ewai-check-edit/scripts/collect_evidence.py --out <folder> \
  --timeline <timeline.json> \
  --takes <take 1> <take 2> ... \
  --video "<fcp_export>/video NN.mp4" --srt "<fcp_export>/....srt" \
  --clips <visualization and recording .mp4 files> --report <edit report .txt>
```

- `--takes` are the raw OBS files, one per Tella clip, in clip order. With them the script can tell a clipped word from a clean cut.
- **Before an export**, leave out `--video` and `--srt`. Only questions 1, 2, 4, 9, 12 and 17 can be answered, and most of 3.
- **Recorded in Tella, so no raw files:** check after the export with `--video`, without `--takes`.
- After an export, use the file as it came from Tella. A length that differs from the timeline by over a second stops the script: they aren't the same edit.
- `--report` is a text file with the edit report and the recording session's cleanup summary. Questions 15 and 16 need it.

**Shorts.** `--out <folder> --shorts yt_shorts/*-export.mp4` makes one subfolder per Short.

If the script stops with an error, fix the inputs. Never grade without the evidence.

## 2. Start the checker

Start one `ewai-checker` agent with only this:

> Evidence folder: <folder>. This is a long-form edit. Answer every question that applies to L.

Before an export, name the questions it can answer. For Shorts, say each subfolder is one Short and ask for one table per Short, on the questions that apply to S.

Give it nothing else: no video number, no history, no "I fixed the repeat at 2:00", no opinion. If the agent type isn't found, it was installed after this session opened. Tell Sam to open a new session, rather than grading it yourself.

## 3. Confirm each NO

The checker reads still frames and a machine transcript, so it can be wrong. Before acting on a NO, look at that moment yourself: the frame, or a short re-listen of the audio. Record a wrong one as "checker was wrong" with the reason. You may overturn a NO only with evidence from that moment, and Sam sees every one you overturned.

Do the same for "Listen to these": settle what the evidence can settle, and give the rest to Sam as a short list of timestamps.

## 4. Save the scorecard

Write `<video folder>/edit_checks/<date>_round<N>.md`: the checker's table as it came, then what you confirmed, overturned, fixed, and left for Sam. Never overwrite an earlier one. The scores over time show whether the skill is improving.

## 5. Fix and check again

When `ewai-edit-video` called this, it fixes the confirmed faults and runs one more round with a fresh folder and a fresh agent. **Two rounds at most.** Then report what's left. When Sam ran it by hand, report and stop: change nothing until Sam says so.

## Report to Sam

Score, confirmed faults with timestamps, what was fixed, what to listen to, and anything the checker couldn't answer and why. Say plainly that it reads stills and doesn't watch motion, so lip sync, music level and the feel of the cuts are still Sam's to judge.
