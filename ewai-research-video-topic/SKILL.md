---
name: ewai-research-video-topic
description: Step 0 of an Everyday With AI video, before ewai-create-yt-script-package. Research and challenge a specific angle and hook for a video, then create or refine the single controlling Markdown outline (video-plan.md) that ewai-create-yt-script-package reads. Use for a new video idea, a broad AI feature or release, a project with files or a working demo, or an existing outline that needs a defensible angle ("research this video idea", "is this topic covered already", "find an angle for video 18", "sharpen this outline"). Compares nearby YouTube, Reddit and other social coverage, verifies the product behavior and looks for a practical demonstration with a visible payoff. Not for writing the script or package itself.
---

# EwAI - Research Video Topic

Produce one controlling Markdown outline in the video project. Lead with a specific claim or question and a result the viewer can see on camera. Give the viewer a reason to watch beyond the release announcement.

## Where this fits

`/ewai-find-video-ideas` (optional) → **this skill** → `/ewai-create-yt-script-package` → `/ewai-create-yt-visualizations` → `/ewai-edit-video` → `/ewai-publish-video`.

The outline this skill writes is the controlling outline that `/ewai-create-yt-script-package` annotates in place. Don't run the next skill automatically.

## Research tools

- **Web and social search:** `firecrawl_search` (and `firecrawl_scrape` for a specific page), or `WebSearch`. Use `site:` filters for youtube.com, reddit.com, x.com, instagram.com, news.ycombinator.com, github.com.
- **YouTube videos:** read a candidate's description and chapters with `firecrawl_scrape`, and its transcript with `supadata_transcript` when available, to check what it actually demonstrates.
- **Primary docs:** official docs, release notes and changelogs via `firecrawl_scrape`.
- When a connector is unavailable, use another and record the access gap.

## 1. Find the project and the concrete starting point

- Use the supplied project folder, or the current video project when clear. Find and read its existing controlling outline and relevant project files, app state, assets, notes, or known constraints. Update the existing outline in place. If none exists, create `video-plan.md` in that project. Ask when multiple outlines are equally plausible or a missing decision materially changes what can be demonstrated.
- Read `ewai-create-yt-script-package/references/channel-positioning.md` first and run the idea through its four-part test. If the idea fails, suggest the closest version that passes before researching further.
- Identify the intended viewer, their concrete problem, and what Sam can credibly show. The default viewer is the one in the positioning file: someone who leads work or a team, uses ChatGPT or Claude, and isn't a developer. Describe their problem in their words, not the tool's. Prefer a specific feature, setting, file format, released capability, real project file or workflow. A project asset can supply the example. The video's hook should explain why the feature matters to the viewer.
- Carry over user-approved creative decisions, length, and production constraints. Prefer material Sam can build or test in the available environment. Distinguish what is already working from what needs a test.
- Keep private names, file contents, account data, and secrets out of public searches. Search public feature names and sanitized descriptions.

## 2. Research the coverage

1. **Verify the capability.** Use primary product documentation, release notes, or a changelog for the feature, supported platform and version, availability, and any limitations that affect the demo. Check dates when the angle depends on what just shipped. Treat screenshots, community reports and marketing as leads for questions to test.
2. **Map the neighborhood.** Search YouTube and Reddit, then look for public discussion on X, Instagram, and other relevant venues such as product forums, Discord pages indexed publicly, Hacker News, or GitHub discussions. Try direct public pages and domain-filtered web search where helpful. Record which platforms yielded usable evidence, which only yielded snippets, and which were inaccessible. Extend the search to a useful substitute when needed.
3. **Search for the exact premise.** Search the broad feature first, then combinations of the feature, workflow, condition, outcome and proposed hook. Use alternate terminology and relevant dates. Open the strongest candidates and inspect descriptions, chapters, transcripts, actual post text, or demos when available. Check whether a source merely mentions the behavior, explains it, or already demonstrates essentially the same result. Keep the closest examples and credible counterexamples, including posts that weaken the angle.
4. **Use coverage as a sample.** Do not infer demand from a single viral result or weak engagement. Distinguish a viewer question from evidence of saturation. Separate directly reviewed content from search snippets. Describe a gap as “underrepresented in the sources checked” with platform and access limits. Avoid unsupported “first,” “nobody has covered this,” and search-result-count claims.

## 3. Select an angle and write the hook

