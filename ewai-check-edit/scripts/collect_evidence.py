#!/usr/bin/env python3
"""Measure a finished edit so the read-only checker can grade it.

Long-form after export:
  collect_evidence.py --out DIR --timeline T.json --video "fcp_export/video 20.mp4" --srt X.srt
Add --takes to that when the raw files exist: it can then tell a clipped word from a clean cut.
Long-form before export, from the raw takes and Tella's cut list:
  collect_evidence.py --out DIR --timeline T.json --takes TAKE1.mp4 TAKE2.mp4 ...   (one per clip, in clip order)
Shorts:
  collect_evidence.py --out DIR --shorts yt_shorts/*-export.mp4
The cuts and captions come from Tella, by the video ids in the tella_uploads.json beside the Shorts. The raw takes are
looked for there and in originals/; if they are somewhere else, add --takes FILES.

T.json is Tella get_timeline with include=["all"], saved as is.
The script only reads its inputs. It lists suspects; it never decides pass or fail.
"""
import argparse, difflib, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

SR = 16000
MODEL = 'mlx-community/whisper-large-v3-turbo'
HERE = os.path.dirname(os.path.abspath(__file__))


def ts(sec):
    return '%d:%05.2f' % (int(sec // 60), sec % 60)


def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower())


def audio(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, check=True)
    return np.frombuffer(r.stdout, np.float32)


def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                       stdout=subprocess.PIPE, check=True)
    return float(r.stdout)


def transcribe(x, offset=0.0):
    import mlx_whisper
    r = mlx_whisper.transcribe(x, path_or_hf_repo=MODEL, word_timestamps=True, language='en',
                               condition_on_previous_text=False)
    return [dict(w=w['word'].strip(), s=w['start'] + offset, e=w['end'] + offset)
            for g in r['segments'] for w in g['words'] if norm(w['word'])]


def level(x, a, b):
    """Loudness in dB of seconds a..b."""
    y = x[max(0, int(a * SR)):max(0, int(b * SR))]
    return -99.0 if len(y) == 0 else float(20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-6))


def around(words, t, before=8, after=8):
    i = next((k for k, w in enumerate(words) if w['s'] >= t), len(words))
    return ' '.join(w['w'] for w in words[max(0, i - before):i]) + ' || ' + ' '.join(w['w'] for w in words[i:i + after])


def find_repeats(words):
    n = [norm(w['w']) for w in words]
    out, seen = [], set()
    for i in range(len(n)):
        for j in range(i + 1, min(i + 60, len(n))):
            if (i, j) in seen or n[i] != n[j]:
                continue
            k = 0
            while j + k < len(n) and i + k < j and n[i + k] == n[j + k]:
                seen.add((i + k, j + k))
                k += 1
            gap = j - (i + k)
            if k >= 4 or (k == 3 and gap <= 8) or (k == 2 and gap <= 6) or (k == 1 and gap == 0):
                out.append((words[i]['s'], words[j]['s'], k, ' '.join(w['w'] for w in words[i:j + k])))
    return out


def kept_segments(cuts, raw):
    segs, p = [], 0
    for c in sorted(cuts, key=lambda c: c['startTimeMs']):
        if c['startTimeMs'] > p:
            segs.append((p, c['startTimeMs']))
        p = max(p, c['startTimeMs'] + c['durationMs'])
    if raw > p:
        segs.append((p, raw))
    return [(a / 1000, b / 1000) for a, b in segs]


def speech_floor(x):
    f = x[:len(x) // 160 * 160].reshape(-1, 160)
    db = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-6)
    return float(np.percentile(db, 75)) - 18      # louder than this is probably voice


def srt_words(srt):
    c = []
    for b in re.split(r'\n\s*\n', open(srt, encoding='utf-8-sig').read().strip()):
        l = b.split('\n')
        if len(l) < 3 or '-->' not in l[1]:
            continue
        c += [(norm(x), x) for x in ' '.join(l[2:]).split() if norm(x)]
    return c


def captions(c, words, w):
    a = [norm(x['w']) for x in words]
    w.write('Audio words %d, caption words %d. Whisper can mis-hear too, so judge each difference.\n' % (len(a), len(c)))
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, [x[0] for x in c], autojunk=False).get_opcodes():
        if op != 'equal':
            w.write('%s  AUDIO "%s"  CAPTION "%s"\n' % (ts(words[min(i, len(words) - 1)]['s']),
                    ' '.join(x['w'] for x in words[i:j]), ' '.join(x[1] for x in c[k:m])))


def big(v, d):
    """A graphic that takes over the picture. Small cards and title strips leave Sam as the shot."""
    f, g = v['dimensions'], d['video']['dimensions']
    return f['width'] * f['height'] >= .25 * g['width'] * g['height']


def run_on(raw, t, step, floor):
    """Seconds of unbroken sound in the raw take from a cut point into the removed part."""
    n = 0
    while n < 50 and level(raw, *sorted((t + step * n * .02, t + step * (n + 1) * .02))) > floor:
        n += 1
    return n * .02


