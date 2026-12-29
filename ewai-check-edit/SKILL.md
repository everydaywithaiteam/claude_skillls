---
name: ewai-check-edit
description: Independently check a finished Everyday With AI edit (long-form or Shorts) against Sam's fixed yes/no questions. A script measures the edit (fresh transcript, repeats, clipped words, pauses, shot lengths, captions, frames, head position), then a separate read-only agent that never saw the editing chat answers each question with timestamps, and a scorecard is saved with the video. ewai-edit-video runs it before reporting an edit and after an export. Also use when Sam says "check video 20", "grade this edit", "run the checker" or "/ewai-check-edit".
---

# Check an edit

The editor never grades its own work. This skill collects evidence, hands it to the `ewai-checker` agent, and saves the score. It changes nothing in Tella, in the export or on YouTube.

- [checks.md](checks.md): the questions. Only Sam adds, removes or rewords one. Never edit it to make an edit pass.
- [agents/ewai-checker.md](agents/ewai-checker.md): the read-only grader (Read, Grep, Glob).
- [scripts/collect_evidence.py](scripts/collect_evidence.py): the measurements. About two minutes for a 14-minute video.
- [scripts/edit_log.py](scripts/edit_log.py): the memory. Scores, what Sam changed after each handover, and the practice edits, all in `~/Desktop/Everyday With AI/edit_scores/`. Sam reads `SCORES.md` there. Never show any of it to the checker.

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
- **Before an export**, leave out `--video` and `--srt`. Only questions 1, 2, 4, 7, 9, 12 and 17 can be answered, and most of 3.
- **Recorded in Tella, so no raw files:** check after the export with `--video`, without `--takes`.
- After an export, use the file as it came from Tella. A length that differs from the timeline by over a second stops the script: they aren't the same edit.
- `--report` is a text file with the edit report and the recording session's cleanup summary. Questions 15 and 16 need it.

**Shorts.** `--out <folder> --shorts yt_shorts/*-export.mp4` makes one subfolder per Short.

- The cuts and captions are read from Tella, using the video ids in `yt_shorts/tella_uploads.json`. Check before the Tella copies are deleted or edited again: a length that differs by over half a second is refused, but a caption changed after the export is not noticed.
- Raw takes are found in `yt_shorts/` and `yt_shorts/originals/`. If they were moved, add `--takes <files>`. Without them the script can't tell a clipped word from a clean cut, least of all under music.
- It prints one line per Short. "NO CUTS OR CAPTIONS" gives the reason, and the checker will answer "can't tell" on questions 2 and 13 for that Short.
- Seven Shorts take about a minute and a half.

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

Write `<video folder>/edit_checks/<date>_round<N>.md`: the checker's table as it came, then what you confirmed, overturned, fixed, and left for Sam. Never overwrite an earlier one.

Then add it to the score history, every round, including a bad one:

```bash
python3 ~/.claude/skills/ewai-check-edit/scripts/edit_log.py score --video "video NN" \
  --stage handover --round 1 --card "<scorecard .md>" --wrong 9="hidden layer, nothing on screen"
```

- `--stage` is `handover` before Sam sees the edit, `export` for the exported file.
- `--wrong` lists only the questions where every fault the checker named was wrong. If one of them is real, the NO stands.
- Report the count the command prints. The checker sometimes adds up its own table wrong.
- For Shorts, save one card per Short and add `--short`, with a name such as `"video 17 short 3"`.

## 5. Fix and check again

When `ewai-edit-video` called this, it fixes the confirmed faults and runs one more round with a fresh folder and a fresh agent. **Two rounds at most.** Then report what's left. When Sam ran it by hand, report and stop: change nothing until Sam says so.

## 6. Learn from Sam's changes

Long-form only. `ewai-edit-video` saves a copy of the edit when it hands it over. Before the export, compare that copy with the edit as it is now. Whatever changed is what Claude and the checker got wrong, or a matter of taste.

```bash
python3 ~/.claude/skills/ewai-check-edit/scripts/edit_log.py compare --video "video NN" --timeline <timeline now.json> --takes <take 1> <take 2> ...
```

Takes are in the clip order of the handover. Then sort every change it lists, once, looking at the moment itself:

- `q1:missed` or `q1:caught`: a fault one of the questions covers, and whether the handover check had flagged it.
- `new:<question>`: a fault no question covers. Word it as a yes/no question.
- `taste`: Sam's choice, not a fault. A restored pause is usually this. When unsure, choose this.
- `tella`: Tella's own change, not Sam's.

```bash
python3 ~/.claude/skills/ewai-check-edit/scripts/edit_log.py lessons --video "video NN" --set 1=q1:missed 2=taste 3="new:Is the ...?"
```

Changes Sam asked Claude to make after the handover count too: they were still left for Sam to find. Tell Sam what was learned in two or three lines. **Don't change a skill or `checks.md` because of it.** Suggest the change, and wait for Sam's yes.

If no handover was saved, say so and skip this. Don't guess what changed.

## 7. Practice edits

Past first cuts with a known list of mistakes, so a change can be tested before it is used on a real video. `practice/<name>/case.json` holds the first cut, Sam's final cut, the mistakes and where the raw takes are. It needs the raw takes to stay where they are.

- **After changing the evidence script or the checker:** for each practice edit, run `practice-build --name <name> --out <new folder>`, start the checker on it with questions 1, 2 and 4, save its table, then run `practice-score`. Keep the change only if it catches more, or as many with fewer false alarms.
- **After changing how `ewai-edit-video` cuts:** cut the same raw takes with the new rules in a separate Tella copy, then run `practice-cut --timeline <new timeline>`. It shows how far the cut is from Sam's final one, next to the first cut.
- **Adding one:** after step 6, run `practice-save` with the takes, the final timeline and a faults file: `[{"from": 431.5, "to": 432.5, "what": "..."}]`, in seconds of the first cut. List only faults confirmed by ear, and write the list before the checker sees the edit.
- An edit used to tune the checker is saved with `--tuned-on`. Its score is a check that nothing broke, not proof the checker is good.

## Report to Sam

Score, confirmed faults with timestamps, what was fixed, what to listen to, and anything the checker couldn't answer and why. Say plainly that it reads stills and doesn't watch motion, so lip sync, music level and the feel of the cuts are still Sam's to judge.