- Compare two to four distinct angles where the evidence supports them. For each, identify the viewer, their payoff, the closest competing treatment, the footage that would prove the angle, and the main risk. Rewording a title does not create a distinct angle.
- Prefer the idea with a clear viewer payoff, a meaningful difference from the closest coverage, and a result Sam can film. Between two good ideas, pick the one where more happens to Sam. If the best idea overlaps with existing coverage, narrow it to a different audience, workflow, constraint, comparison, or result worth showing. State the real difference.
- Express the choice as one sentence that includes **the concrete starting point, what changes, and the visible consequence**. Draft a spoken hook and a working title that promise the same result. A release or product name can establish context. Give the title a specific action, result, or question, and word it by the title rules in section 12 of `ewai-create-yt-script-package/references/story-structure-playbook.md`: the viewer's search words, not Sam's own names for things, 60 characters or fewer. Name the result the first ten seconds will show; a post, quote or announcement is context, not the opening. Write the spoken hook by the spoken voice guide (rules 1 and 2): the result, then one everyday comparison, and the problem before any tool name. Suggest a "Say you're a [job]…" example for each main beat so the script skill has one ready.
- Build the outline around the result. Show the before, make the change, and show the outcome. Use the real interface or data when it supports the claim. Put a visible result near the opening to earn attention. Any test Sam runs to confirm the result happens in preflight: the outline's filmed beats show what came out, not the test setup, scoring, re-runs or checks of Claude's output. Extend the runtime with more use cases or a useful exception, not with verification.
- Match the claim to the evidence. Use a question or test title while the result is unknown. Record the precise preflight and give alternate wording or an alternate beat if the result differs. Respect capture constraints. An outline should identify repeatable demo milestones and any native-app or permission checks without promising unverified automation.

## 4. Write, challenge, and revise the outline

Write the outline, then reread it as a skeptical viewer and a competing creator. Search the strongest counter-query for the chosen claim. Revisit an angle or narrow the title when new results show closer overlap than expected. Edit the outline after the challenge. Do not leave the user with a list of fixes you can make yourself.

- **Specificity:** Could the title fit several unrelated AI announcements? Can the opening name the feature, input or workflow and the outcome in plain language?
- **Differentiation:** What exactly did the nearest source already show? Is the difference meaningful to this viewer? How much of the search could be inspected?
- **Payoff and proof:** What will viewers learn or be able to do? What visible before-and-after, comparison, or result backs the claim? Is it feasible with the files, version and access available?
- **Positioning:** Could Claude have made this video without Sam? Does it stay within the positioning file's limits?
- **Story and production:** Does each beat lead to the promised payoff? What should be cut, moved earlier, or added? Do the screen actions, expected states, conditional wording and rough timing give `/ewai-create-yt-script-package` enough to work with?
- **Accuracy:** Do sources support the claim? Are dates, availability, prior work, and untested outcomes represented accurately? Does the challenge expose any remaining decision Sam actually needs to make?

## Outline handoff

Adapt the project's established headings. Keep one outline as the source of truth. When starting from a blank file, use this shape:

- **Working title and spoken hook.** Give the recommended angle, the intended viewer, and what they will see or learn.
- **Sam's part.** The three questions from the positioning file, worded for this video, with Sam's answers or `[Sam: …]` placeholders. Ask Sam for them when you hand over the outline.
- **How-to for the description.** The setup steps, definitions and prompts that stay out of the script.
- **Why this angle.** Include the strongest adjacent coverage, the specific difference, and decisive tradeoffs for alternatives. Provide ordinary Markdown source links and identify access gaps. Separate primary capability evidence from coverage evidence.
- **Timed outline.** Give rough sections with what Sam explains, what the viewer sees, and the proof or result for each sequence. Link relevant project files using relative paths. Mark timings as planning estimates.
- **Demo and claim checks.** State what already works, what needs verification, and what alternate framing fits if a key result fails.
- **Challenge and revisions.** Record the strongest objection or counterexample, the counter-query and date checked, what changed in the outline, and which uncertainties still matter.

Save the refined outline in the video project folder, not in a production package folder. Preserve user-authored notes and any existing explicit production contracts. If an approved change makes a previous contract obsolete, flag it for the package pass instead of inventing replacement cues. Deliver the outline path, selected angle, and key remaining check. The outline is the input to `/ewai-create-yt-script-package`. Run that skill separately when requested.

## Calibration example

Starting point: an AI assistant can install an artifact as a Mac app, and Sam has a real YouTube snapshot and channel tracker. A broad install walkthrough competes with existing feature explainers. A narrower test asks whether one message in the original chat changes the app already in the Dock. Install and film the first tracker, request a shortlist, return to the same app, and check the new Save control on the same row. If that fails, keep the result and use the test framing. The tracker file makes the workflow concrete, while the before-and-after proves the angle.