def shots(d):
    ev, meta = [], []
    det = {c['clipId']: c for c in d['details']['clips']}
    for c in d['clips']:
        q, o = det[c['id']], c['timelineStartMs']
        # Tella gives no times for a layout that covers the whole clip. It goes first, so timed ones win.
        lays = sorted((l for l in q.get('layouts', []) if l['id'] != 'base'), key=lambda l: 'startTimeMs' in l)
        lays = [{'startTimeMs': 0, 'durationMs': c['durationMs'], **l} for l in lays]
        for x in range(0, c['durationMs'], 100):
            k, src = 'face', None
            for l in lays:
                if l['startTimeMs'] <= x < l['startTimeMs'] + l['durationMs']:
                    k, src = ('screen', l['media'][0].get('sourceId')) if l.get('media') else ('face', None)
                    if k == 'face' and l['layout'].get('kind') != 'fullscreen':
                        k, src = 'layout', json.dumps(l['layout'])
            for v in q.get('overlays', []):
                if big(v, d) and v['startTimeMs'] <= x < v['startTimeMs'] + v['durationMs']:
                    k, src = 'graphic', v.get('sourceId')
            ev.append((o + x, k, src))
        for l in lays:
            meta.append((o + l['startTimeMs'], l['durationMs'], l.get('transitionStyle'), json.dumps(l['layout']), l.get('media')))
        for v in q.get('overlays', []):
            meta.append((o + v['startTimeMs'], v['durationMs'], v.get('transition'),
                         'overlay %s %sx%s' % (v.get('name'), v['dimensions']['width'], v['dimensions']['height']), v))
    s, a = [], ev[0]
    for e in ev[1:] + [(d['video']['durationMs'], None, None)]:
        if e[1:] != a[1:]:
            s.append((a[0] / 1000, e[0] / 1000, a[1], a[2]))
            a = e
    return s, meta


def grab(video, t, path, vf='scale=1280:-2'):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % max(0, t), '-i', video, '-frames:v', '1', '-vf', vf, path],
                   stdin=subprocess.DEVNULL)


def second_listen(words, x, floor, out):
    """Whisper tidies speech: it can drop a repeat and leave a loud "pause" or one long word. Re-hear those spots alone."""
    spots = []
    for p, q in zip(words, words[1:] + [None]):
        if p['e'] - p['s'] > .9:
            spots.append((p['s'], p['e'], 'one word "%s" lasts %.1fs' % (p['w'], p['e'] - p['s'])))
        if q and q['s'] - p['e'] > .45:
            loud = sum(level(x, z, z + .05) > floor for z in np.arange(p['e'] + .1, q['s'] - .1, .05))
            if loud >= 4:
                spots.append((p['e'], q['s'], 'sound with no words for %.1fs' % (q['s'] - p['e'])))
    with open(out + '/second_listen.txt', 'w') as w:
        w.write('Q1, Q3. Spots where the transcript may be hiding a repeat or a noise, heard again on their own.\n'
                'FIRST is the main transcript, AGAIN is the short re-listen. If AGAIN has extra or repeated words, they are probably in the video.\n')
        for a, b, why in spots:
            lo, hi = max(0, a - 1.2), min(len(x) / SR, b + 1.2)
            first = ' '.join(q['w'] for q in words if lo - .1 <= q['s'] < hi)
            heard = []
            for l, h in ((lo, hi), (a - .1, b + .1)):
                y = x[int(max(0, l) * SR):int(h * SR)]
                heard.append(' '.join(q['w'] for q in transcribe(y)))
            prev = [q for q in words if q['e'] <= a + .02][-3:]
            w.write('%s  %s\n    FIRST "%s"\n    AGAIN "%s"\n    ONLY THIS SPOT (%s to %s) "%s"\n' % (ts(a), why, first, heard[0], ts(a), ts(b), heard[1]))
            if prev:
                w.write('    Already finished before this spot: "%s" (ended %s). If ONLY THIS SPOT has those words, he said them again.\n' % (
                    ' '.join(q['w'] for q in prev), ts(prev[-1]['e'])))


