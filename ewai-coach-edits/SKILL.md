---
name: ewai-coach-edits
description: The coach for Everyday With AI video editing. Reads the edit scores and the lessons from Sam's own fixes, suggests one small change to the ewai-edit-video skill, tests it on a copy against past edits, and shows Sam before and after. Nothing changes until Sam says yes. Use when Sam says "run the coach", "what should the editing skill learn", "improve the editing skill", "suggest an edit rule" or "/ewai-coach-edits". Not for checking one edit (ewai-check-edit) or editing a video (ewai-edit-video).
---

# Coach the editing skill

One suggestion at a time: one rule, in one place, tested on a copy. Sam approves every change.

**Never edit `ewai-check-edit/checks.md`**, the checker, or a test to make a suggestion look better. The only live file this skill changes is one `.md` of `ewai-edit-video`, and only through `decide --yes`, after Sam's yes in chat. Never commit or push unless Sam asks.

`$C` below is `python3 ~/.claude/skills/ewai-coach-edits/scripts/coach.py`. Everything is saved in `~/Desktop/Everyday With AI/edit_scores/coach/`.

## 1. Pick one fault

`$C brief` lists the faults that keep coming back, how each can be tested, and past suggestions.

- Pick one that happened in two or more videos, or one that Sam had to fix. One video is not a pattern.
- It must have a test. If the brief says "nothing yet", build the test first (section 5) or pick another.
- Skip anything Sam already said no to, unless there is new evidence.
- Read the part of `ewai-edit-video` that covers it, and find **why** the skill let it through. If a rule is already there and was ignored, make that rule clearer instead of adding a second one.

If nothing qualifies, say so and stop. No suggestion is a fine answer.

## 2. Make the change in a copy

`$C new --name <short-name> --question <N> --why "<the faults, and why the skill let them through>"`

Edit one file under `runs/<name>/new/`, then run `$C diff --name <short-name>`. It refuses more than one place or more than 12 lines. Write a general rule: never mention the test video, its words or its timestamps.

## 3. Test it

| Fault | Test |
|---|---|
| Captions (13) | `v19-captions` and `v20-captions` |
| What is on screen, shot length, clips running out, share of graphics (9, 10, 11, 17) | `v20-picture` |
| Cuts (1–4) | Section 7 of `ewai-check-edit`: cut the raw takes in a separate Tella copy, then `practice-cut`. Ask Sam before making the copy |

For a captions or picture test:

1. `$C build --name <name> --test <test> --out <new scratchpad folder>` makes folders `a` and `b`. One has the change, and the folders don't say which.
2. Start one fresh agent per folder with exactly the prompt it prints, both on the same model, at the same time. Add nothing: no hint about the fault, the change or the other folder. Don't do the job yourself, because you know the answers.
3. `$C score --name <name> --test <test> --out <folder>` compares both.

Run every test of that kind. If the difference is a single fault, or one run looks odd, build and run it once more: two agents with the same instructions don't do the same thing twice. Report every run, including the bad ones.

- **Worse:** drop it. `decide --no` with the reason, and tell Sam.
- **No difference:** say so, and drop it with `decide --no` and a reason that starts with "Dropped by the coach, not by Sam". It can come back if the same question fails on a new video.
- **The old skill passes too:** the test didn't bring the fault back. See whether the prompt gives something away that a real edit doesn't have. Fixing that is allowed once, with a note in `test.json` under `changed`, and Sam sees the results from before and after the fix. If it still passes, the fault may be chance rather than a missing rule: say so.
- **Better, but further from the approved result:** read what else changed before suggesting it.

## 4. Show Sam, then stop

Short, in this order: the fault and the videos it happened in, the exact rule (the diff), a before and after table with one row per run, what the test doesn't show, then one question: use it or not?

Sam's yes: `$C decide --name <name> --yes`. It stops if the live skill changed since the copy was made. Sam's no: `$C decide --name <name> --no --why "<Sam's reason>"`, so it isn't suggested again.

Whether a rule really works shows in the **First try** column of `SCORES.md` on the next videos. If the same question fails again after its rule was added, tell Sam and suggest changing or removing the rule.

## 5. What the tests can and can't show

- **Captions test:** Tella's raw captions, the script and the sound go in, cleaned captions come out. Scored on faults the checker found and that were confirmed, plus how far the result is from the approved captions. A changed name or number style counts as a difference too, so read the number as a warning, not a grade.
- **Picture test:** the transcript, the edit map and a list of what each clip shows go in, a plan of what is on screen comes out. Scored on moments with a known right clip, plus moments that were right and must stay right. It is a plan, not a finished video: **zooms, readable text, framing, overlays, sounds and anything about how it looks are not tested.** Rules about those need a test render in Tella and Sam's eyes.
- The tests are few and come from past videos, so a pass means "it fixes this and breaks nothing here", not "it always works".

**Adding a test** after a video with a confirmed fault: make `tests/<name>/` with `inputs/` (what the editor would have had, before the fix) and `test.json`, using an existing test as the pattern. For captions, save Tella's raw `.srt` before it is cleaned. Before using it, run `$C check` on the faulty version and the approved one: the first must fail and the second must pass, except where the fix was a new recording. List only faults that were confirmed, never the coach's own opinion.
