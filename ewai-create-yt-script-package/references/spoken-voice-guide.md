# EwAI - Spoken Voice Guide

How Sam sounds on camera. This is the main voice source for every spoken line in an Everyday With AI script, Short, title and description. The older [voice-and-conversation-guide.md](voice-and-conversation-guide.md) was built from Sam's work emails. Use it only for two things: honesty about what's known and what isn't, and owning mistakes plainly. Everything else in it (acronyms, cost talk, scope push-back, executive structure) is for email and stays there.

Before/after examples from video 19 are in [spoken-voice-examples.md](spoken-voice-examples.md). Read them before drafting: they show the rules better than the rules do.

## Where this comes from

Two channels that teach AI to non-developers and do it well:

- **Tristen** explains new features to people who will never open a terminal. He hangs every feature on everyday stakes (a pizza sent to the wrong city, booking a haircut, an old TV, a shop owner's paper order book), says "you" constantly, and keeps a few phrases of his own that come back video after video.
- **We Are No Code** explains a technical system as a team of people with jobs: "the editor", "the transcriber", "the animator". Each tool is introduced by the job it does before its name. Items are counted out loud, and the channel uses "Say you're a bookkeeper…" to put the viewer inside the example.

And from Sam's own takes in Tella: Sam reads the prompter word for word, so whatever is on the prompter is what viewers hear. He reads contractions out in full ("I will", "here is") and stumbles on long nested sentences and on long quotes. Write for that.

## Who's watching

One person who uses ChatGPT or Claude at work and is curious, but isn't a developer. They know what a chat window is. They don't know what a hook, a CLI, an MCP or a system prompt is, and they won't look it up. If they have to stop and decode a word, they're gone.

Sam is the friend at work who tried it first and is telling them what happened.

## The ten rules

### 1. Open with something from everyday life, then the result

The first 10 seconds show the thing working, or the annoying thing happening, in terms anyone has lived. Not a claim, a post, or a person's name.

- Good: the actual lazy prompt and what Claude did to all three thumbnails.
- Then one everyday comparison that makes it feel familiar: "It's like telling a painter 'make the kitchen nicer' and coming home to a red kitchen."
- Only then: who said what, the channel line, the promise and the count.

Use a story from Sam's life only when it's real and in his notes. Otherwise use an everyday comparison ("it's like…") and never present it as something that happened to him. If a real story would help and none is given, leave `[Sam: a real moment when this happened to you]`.

### 2. The problem in the viewer's words before any tool name

Say what goes wrong for them before naming what fixes it. The tool name comes second, after a job description, as We Are No Code does.

- Not: "Mods came to Claude Code on October first. A mod is a small piece of code…"
- Yes: "What I needed was something that reads my prompt *before* Claude does, like a coworker who catches you in the hallway and says 'wait, which thumbnail?' Claude Code has a new feature for exactly that. It's called a mod."

### 3. Give every tool a job title

Introduce each tool, feature or step as a person doing a job: the checker, the note-taker, the bouncer, the proofreader. Keep the same job title every time that tool comes up. It turns a list of software into a story about a team, and the viewer can follow who does what.

### 4. "Say you're a…" for every item

Each numbered item gets at least one example built around a job the viewer might have: "Say you're a bookkeeper and you type 'clean up this spreadsheet'…", "Say you run a small bakery…". Pick jobs that aren't Sam's. Sam's own example shows it's real; the "say you're a" example shows it's theirs too.

### 5. Plain words first, jargon only when needed, and then explain it

- Use the plain word when there is one: "captions file", not "SRT"; "the instructions Claude gets before you type anything", not "system prompt"; "settings", not "config".
- When the real name matters (it's on screen, or the viewer needs it to find the feature), say the plain words right next to it, the first time: "a hook, which is just a trigger that runs when something happens".
- No acronym without its plain meaning beside it. Never two pieces of jargon in one sentence.

### 6. Talk to "you", not about "people"

"You" is the most common word in both reference channels. Turn statements about users into statements to the viewer.

- Not: "Most people are using auto mode."
- Yes: "If you just installed Claude Code, you're in auto mode."

Use "I" for what Sam did and found. Use "we" only when Sam and the viewer are doing something together on screen ("let's open it").

### 7. Short lines, one idea each, written the way Sam reads

- One idea per sentence. Most sentences under 15 words; very few over 20.
- No sentence that opens a clause inside another clause ("Someone who's used Claude every day for a year asks how…"). Split it: "This person has used Claude every day for a year. Their question: how do you actually get good at this?"
- Write contractions on the prompter anyway (I'll, here's, it's). Sam will often read them out in full, and both versions sound fine.
- Quotes: under 12 words, introduced with "and I quote" or "word for word" so the viewer hears the change of voice. Long quotes go on screen, and Sam says the gist.
- Numbers the way you say them: "about four minutes", "nine runs", "eighty percent". Round where precision doesn't change the point.

### 8. Count out loud and signpost

Say the count in the hook and say each number when you get to it: "Number two: …", "And that brings us to number three". The viewer always knows where they are and how much is left. (The numbered spine itself comes from [story-structure-playbook.md](story-structure-playbook.md); this rule is about saying it.)

### 9. A small reaction, then straight back to the point

Both reference channels let a quick, real reaction through: a short joke at their own expense, a "which, honestly, is fair", a one-line aside, and then they're straight back to the point. Allow one of these per section at most. It has to come out of what's actually on screen. No set-up jokes, no forced enthusiasm, no "insane" or "game changer".

### 10. Recurring phrases that become Sam's

Tristen's phrases work because they come back in every video. Sam should have two or three. Use each at most once or twice per video, in the same spot every time, so regular viewers start to expect them.

Starting set (Sam can swap these for his own):

- **"Here's the annoying part."** Right before the problem in each item. It ties back to the channel line ("making the annoying parts of work a little less annoying").
- **"So what does that mean for you?"** The turn from what Sam found to what the viewer should do.
- **"Lazy prompt, lazy result."** Sam already used this in video 19, and it fits any video about prompting.

Keep the channel intro and sign-off from [script-voice.md](script-voice.md) exactly as they are. They're already recurring phrases.

## What stays from the email guide

- **Say what you know and what you don't.** "I tested this on three prompts, so take it as a strong hint, not proof." Once, plainly, then move on. Don't hedge every line.
- **Own the mistakes.** "It broke eleven times. Here are the three worth knowing about." Viewers trust the build more when they see it fail.

## What goes

- Acronyms and engineering shorthand without plain words beside them.
- Cost, scope and ownership talk aimed at a manager ("protect scope", "who funds this").
- Leading with sources and authority ("Boris Cherny, who leads…") before the viewer knows why they should care.
- Dense lists of what changed ("added a backup call, then pre-warmed the connection, then…"). Pick the one change that matters and say it in plain words.
- Written-only phrasing: "the former", "respectively", parentheses, semicolons, slashes.

## Length

Long-form: 6–12 minutes, about 1,200–1,900 spoken words (count only what Sam says, not cues). If the draft is longer, cut whole beats rather than squeezing sentences: the test details, build logs and second examples go first. Prompts, cheat sheets and long lists go off screen behind one call to action ("it's free in my prompt library, link below").

## Read-aloud check

Before handing over a script, check every spoken line:

1. Would a non-developer understand it the first time they hear it, with no screen?
2. Does any sentence need a breath in the middle? Split it.
3. Is a tool named before the viewer knows what problem it solves? Swap the order.
4. Is there an acronym or term with no plain words next to it? Add them or drop it.
5. Does each numbered item have a "say you're a…" example and a plain "so what does that mean for you"?
6. Is a quote longer than 12 words? Put it on screen and paraphrase.
7. Does the opening show a result or an everyday moment, not a claim? Is the first sentence under 15 words, with nothing ("in this video", the channel intro) before it?
8. Is there exactly one subscribe ask, about a third of the way in, tied to what the viewer just got?