def across_cuts(x, segs):
    """Whisper hides a line started twice when it hears both starts together, so hear each side of a cut apart.
    Six short pieces share one pass, with silence between them, because a pass costs the same however short it is."""
    pairs = list(zip(segs, segs[1:]))
    gap = np.zeros(int(1.5 * SR), dtype=np.float32)

    def hear(pieces):
        out = []
        for i in range(0, len(pieces), 6):
            y, at, n = [gap[:SR // 4]], [], SR // 4
            for a, b in pieces[i:i + 6]:
                q = x[int(a * SR):int(b * SR)]
                at.append(n / SR - .7)
                y += [q, gap]
                n += len(q) + len(gap)
            w = transcribe(np.concatenate(y))
            for lo, hi in zip(at, at[1:] + [1e9]):
                out.append([q['w'] for q in w if lo <= (q['s'] + q['e']) / 2 < hi])
        return out

    def same(a, b):
        """Do the last words before the cut start the line that follows it?"""
        l, m, best = [norm(w) for w in a], [norm(w) for w in b], 0
        for i in range(max(0, len(l) - 6), len(l)):
            for j in range(min(3, len(m))):
                k = 0
                while i + k < len(l) and j + k < len(m) and l[i + k] == m[j + k]:
                    k += 1
                best = max(best, k)
        return best > 1 or (best == 1 and l[-1] == m[0])
    before = [(max(p[0], p[1] - 3), p[1]) for p, q in pairs]
    after = [(q[0], min(q[1], q[0] + 3)) for p, q in pairs]
    out = []
    for p, q, a, b in zip(before, after, hear(before), hear(after)):
        if same(a, b):                            # a word can leak in from the next piece, so hear these two alone
            a, b = hear([p])[0], hear([q])[0]
            if same(a, b):
                out.append((p[1], ' '.join(a[-7:]), ' '.join(b[:7])))
    return out


def suspects(words, x, seams, segs, out, rawcuts=(), music=False):
    floor = speech_floor(x)
    second_listen(words, x, floor, out)
    with open(out + '/repeats.txt', 'w') as w:
        w.write('Q1. Words that appear twice close together. Deliberate repetition is fine; a line read twice is not.\n')
        for a, b, k, t in find_repeats(words):
            w.write('%s and %s  (%d words)  "%s"\n' % (ts(a), ts(b), k, t))
            if len(t.split()) <= 3:
                y = x[int(max(0, a - 1) * SR):int((b + 1.5) * SR)]
                w.write('    heard again alone: "%s"  If it is said once here, the transcript doubled it.\n' % ' '.join(q['w'] for q in transcribe(y)))
        w.write('\nCuts with the same words on both sides, each side heard on its own. The main transcript hides these.\n'
                'If BEFORE ends by starting the line that AFTER starts again, he said it twice.\n')
        for t, l, r in across_cuts(x, segs):
            w.write('%s  BEFORE "%s"  AFTER "%s"\n' % (ts(t), l, r))
    with open(out + '/seams.txt', 'w') as w:
        w.write('Q2. Every cut. "||" marks the seam. dB is the 60 ms each side; voice is above about %.0f dB.\n'
                'LOUD means the cut lands in sound, so a word may be clipped. Whisper can guess a clipped word whole.\n' % floor)
        spot = {q[0]: q[1:] for q in rawcuts} if music else {}
        if music:
            w.write('This file has background music. %s\n' % ('The dB below come from the raw take, without the music.' if rawcuts else
                    'The dB below include it, so LOUD here proves little.'))
        for t in seams:
            l, r = level(x, t - .06, t), level(x, t, t + .06)
            if t in spot:
                raw, c0, c1 = spot[t]
                l, r = level(raw, c0 - .06, c0), level(raw, c1, c1 + .06)
            w.write('%s  before %.0f dB, after %.0f dB %s  %s\n' % (ts(t), l, r,
                    'LOUD-BEFORE ' * (l > floor) + 'LOUD-AFTER' * (r > floor), around(words, t)))
        w.write('\nShort pieces kept between two cuts, or before a pause at a clip start (often a stray scrap):\n')
        for a, b, start in segs:
            inside = [q['w'] for q in words if a - .05 <= (q['s'] + q['e']) / 2 <= b + .05]
            if .1 < b - a < 1.3:
                w.write('%s to %s  %.2fs  peak %.0f dB  words: %s\n' % (ts(a), ts(b), b - a,
                        max([level(x, z, z + .05) for z in np.arange(a, b, .05)] or [-99]), ' '.join(inside) or '(none)'))
                nxt = x[int(b * SR):int((b + 3) * SR)]
                w.write('    this piece alone: "%s"   what follows it, alone: "%s"\n' % (
                    ' '.join(q['w'] for q in transcribe(np.pad(x[int(a * SR):int(b * SR)], SR // 2))[:12]),
                    ' '.join(q['w'] for q in transcribe(nxt))))
                w.write('    If what follows is already a whole sentence start, this piece is a scrap.\n')
        if rawcuts:
            w.write('\nCuts through sound, checked in the raw take. The sound carries on into the removed part without a break,\n'
                    'so the word at that side may be clipped. RAW is what he said there without the cut. HEARD is the finished edit, heard\n'
                    'again on its own across the cut: if every word there is whole and reads right, the cut is fine.\n')
            for t, raw, c0, c1 in rawcuts:
                for side, at, step in (('end of the word before the cut', c0, 1), ('start of the word after the cut', c1, -1)):
                    n = run_on(raw, at, step, floor)
                    if .1 <= n:
                        y = raw[int(max(0, at - 1.5) * SR):int((at + 1.5) * SR)]
                        w.write('%s  %s: %.2fs of sound lost.  HEARD "%s"  RAW "%s"\n' % (
                            ts(t), side, n, ' '.join(q['w'] for q in transcribe(x[int(max(0, t - 1.5) * SR):int((t + 1.5) * SR)])), ' '.join(q['w'] for q in transcribe(y))))
    with open(out + '/gaps.txt', 'w') as w:
        w.write('Q3. Pauses over 0.7 s. Peak above about %.0f dB with no words may be a throat clear or noise.\n' % floor)
        edges = [dict(w='(start)', s=0, e=0)] + words + [dict(w='(end)', s=len(x) / SR, e=len(x) / SR)]
        gaps = [(a['e'], b['s'], a['w'], b['w']) for a, b in zip(edges, edges[1:]) if b['s'] - a['e'] > .7]
        for a, b, p, q in gaps:
            w.write('%s to %s  %.1fs  peak %.0f dB  "%s" ... "%s"\n' % (ts(a), ts(b), b - a,
                    max(level(x, z, z + .05) for z in np.arange(a, b, .05)), p, q))
    with open(out + '/labels.txt', 'w') as w:
        w.write('Q4. Phrases that look like spoken prompter labels or notes to himself.\n')
        text = ' '.join(q['w'] for q in words)
        pos = np.cumsum([0] + [len(q['w']) + 1 for q in words])
        for m in re.finditer(r"(?i)\b(on camera|screen recording|visuali[sz]ation \w+|b[- ]?rolls?|be roll|section \w+|short (?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)|testing|what's the next|where's the|let me (redo|start)|start over|one more time|scratch that)\b", text):
            i = int(np.searchsorted(pos, m.start(), 'right')) - 1
            w.write('%s  %s\n' % (ts(words[i]['s']), ' '.join(q['w'] for q in words[max(0, i - 6):i + 10])))
    return gaps


def write_transcript(words, path):
    with open(path, 'w') as w:
        line = []
        for i, q in enumerate(words):
            line.append(q['w'])
            nxt = words[i + 1]['s'] if i + 1 < len(words) else 1e9
            if len(line) == 1:
                t0 = q['s']
            if q['w'][-1] in '.?!' or len(line) >= 30 or nxt - q['e'] > .7:
                w.write('[%s-%s] %s\n' % (ts(t0), ts(q['e']), ' '.join(line)))
                line = []


def still_spots(video, s, out):
    """Q11. Screen and graphic shots whose picture stops moving until the shot ends."""
    rows = subprocess.run(['ffmpeg', '-hide_banner', '-skip_frame', 'nokey', '-i', video, '-an', '-vf', 'scale=640:-2,freezedetect=n=-60dB:d=4', '-f', 'null', '-'],
                          stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL, universal_newlines=True).stderr
    st = [float(v) for v in re.findall(r'freeze_start: ([\d.]+)', rows)]
    en = [float(v) for v in re.findall(r'freeze_end: ([\d.]+)', rows)] + [1e9]
    with open(out + '/still_pictures.txt', 'w') as w:
        w.write('Q11. Stretches of 4 s or more where nothing on screen moves. A finished terminal or a page being read can sit still.\n'
                'It is a freeze when something was in motion (typing, scrolling, an animation) and stops partway.\n')
        for a, b in zip(st, en):
            for q in s:
                if q[2] != 'face' and min(b, q[1]) - max(a, q[0]) >= 4:
                    w.write('%s to %s  %.0fs still, in the %s shot %s to %s\n' % (ts(max(a, q[0])), ts(min(b, q[1])), min(b, q[1]) - max(a, q[0]), q[2], ts(q[0]), ts(q[1])))


def clip_lengths(files):
    n = {}
    for f in files or []:
        n[os.path.splitext(os.path.basename(f))[0].replace('_4k30', '')] = duration(f)
    return n


def longform(a, out):
    t = open(a.timeline, encoding='utf-8').read()
    d = json.JSONDecoder().raw_decode(t[t.index('{'):])[0]      # a saved tool result may have text around it
    d.setdefault('details', {})
    need = {'cuts', 'layouts', 'overlays'}
    if any(not need <= set(c) for c in d['details'].get('clips', [{}])):
        sys.exit('The timeline needs cuts, layouts and overlays: call get_timeline with include=["all"]')
    known = clip_lengths(a.clips)
    det = {c['clipId']: c for c in d['details']['clips']}
    seams, segs, parts, words, rawcuts = [], [], [], [], []
    clips = d['clips']
    if a.takes:
        if len(a.takes) != len(clips):
            sys.exit('Need one take per clip in order: %d clips, %d takes' % (len(clips), len(a.takes)))
        with ThreadPoolExecutor(4) as ex:
            raws = list(ex.map(audio, a.takes))
    if a.video:
        full = audio(a.video)
        if abs(len(full) / SR - d['video']['durationMs'] / 1000) > 1:
            sys.exit('The video is %.1fs but the timeline is %.1fs: not the same edit' % (len(full) / SR, d['video']['durationMs'] / 1000))
    for n, c in enumerate(clips):
        o, cuts = c['timelineStartMs'] / 1000, det[c['id']].get('cuts') or []
        raw_ms = c['durationMs'] + sum(q['durationMs'] for q in cuts)
        if a.takes:
            raw_ms = round(len(raws[n]) / SR * 1000)
        p, piece = o, []
        ks = kept_segments(cuts, raw_ms)
        for i, (s, e) in enumerate(ks):
            if not a.video:
                piece.append(raws[n][int(s * SR):int(e * SR)])
            segs.append((p, p + e - s, i == 0))
            p += e - s
            if i < len(ks) - 1:
                seams.append(p)
                if a.takes:
                    rawcuts.append((p, raws[n], e, ks[i + 1][0]))
        if n:
            seams.append(o)
        # One clip at a time: a long pass can merge two reads of a line into one
        x = full[int(o * SR):int((o + c['durationMs'] / 1000) * SR)] if a.video else np.concatenate(piece)
        if not a.video and abs(len(x) / SR - c['durationMs'] / 1000) > .3:
            sys.exit('Clip %d: rebuilt %.1fs, Tella says %.1fs. Wrong take or old cut list.' % (n + 1, len(x) / SR, c['durationMs'] / 1000))
        parts.append((x, o))
    s, meta = shots(d)
    pool, early = ThreadPoolExecutor(4), []
    if a.video:                                   # pull frames while Whisper works
        early = start_frames(pool, a.video, out, d, s, meta, sorted(seams))
        early[0].append(pool.submit(still_spots, a.video, s, out))
    for x, o in parts:
        words += transcribe(x, o)
    x = np.concatenate([q[0] for q in parts]) if a.takes else full
    write_transcript(words, out + '/transcript.txt')
    gaps = suspects(words, x, sorted(seams), segs, out, rawcuts)
    if a.srt:
        captions(srt_words(a.srt), words, open(out + '/captions_vs_audio.txt', 'w'))
    with open(out + '/shots.txt', 'w') as w:
        tot = {}
        for q in s:
            tot[q[2]] = tot.get(q[2], 0) + q[1] - q[0]
        T = sum(tot.values())
        w.write('Q17. Share of run time: %s. Face alone %.1f%%, everything else %.1f%%.\n' % (
            ', '.join('%s %.1f%%' % (k, 100 * v / T) for k, v in tot.items()), 100 * tot.get('face', 0) / T, 100 - 100 * tot.get('face', 0) / T))
        w.write('Q9. %d shots, average %.1f s. UNDER-8 marks shots shorter than 8 s.\n' % (len(s), T / len(s)))
        for q in s:
            w.write('%s to %s  %.1fs  %s %s\n' % (ts(q[0]), ts(q[1]), q[1] - q[0], q[2], 'UNDER-8' if q[1] - q[0] < 8 else ''))
        w.write('\nQ11/Q12. Layouts and overlays, in layers: start, length, transition, what. For Q9 use only the shot list above;\n'
                'a short layer here can be hidden under another.\n')
        for m in sorted(meta, key=lambda m: m[0]):
            extra = ''
            if isinstance(m[4], list) and m[4]:
                extra = json.dumps(m[4])
            elif isinstance(m[4], dict):
                extra = json.dumps({k: m[4][k] for k in m[4] if k in ('type', 'animation')})
                n = known.get(str(m[4].get('name')).replace('_4k30', ''))
                if n:
                    extra += '  source clip %.1fs %s' % (n, 'SHORTER THAN ITS SECTION' if n + .1 < m[1] / 1000 else 'long enough')
            w.write('%s  %.1fs  %s  %s  %s\n' % (ts(m[0] / 1000), m[1] / 1000, m[2], m[3], extra))
    head_boxes(a, d, det, out)
    if not a.video:
        open(out + '/NO_FRAMES.txt', 'w').write('No rendered video was given, so there are no frames. Picture questions that need them cannot be answered.\n')
        return
    finish_frames(pool, early, a.video, out, words, gaps)


def stamp(path, text):
    """Write the time and the spoken words under the picture, so frames can't be mixed up."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(path).convert('RGB')
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
    out = Image.new('RGB', (im.width, im.height + 34), 'white')
    out.paste(im, (0, 0))
    ImageDraw.Draw(out).text((8, im.height + 4), text[:int(im.width / 10.5)], 'black', font)
    out.save(path, quality=90)


def start_frames(pool, video, out, d, s, meta, seams):
    os.makedirs(out + '/frames')
    os.makedirs(out + '/seam_tmp')
    jobs = []
    for q in s:
        pts = [(q[0] + q[1]) / 2] if q[2] == 'face' else list(np.arange(q[0] + 1, max(q[1] - .3, q[0] + 1.1), 9)) + [q[1] - .3]
        jobs += [(t, q[2]) for t in pts]
    for m in meta:
        if isinstance(m[4], dict) and 'badge' not in str(m[4].get('name')) and not big(m[4], d):
            jobs.append(((m[0] + min(m[1] / 2, 1500)) / 1000, 'overlay'))
    # Last moment before each cut while Sam is on camera, to spot turning away
    cam = [t for t in seams if any(q[2] == 'face' and q[0] <= t - .1 < q[1] for q in s)]
    f = [pool.submit(grab, video, t, frame_path(out, t, k)) for t, k in jobs]
    f += [pool.submit(grab, video, t - .12, '%s/seam_tmp/%03d.jpg' % (out, i), 'scale=480:270') for i, t in enumerate(cam)]
    return f, jobs, cam


def frame_path(out, t, k):
    return '%s/frames/%07.2fs_%s.jpg' % (out, t, k)


def finish_frames(pool, early, video, out, words, gaps):
    futures, jobs, cam = early
    late = [((g[0] + g[1]) / 2, 'pause') for g in gaps]
    futures += [pool.submit(grab, video, t, frame_path(out, t, k)) for t, k in late]
    for q in futures:
        q.result()
    with open(out + '/frames_index.txt', 'w') as w:
        w.write('Q5, Q6, Q8, Q10, Q14. File, time, shot type, words spoken within 3 s.\n')
        for t, k in sorted(jobs + late):
            said = ' '.join(q['w'] for q in words if t - 3 < q['s'] < t + 3)
            f = frame_path(out, t, k)
            ok = os.path.exists(f)
            w.write('%s  %s  %s  saying: %s\n' % (os.path.basename(f) if ok else 'MISSING ' + os.path.basename(f), ts(t), k, said))
            if ok:
                stamp(f, '%s  %s  "%s"' % (ts(t), k, said))
    tmp = out + '/seam_tmp'
    for i, t in enumerate(cam):
        if os.path.exists('%s/%03d.jpg' % (tmp, i)):
            stamp('%s/%03d.jpg' % (tmp, i), 'just before ' + ts(t))
    have = [i for i in range(len(cam)) if os.path.exists('%s/%03d.jpg' % (tmp, i))]
    with open(out + '/seam_sheets_index.txt', 'w') as w:
        w.write('Q3. Frame just before each cut on camera. Tiles run left to right, top to bottom, 3 per row.\n')
        for n in range(0, len(have), 12):
            grp = have[n:n + 12]
            inputs = sum([['-i', '%s/%03d.jpg' % (tmp, i)] for i in grp], [])
            f = 'seams_%02d.jpg' % (n // 12 + 1)
            pos = '|'.join('%d_%d' % (i % 3 * 480, i // 3 * 304) for i in range(len(grp)))
            flt = 'xstack=inputs=%d:layout=%s:fill=black' % (len(grp), pos) if len(grp) > 1 else 'null'
            subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', flt, '-frames:v', '1', out + '/frames/' + f], stdin=subprocess.DEVNULL)
            w.write('%s: %s\n' % (f, ', '.join(ts(cam[i]) for i in grp)))
    for i in os.listdir(tmp):
        os.remove(tmp + '/' + i)
    os.rmdir(tmp)


def sam_boxes(d):
    """Every shot where Sam sits in a card or half frame: start, length (s), clip number, start in clip, crop, layout."""
    det = {c['clipId']: c for c in d['details']['clips']}
    for n, c in enumerate(d['clips']):
        for l in det[c['id']]['layouts']:
            y = l['layout']
            if l['id'] == 'base' or y.get('kind') in ('fullscreen', 'middle', 'screen-only', 'camera-only') or (y.get('subject') or {}).get('hidden'):
                continue
            at = l.get('startTimeMs', 0) / 1000
            yield c['timelineStartMs'] / 1000 + at, l.get('durationMs', c['durationMs']) / 1000, n, at, l.get('crop') or {}, y


def head_boxes(a, d, det, out):
    """Q7 for long-form. Uses the raw takes when given (they need no export), else the exported video."""
    tmp = out + '/head_tmp'
    os.makedirs(tmp)
    rows, jobs = [], []
    for k, (t0, length, n, at, crop, y) in enumerate(sam_boxes(d)):
        l, r = crop.get('left', 0), crop.get('right', 0)
        even = y['kind'] == 'side-by-side' and y.get('style') == 'even'
        known = y['kind'] == 'custom' or even
        rows.append((t0, length, y['kind'], known))
        if not known:
            continue
        # crop=w:h:x:y for the part of the picture that is Sam's box
        if a.takes:
            c = d['clips'][n]
            cuts = det[c['id']].get('cuts') or []
            ks = kept_segments(cuts, c['durationMs'] + sum(q['durationMs'] for q in cuts))
            w, h = 3840 - l - r, 2160 - crop.get('top', 0) - crop.get('bottom', 0)
            vis = min(w, h * 960 / 1080) if even else w
            vf = 'scale=3840:2160,crop=%d:2160:%d:0,scale=-2:1080' % (vis, l + (w - vis) / 2)
        elif even:
            vf = 'scale=1920:1080,crop=960:1080:%d:0' % (960 if y.get('position') == 'left' else 0)
        else:
            p, q = y['subject']['point'], y['subject']['dimensions']
            w = q['width'] * (3840 - l - r) / 3840
            vf = 'scale=1920:1080,crop=%d:%d:%d:%d' % (w, q['height'], p['x'] + (q['width'] - w) / 2, p['y'])
        for i, x in enumerate(np.linspace(.5, max(.5, length - .5), min(16, max(3, int(length / 1.5))))):
            f = '%s/%03d_%02d.jpg' % (tmp, k, i)
            if a.takes:
                left = at + x
                for s, e in ks:
                    if left < e - s:
                        jobs.append((a.takes[n], s + left, f, vf))
                        break
                    left -= e - s
            else:
                jobs.append((a.video, t0 + x, f, vf))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: grab(*j), jobs))
    paths = [j[2] for j in jobs if os.path.exists(j[2])]
    said = subprocess.run(['swift', HERE + '/face.swift'] + paths, stdout=subprocess.PIPE, universal_newlines=True).stdout if paths else ''
    with open(out + '/head_position.txt', 'w') as w:
        w.write("Q7. Head centre, % across the box or half frame Sam is in. Pass is a median of 45-55 in every shot. Full-frame shots don't count.\n")
        if not rows:
            w.write('Sam is never in a box or half frame.\n')
        for k, (t0, length, kind, known) in enumerate(rows):
            v = [float(m) for m in re.findall(r'(?m)^%03d_\d+\.jpg ([\d.]+)$' % k, said)]
            total = sum(os.path.basename(j[2]).startswith('%03d_' % k) for j in jobs)
            w.write('%s to %s  %s  %s\n' % (ts(t0), ts(t0 + length), kind,
                    'NOT MEASURED: judge it from the frames' if not known else 'no face found in %d frames' % total if not v else
                    'median %.1f, range %.1f-%.1f, face found in %d of %d frames  %s' % (
                        np.median(v), min(v), max(v), len(v), total, 'inside 45-55' if 45 <= np.median(v) <= 55 else 'OUTSIDE 45-55')))
    for f in os.listdir(tmp):
        os.remove(tmp + '/' + f)
    os.rmdir(tmp)


def tella_timeline(f):
    """This Short's edit, read from Tella by the video id its upload saved. Returns (edit or None, why not)."""
    man = os.path.join(os.path.dirname(os.path.abspath(f)), 'tella_uploads.json')
    if not os.path.exists(man):
        return None, 'there is no tella_uploads.json beside the Short'
    e = json.load(open(man, encoding='utf-8')).get(raw_name(f))
    if not e or not e.get('videoId'):
        return None, 'tella_uploads.json has no entry for this Short'
    sys.path.insert(0, HERE + '/../../ewai-edit-video/scripts')
    import tella_upload
    try:
        return tella_upload.Tella(tella_upload.api_key()).call('GET', '/videos/%s/timeline?include=all' % e['videoId']), ''
    except (RuntimeError, SystemExit) as err:
        return None, 'Tella did not return the edit (%s)' % str(err)[:120]


def raw_name(f):
    return re.sub(r'-export$', '', os.path.splitext(os.path.basename(f))[0]) + '.mp4'


def raw_take(f, takes):
    here = os.path.dirname(os.path.abspath(f))
    for q in list(takes or []) + [here + '/' + raw_name(f), here + '/originals/' + raw_name(f)]:
        if os.path.basename(q) == raw_name(f) and os.path.exists(q):
            return audio(q)


def short_cuts(d, x, raw):
    """Where the cuts are in the finished Short, and the same spots in the raw take."""
    det = {c['clipId']: c for c in d['details']['clips']}
    seams, segs, rawcuts, kept = [], [], [], []
    for n, c in enumerate(d['clips']):
        cuts, p = det[c['id']].get('cuts') or [], c['timelineStartMs'] / 1000
        raw_ms = c['durationMs'] + sum(q['durationMs'] for q in cuts)
        if raw is not None:
            raw_ms = min(raw_ms, round(len(raw) / SR * 1000))
        ks = kept_segments(cuts, raw_ms)
        if n:
            seams.append(p)
        for i, (s, e) in enumerate(ks):
            segs.append((p, p + e - s, i == 0))
            kept.append((s, e))
            p += e - s
            if i < len(ks) - 1:
                seams.append(p)
                rawcuts.append((p, e, ks[i + 1][0]))
    if raw is None:
        return seams, segs, []
    # The finished file is louder than the raw take, so bring the take to the same level before measuring it
    same = np.concatenate([raw[int(s * SR):int(e * SR)] for s, e in kept])
    raw = raw * 10 ** ((speech_floor(x) - speech_floor(same)) / 20)
    return seams, segs, [(t, raw, s, e) for t, s, e in rawcuts]


def shown_captions(d):
    """Caption words as they appear on screen: (time, word), hidden ones left out."""
    at = {c['id']: c['timelineStartMs'] for c in d['clips']}
    return [((at[c['clipId']] + q['startTimeMs']) / 1000, q['text'])
            for c in sorted(d['details']['clips'], key=lambda c: at[c['clipId']]) for q in c.get('words') or [] if not q.get('hidden')]


def short_frames(f, o, secs):
    times = list(np.arange(1, secs, 3))
    paths = ['%s/frames/%05.1fs.jpg' % (o, t) for t in times]
    for t, q in zip(times, paths):
        grab(f, t, q, 'scale=540:-2')
    r = subprocess.run(['swift', HERE + '/face.swift'] + paths, stdout=subprocess.PIPE, universal_newlines=True)
    v = [float(l.split()[1]) for l in r.stdout.splitlines() if re.search(r' [\d.]+$', l)]
    with open(o + '/head_position.txt', 'w') as w:
        w.write('Q7. Head centre, %% across the frame. Pass is 45-55. Median %.1f, range %.1f-%.1f, face found in %d of %d frames.\n%s' % (
            np.median(v) if v else -1, min(v or [-1]), max(v or [-1]), len(v), len(paths), r.stdout))


def short_text(d, why, raw, x, words, o):
    """Cuts, transcript and captions of one Short."""
    seams, segs, rawcuts = short_cuts(d, x, raw) if d else ([], [], [])
    write_transcript(words, o + '/transcript.txt')
    suspects(words, x, seams, segs, o, rawcuts, bool(d and d['details']['video'].get('backgroundMusic')))
    with open(o + '/seams.txt', 'a') as w:
        if not d:
            w.write('\nNO CUT LIST: %s. Any cuts in this Short are not shown here.\n' % why)
        else:
            w.write('\nThis is every cut in the Short: %d. Changes of framing anywhere else are punch-ins, not cuts.\n' % len(seams))
            if raw is None:
                w.write('The raw take was not found, so sound lost at a cut could not be measured.\n')
    with open(o + '/captions_vs_audio.txt', 'w') as w:
        if not d:
            w.write('Q13. NO CAPTION TEXT: %s.\n' % why)
            return
        shown = shown_captions(d)
        w.write('Q13. The captions burned into this Short, compared with the audio.\n')
        if not d['details']['video']['settings'].get('subtitlesEnabled'):
            w.write('Captions are switched OFF in this edit.\n')
        captions([(norm(q), q) for t, q in shown if norm(q)], words, w)
        w.write('\nEvery caption word in order, with the time each line of ten starts:\n')
        for i in range(0, len(shown), 10):
            w.write('%s  %s\n' % (ts(shown[i][0]), ' '.join(q for t, q in shown[i:i + 10])))


def shorts(files, out, takes=None):
    def load(f):
        o = os.path.join(out, os.path.splitext(os.path.basename(f))[0])
        os.makedirs(o + '/frames', exist_ok=True)
        x = audio(f)
        d, why = tella_timeline(f)
        if d and abs(d['video']['durationMs'] / 1000 - len(x) / SR) > .5:
            why = 'the edit in Tella is %.1fs and this file is %.1fs, so they are not the same edit' % (d['video']['durationMs'] / 1000, len(x) / SR)
            d = None
        return o, x, d, why, raw_take(f, takes) if d else None
    with ThreadPoolExecutor(3) as ex:             # files load and frames are pulled while Whisper works
        jobs, frames = [ex.submit(load, f) for f in files], []
        for f, j in zip(files, jobs):
            o, x, d, why, raw = j.result()
            frames.append(ex.submit(short_frames, f, o, len(x) / SR))
            short_text(d, why, raw, x, transcribe(x), o)
            print('%s: %s' % (os.path.basename(f), 'cuts and captions read' + ('' if raw is not None else ', RAW TAKE NOT FOUND') if d else 'NO CUTS OR CAPTIONS, ' + why))
        for q in frames:
            q.result()


def questions(out):
    """Copy checks.md without the Source column, so past timestamps can't steer the checker."""
    keep = []
    for l in open(HERE + '/../checks.md', encoding='utf-8'):
        if l.startswith('|'):
            keep.append('|'.join(l.rstrip('\n').split('|')[:-2]) + '|')
        elif 'Yes = pass' in l:
            keep = ['Answer each question for this edit. Yes = pass. L = long-form, S = Shorts.', '']
    open(out + '/questions.md', 'w').write('\n'.join(keep) + '\n')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--out', required=True)
    p.add_argument('--timeline')
    p.add_argument('--video')
    p.add_argument('--takes', nargs='+')
    p.add_argument('--srt')
    p.add_argument('--shorts', nargs='+')
    p.add_argument('--clips', nargs='+', help='visualization and recording files, for their lengths')
    p.add_argument('--report', help='text file with the edit report and cleanup summary, for Q15 and Q16')
    a = p.parse_args()
    if os.path.isdir(a.out) and os.listdir(a.out):
        sys.exit('%s is not empty. Use a new folder for each check.' % a.out)
    os.makedirs(a.out, exist_ok=True)
    questions(a.out)
    if a.report:
        open(a.out + '/edit_report.txt', 'w').write(open(a.report, encoding='utf-8').read())
    if a.shorts:
        shorts(a.shorts, a.out, a.takes)
    elif a.timeline and (a.video or a.takes):
        longform(a, a.out)
    else:
        p.error('Give --shorts, or --timeline with --video or --takes')
    print('Evidence written to', a.out)


if __name__ == '__main__':
    main()
