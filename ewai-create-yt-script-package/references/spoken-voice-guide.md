# EwAI - Spoken Voice Guide

How Sam sounds on camera. This is the voice source for every spoken line in an Everyday With AI script, Short, title and description.

Before/after examples from video 19 are in [spoken-voice-examples.md](spoken-voice-examples.md). Read them before drafting: they show the rules better than the rules do.

## Where this comes from

Two channels that teach AI to non-developers and do it well:

- **Tristen** explains new features to people who will never open a terminal. He hangs every feature on everyday stakes (a pizza sent to the wrong city, booking a haircut, an old TV, a shop owner's paper order book), says "you" constantly, and keeps a few phrases of his own that come back video after video.
- **We Are No Code** explains a technical system as a team of people with jobs: "the editor", "the transcriber", "the animator". Each tool is introduced by the job it does before its name. Items are counted out loud, and the channel uses "Say you're a bookkeeper…" to put the viewer inside the example.

And from Sam's own takes in Tella: Sam reads the prompter word for word, so whatever is on the prompter is what viewers hear. He reads contractions out in full ("I will", "here is") and stumbles on long nested sentences and on long quotes. Write for that.

## Who's watching

One person who uses ChatGPT or Claude at work, leads work or a team (or soon will), and is starting to hand some of it to AI. They aren't a developer. They know what a chat window is. They don't know what a hook, a CLI, an MCP or a system prompt is, and they won't look it up. If they have to stop and decode a word, they're gone.

Sam is the friend at work who has led teams for years, tried this first and is telling them what happened. The channel's angle is in [channel-positioning.md](channel-positioning.md).

## The rules

### 1. Open on the result, in everyday terms

How the opening is built (result first, first sentence, nothing before the hook) is in section 1 of [story-structure-playbook.md](story-structure-playbook.md). The voice part: describe what's on screen in terms anyone has lived, not as a claim, a post or a person's name. Use a story from Sam's life only when it's real and in his notes. Otherwise use an everyday comparison ("it's like…") and never present it as something that happened to him. If a real story would help and none is given, leave `[Sam: a real moment when this happened to you]`.

### 2. The problem in the viewer's words before any tool name

Say what goes wrong for them before naming what fixes it. The tool name comes second, after a job description, as We Are No Code does.

- Not: "Mods came to Claude Code on October first. A mod is a small piece of code…"
- Yes: "What I needed was something that reads my prompt *before* Claude does, like a coworker who catches you in the hallway and says 'wait, which thumbnail?' Claude Code has a new feature for exactly that. It's called a mod."

### 3. One picture per video, and examples where they help

Use one comparison device per video, not several. Usually that's the anchor analogy from playbook section 3; for a video about several tools, giving each tool a job title (the checker, the note-taker) can be that analogy. Keep the same name every time the tool comes back.

When an item is abstract, add one example built around a job the viewer might have ("Say you're a bookkeeper and you type 'clean up this spreadsheet'…"), with a job that isn't Sam's. Use it where it makes the point land, not in every item: a concrete demo on screen usually needs no extra example.

### 4. Plain words first, jargon only when needed, and then explain it

- Use the plain word when there is one: "captions file", not "SRT"; "the instructions Claude gets before you type anything", not "system prompt"; "settings", not "config".
- When the real name matters (it's on screen, or the viewer needs it to find the feature), say the plain words right next to it, the first time: "a hook, which is just a trigger that runs when something happens".
- No acronym without its plain meaning beside it. Never two pieces of jargon in one sentence.

### 5. Talk to "you", not about "people"

"You" is the most common word in both reference channels. Turn statements about users into statements to the viewer.

- Not: "Most people are using auto mode."
- Yes: "If you just installed Claude Code, you're in auto mode."

Use "I" for what Sam did and found. Use "we" only when Sam and the viewer are doing something together on screen ("let's open it").

### 6. Short lines, one idea each, written the way Sam reads

- One idea per sentence. Most sentences under 15 words; very few over 20.
- No sentence that opens a clause inside another clause ("Someone who's used Claude every day for a year asks how…"). Split it: "This person has used Claude every day for a year. Their question: how do you actually get good at this?"
- Write contractions on the prompter anyway (I'll, here's, it's). Sam will often read them out in full, and both versions sound fine.
- Quotes: under 12 words, introduced with "and I quote" or "word for word" so the viewer hears the change of voice. Long quotes go on screen, and Sam says the gist.
- Numbers the way you say them: "about four minutes", "nine runs", "eighty percent". Round where precision doesn't change the point.

### 7. Count out loud and signpost

Say the count in the hook and say each number when you get to it: "Number two: …", "And that brings us to number three". The viewer always knows where they are and how much is left. (The numbered spine itself comes from [story-structure-playbook.md](story-structure-playbook.md); this rule is about saying it.)

### 8. A small reaction, then straight back to the point

Both reference channels let a quick, real reaction through: a short joke at their own expense, a "which, honestly, is fair", a one-line aside, and then they're straight back to the point. Allow one of these per section at most. It has to come out of what's actually on screen. No set-up jokes, no forced enthusiasm, no "insane" or "game changer".

### 9. Recurring phrases

The channel intro and sign-off in [script-voice.md](script-voice.md) are Sam's recurring phrases; keep them exactly as written. Add another recurring line only when Sam names one. Don't invent catchphrases for him.

## Honesty

- **Say what you know and what you don't**, once, plainly, about the tool: "This only works on the paid plan, and I couldn't get it to run on Windows." Not about Sam's method: no "this is only a few runs" caveats.
- **Own a mistake when it teaches something.** "My first prompt sent it to the wrong file. Here's the one line that fixed it." Show a failure only when the viewer gets the fix.

## What goes

- Acronyms and engineering shorthand without plain words beside them.
- Management jargon ("protect scope", "who funds this"). The viewer may lead a team, but say it the way you'd say it to a friend.
- Leading with sources and authority ("Boris Cherny, who leads…") before the viewer knows why they should care.
- Dense lists of what changed ("added a backup call, then pre-warmed the connection, then…"). Pick the one change that matters and say it in plain words.
- Written-only phrasing: "the former", "respectively", parentheses, semicolons, slashes.

## Length

There's no length cap: a video is as long as its material needs. Cut beats that don't earn their place (test details, build logs, a second example of the same point) rather than squeezing sentences. Prompts, cheat sheets and long lists go off screen behind one call to action (playbook section 10).

## Read-aloud check

Before handing over a script, check every spoken line:

1. Would a non-developer understand it the first time they hear it, with no screen?
2. Does any sentence need a breath in the middle? Split it.
3. Is a tool named before the viewer knows what problem it solves? Swap the order.
4. Is there an acronym or term with no plain words next to it? Add them or drop it.
5. Does each abstract item have a concrete example, and does the video use only one comparison device?
6. Is a quote longer than 12 words? Put it on screen and paraphrase.
7. Does the opening show a result or an everyday moment, not a claim? Is the first sentence under 15 words, with nothing ("in this video", the channel intro) before it?
8. Is there exactly one subscribe ask, about a third of the way in, tied to what the viewer just got?
