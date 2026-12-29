#!/usr/bin/env python3
"""Remember how each edit scored, what Sam changed afterwards, and past edits to practise on.

  snapshot  --video "video 20" --timeline T.json            keep the edit as Claude handed it over (once)
  score     --video "video 20" --stage handover --round 1 --card CARD.md [--wrong 9="why"]
  compare   --video "video 20" --timeline NOW.json [--takes TAKE1.mp4 ...]     what changed since the handover
  lessons   --video "video 20" --set 1=q1:missed 2=taste 3="new:Is the ...?"   sort every change
  practice-save   --name v20-first-cut --video "video 20" --takes ... [--timeline FINAL.json] [--faults FAULTS.json]
  practice-build  --name v20-first-cut --out DIR             evidence folder for the checker
  practice-score  --name v20-first-cut --card CARD.md        what the checker caught and missed
  practice-cut    --name v20-first-cut --timeline T.json     how far a new cut is from Sam's final one
  show                                                       rewrite SCORES.md

T.json is Tella get_timeline with include=["all"], saved as is.
Everything lives in "Everyday With AI/edit_scores" (EWAI_SCORES overrides it). Nothing here changes Tella or an export.
"""
import argparse, csv, datetime, json, os, re, subprocess, sys
import collect_evidence as ev

ROOT = os.environ.get('EWAI_SCORES') or os.path.expanduser('~/Desktop/Everyday With AI/edit_scores')
SKILLS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
SCORES = ['date', 'video', 'format', 'stage', 'round', 'question', 'checker_said', 'result', 'where', 'note', 'editor_version', 'checks_version']
LESSONS = ['date', 'video', 'time', 'change', 'kind', 'question', 'checker', 'new_question', 'editor_version']
RUNS = ['date', 'name', 'caught', 'known', 'also_reported', 'checker_version']
PICTURES = ('layouts', 'overlays', 'zooms', 'textOverlays', 'blurs', 'highlights', 'soundEffects')
SMALL = 80            # ms; ignore smaller differences in a cut


def safe(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-') or sys.exit('Give a name')


def path(*p):
    f = os.path.join(ROOT, *p)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    return f


def today():
    return str(datetime.date.today())


def version(sub):
    """Commit that last touched part of the skills repo. "+" means it had uncommitted changes."""
    def git(*a):
        return subprocess.run(['git', '-C', SKILLS] + list(a), stdout=subprocess.PIPE, universal_newlines=True).stdout.strip()
    return (git('log', '-1', '--format=%h', '--', sub) or 'unknown') + ('+' if git('status', '--porcelain', '--', sub) else '')


def rows(name):
    f = os.path.join(ROOT, name)
    return list(csv.DictReader(open(f, encoding='utf-8', newline=''))) if os.path.exists(f) else []


def add(name, fields, new):
    f = path(name)
    fresh = not os.path.exists(f)
    with open(f, 'a', encoding='utf-8', newline='') as h:
        w = csv.DictWriter(h, fields)
        if fresh:
            w.writeheader()
        w.writerows(new)


def load(f):
    t = open(f, encoding='utf-8').read()
    d = json.JSONDecoder().raw_decode(t[t.index('{'):])[0]
    if not d.get('details', {}).get('clips') or any('cuts' not in c for c in d['details']['clips']):
        sys.exit('%s has no cut list: call get_timeline with include=["all"]' % f)
    return d


def dump(d, f):
    with open(f, 'w', encoding='utf-8') as h:
        json.dump(d, h, indent=1)


def slim(d):
    """Only what a comparison or a check needs: no transcript and no links."""
    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items() if not k.lower().endswith('url')}
        return [clean(v) for v in o] if isinstance(o, list) else o
    keep = ('clipId', 'cuts') + PICTURES
    return clean({'video': d['video'], 'speechOnly': d.get('speechOnly', False),
                  'clips': [{k: c[k] for k in ('id', 'name', 'timelineStartMs', 'durationMs')} for c in d['clips']],
                  'details': {'clips': [{k: c[k] for k in keep if k in c} for c in d['details']['clips']]}})


# ---- compare two edits. Cuts are compared in the raw take's own time ---------------------------

def kept(c, det):
    """Kept stretches of the raw take, in ms, up to the length Tella plays."""
    segs, p, left = [], 0, c['durationMs']
    end = {'startTimeMs': 10 ** 12, 'durationMs': 0}
    for q in sorted(det.get('cuts') or [], key=lambda q: q['startTimeMs']) + [end]:
        n = min(q['startTimeMs'] - p, left)
        if n > 0:
            segs.append((p, p + n))
            left -= n
        p = max(p, q['startTimeMs'] + q['durationMs'])
    return segs


def minus(a, b):
    out = []
    for s, e in a:
        for x, y in b:
            if y <= s or x >= e:
                continue
            if x > s:
                out.append((s, x))
            s = max(s, y)
        if e > s:
            out.append((s, e))
    return [(s, e) for s, e in out if e - s >= SMALL]


def play(segs, raw):
    """Where a moment of the raw take plays inside the clip."""
    p = 0
    for s, e in segs:
        if raw < s:
            return p
        if raw <= e:
            return p + raw - s
        p += e - s
    return p


def unplay(segs, t):
    for s, e in segs:
        if t <= e - s:
            return s + t
        t -= e - s
    return segs[-1][1] if segs else 0


def pictures(det, segs):
    """Layouts, overlays, zooms and so on, timed on the raw take, so a cut elsewhere doesn't look like a change."""
    out = {}
    skip = ('startTimeMs', 'durationMs', 'updatedAt', 'createdAt', 'zIndex')
    for kind in PICTURES:
        for o in det.get(kind) or []:
            if o.get('id') and o['id'] != 'base' and 'startTimeMs' in o:
                a, n = o['startTimeMs'], o.get('durationMs', 0)
                look = json.dumps({k: v for k, v in o.items() if k not in skip}, sort_keys=True)
                out[kind[:-1], o['id']] = (unplay(segs, a), unplay(segs, a + n), look, o.get('name') or '', a, a + n)
    return out


def compare(before, after, takes=None):
    B, A = [{c['clipId']: c for c in d['details']['clips']} for d in (before, after)]
    ac = {c['id']: c for c in after['clips']}
    if takes and len(takes) != len(before['clips']):
        sys.exit('Need one take per clip of the handover, in order: %d clips, %d takes' % (len(before['clips']), len(takes)))
    out = []
    for n, c in enumerate(before['clips']):
        o = c['timelineStartMs']
        if c['id'] not in ac:
            out.append(dict(at=o, length=c['durationMs'], change='clip gone', said='',
                            detail='%s was deleted, split or replaced. Compare it by eye.' % c['name']))
            continue
        k0, k1 = kept(c, B[c['id']]), kept(ac[c['id']], A[c['id']])
        cuts = [('removed', s, e) for s, e in minus(k0, k1)] + [('put back', s, e) for s, e in minus(k1, k0)]
        raw = ev.audio(takes[n]) if takes and cuts else None

        def hear(s, e):
            if raw is None:
                return ''
            y = raw[max(0, int(s / 1000 * ev.SR)):int(e / 1000 * ev.SR)]
            return ' '.join(w['w'] for w in ev.transcribe(ev.np.pad(y, ev.SR // 2)) if len(w['w']) < 25)   # longer is Whisper looping
        for what, s, e in cuts:
            d = 'Raw take %s to %s.' % (ev.ts(s / 1000), ev.ts(e / 1000))
            if raw is not None:
                d += ' Raw take around it: "%s"' % hear(s - 2000, e + 2000)
            out.append(dict(at=o + play(k0, s), length=e - s, change=what, said=hear(s, e), detail=d))
        if before.get('speechOnly'):
            continue
        p0, p1 = pictures(B[c['id']], k0), pictures(A[c['id']], k1)
        for i in sorted(set(p0) | set(p1), key=str):
            a, b = p0.get(i), p1.get(i)
            if a and b:
                # where it would sit now if only the cuts had changed, against where it does sit
                off = [(w, b[z + 4] - play(k1, a[z])) for z, w in ((0, 'start'), (1, 'end'))]
                bits = ['%s moved %+.1fs' % (w, ms / 1000) for w, ms in off if abs(ms) >= 150]
                if a[2] != b[2]:
                    bits.append('look changed')
                if not bits:
                    continue
            else:
                bits = ['removed' if a else 'added']
            q = a or b
            out.append(dict(at=o + (a[4] if a else play(k0, b[0])), length=q[5] - q[4], change='picture', said='',
                            detail='%s: %s.' % ((i[0] + ' ' + q[3]).strip(), ', '.join(bits))))
    for c in after['clips']:
        if c['id'] not in B:
            out.append(dict(at=c['timelineStartMs'], length=c['durationMs'], change='clip new', said='',
                            detail='%s is new. This time is in the current edit.' % c['name']))
    if [c['id'] for c in after['clips'] if c['id'] in B] != [c['id'] for c in before['clips'] if c['id'] in ac]:
        out.append(dict(at=0, length=0, change='order', said='', detail='The clips are in a different order.'))
    out.sort(key=lambda q: q['at'])
    for i, q in enumerate(out, 1):
        q.update(n=i, time=ev.ts(q['at'] / 1000))
    return out


# ---- scorecards --------------------------------------------------------------------------------

def card(f):
    out, said = {}, None
    for l in open(f, encoding='utf-8'):
        said = re.match(r'\W*Score:\W*(\d+) yes, (\d+) no', l, re.I) or said
        m = re.match(r"\|\s*(\d+)\s*\|\s*\**\s*(YES|NO|CAN.T TELL)\b\s*\**\s*\|(.*)", l.strip(), re.I)
        if m:
            if int(m[1]) in out:
                sys.exit('Question %s is answered twice in %s. Save one card per Short or per round.' % (m[1], f))
            c = m[3].rstrip('|').split('|')
            a = m[2].upper()
            out[int(m[1])] = ("CAN'T TELL" if a.startswith('CAN') else a, c[0].strip(), '|'.join(c[1:]).strip())
    n = [sum(v[0] == k for v in out.values()) for k in ('YES', 'NO')]
    if said and [int(said[1]), int(said[2])] != n:
        print("The checker's own total is wrong. Its table has %d yes and %d no: use that." % tuple(n))
    return out or sys.exit('No scorecard table found in %s' % f)


def pairs(items):
    out = {}
    for i in items or []:
        k, s, v = i.partition('=')
        if not k.isdigit() or not v.strip() or int(k) in out:
            sys.exit('Write %r once, as number=text' % i)
        out[int(k)] = v.strip()
    return out


def c_score(a):
    got, wrong = card(a.card), pairs(a.wrong)
    for q in wrong:
        if got.get(q, ('',))[0] != 'NO':
            sys.exit('Question %d was not a NO, so it cannot be a wrong NO' % q)
    if any((r['video'], r['stage'], r['round']) == (a.video, a.stage, str(a.round)) for r in rows('scores.csv')):
        sys.exit('%s, %s, round %d is already saved' % (a.video, a.stage, a.round))
    ed, ch = a.editor or version('ewai-edit-video'), version('ewai-check-edit/checks.md')
    add('scores.csv', SCORES, [dict(
        date=a.date or today(), video=a.video, format='S' if a.short else 'L', stage=a.stage, round=a.round, question=q,
        checker_said=v[0], result='YES' if q in wrong else v[0], where=v[1],
        note='Checker was wrong: ' + wrong[q] if q in wrong else v[2], editor_version=ed, checks_version=ch) for q, v in sorted(got.items())])
    n = ['YES' if q in wrong else v[0] for q, v in got.items()]
    print("Saved: %d yes, %d no, %d can't tell" % (n.count('YES'), n.count('NO'), n.count("CAN'T TELL")))
    show()


def c_snapshot(a):
    f = path('handover', safe(a.video) + '.json')
    if os.path.exists(f):
        sys.exit('Already saved: %s. The first handover is the one that counts, so it is never replaced.' % f)
    d = slim(load(a.timeline))
    d['editor_version'] = version('ewai-edit-video')
    dump(d, f)
    print('Saved', f)


def c_compare(a):
    f = path('handover', safe(a.video) + '.json')
    if not os.path.exists(f):
        sys.exit('No handover was saved for %s, so there is nothing to compare with' % a.video)
    b = json.load(open(f))
    ch = compare(b, slim(load(a.timeline)), a.takes)
    dump(dict(video=a.video, editor_version=b.get('editor_version', 'unknown'), changes=ch), path('changes', safe(a.video) + '.json'))
    print('%d changes since the handover. Times are in the handover edit.\n' % len(ch))
    for q in ch:
        print('%d. %s  %s, %.1f s%s. %s' % (q['n'], q['time'], q['change'], q['length'] / 1000, ': "%s"' % q['said'] if q['said'] else '', q['detail']))


def c_lessons(a):
    f = path('changes', safe(a.video) + '.json')
    if not os.path.exists(f):
        sys.exit('Run compare first')
    d, put = json.load(open(f)), pairs(a.set)
    if any(r['video'] == a.video for r in rows('lessons.csv')):
        sys.exit('Lessons for %s are already saved' % a.video)
    if set(put) != {q['n'] for q in d['changes']}:
        sys.exit('Sort every change, 1 to %d, once. Got: %s' % (len(d['changes']), sorted(put)))
    new = []
    for q in d['changes']:
        v = put[q['n']]
        m = re.match(r'q(\d+):(caught|missed)$', v)
        if not (m or v in ('taste', 'tella') or re.match('new:.+', v)):
            sys.exit('%d=%s: use q<number>:caught, q<number>:missed, taste, tella or new:<yes/no question>' % (q['n'], v))
        new.append(dict(date=a.date or today(), video=a.video, time=q['time'],
                        change='%s %.1fs %s' % (q['change'], q['length'] / 1000, q['said'] or q['detail']),
                        kind='fault' if m else v.split(':')[0], question=m[1] if m else '', checker=m[2] if m else '',
                        new_question=v[4:] if v.startswith('new:') else '', editor_version=d['editor_version']))
    add('lessons.csv', LESSONS, new)
    print('Saved %d lessons' % len(new))
    show()


# ---- practice set ------------------------------------------------------------------------------

def case(name):
    f = os.path.join(ROOT, 'practice', safe(name), 'case.json')
    return json.load(open(f)) if os.path.exists(f) else sys.exit('No practice edit called %s' % name)


def c_practice_save(a):
    f = path('practice', safe(a.name), 'case.json')
    if os.path.exists(f):
        sys.exit('%s already exists' % a.name)
    h = os.path.join(ROOT, 'handover', safe(a.video) + '.json')
    if not a.first and not os.path.exists(h):
        sys.exit('No handover was saved for %s: give the first cut with --first' % a.video)
    first = load(a.first or h)
    faults = json.load(open(a.faults)) if a.faults else []
    if any(not {'from', 'to', 'what'} <= set(q) for q in faults):
        sys.exit('Each fault needs from and to (seconds in the first cut) and what')
    takes = [os.path.abspath(t) for t in a.takes]
    if len(takes) != len(first['clips']) or not all(map(os.path.exists, takes)):
        sys.exit('Need one existing take per clip, in clip order: %d clips' % len(first['clips']))
    dump(dict(name=a.name, video=a.video, tuned_on=a.tuned_on, takes=takes, faults=faults, first=slim(first),
              final=slim(load(a.timeline)) if a.timeline else None), f)
    print('Saved', f)


def c_practice_build(a):
    c = case(a.name)
    gone = [t for t in c['takes'] if not os.path.exists(t)]
    if gone:
        sys.exit('Raw take missing: ' + gone[0])
    out = a.out.rstrip('/')
    if os.path.isdir(out) and os.listdir(out):
        sys.exit('%s is not empty' % out)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    for q in c['first']['details']['clips']:
        q.setdefault('layouts', [])
        q.setdefault('overlays', [])
    t = out + '.timeline.json'                        # beside the folder: the checker must not see it
    dump(c['first'], t)
    r = subprocess.run([sys.executable, os.path.join(ev.HERE, 'collect_evidence.py'), '--out', out, '--timeline', t, '--takes'] + c['takes'])
    os.remove(t)
    if r.returncode:
        sys.exit(r.returncode)
    os.remove(out + '/shots.txt')                     # practice edits test speech; picture layers may be missing
    print('Ask the checker for questions 1, 2 and 4 only.')


def times(s):
    """Each time as (start, end). "13:35-13:53" is one range."""
    one = r'(\d+):(\d\d(?:\.\d+)?)'
    out = []
    for m in re.finditer(one + r'(?:\s*(?:-|–|to)\s*' + one + ')?', s):
        a = int(m[1]) * 60 + float(m[2])
        out.append((a, int(m[3]) * 60 + float(m[4]) if m[3] else a))
    return out


def c_practice_score(a):
    c, got = case(a.name), card(a.card)
    if not c['faults']:
        sys.exit('This practice edit has no list of known faults yet')
    said = {(q, t) for q, v in got.items() if v[0] == 'NO' and q in (1, 2, 4) for t in times(v[1])}
    used, caught = set(), 0
    for f in c['faults']:
        m = {s for s in said if s[1][0] <= f['to'] + 1.5 and s[1][1] >= f['from'] - 1.5}
        used |= m
        caught += bool(m)
        print('%s  %s  %s' % ('CAUGHT' if m else 'MISSED', ev.ts(f['from']), f['what']))
    extra = sorted({(round(t[0]), q) for q, t in said - used})
    print('Caught %d of %d known faults.%s' % (caught, len(c['faults']), ' The checker was tuned on this edit, so this is not a fair test.' if c.get('tuned_on') else ''))
    print('Also reported, not on the known list (go and look): ' + (', '.join('Q%d at %s' % (q, ev.ts(t)) for t, q in extra) or 'none'))
    add('practice_runs.csv', RUNS, [dict(date=today(), name=a.name, caught=caught, known=len(c['faults']), also_reported=len(extra), checker_version=version('ewai-check-edit'))])
    show()


def c_practice_cut(a):
    c = case(a.name)
    if not c['final']:
        sys.exit('No final edit saved for this one')
    for name, d in [('First cut', c['first'])] + ([('This cut', slim(load(a.timeline)))] if a.timeline else []):
        x = compare(dict(d, speechOnly=True), c['final'])
        t = {k: sum(q['length'] for q in x if q['change'] == k) / 1000 for k in ('removed', 'put back', 'clip gone')}
        print('%s: %.1f s left in that Sam removed, %.1f s cut that Sam kept%s' % (
            name, t['removed'], t['put back'], ', %.1f s in clips that do not match' % t['clip gone'] if t['clip gone'] else ''))


# ---- the page Sam reads ------------------------------------------------------------------------

def show():
    s, l, p = rows('scores.csv'), rows('lessons.csv'), rows('practice_runs.csv')
    ask = {}
    for t in open(os.path.join(ev.HERE, '../checks.md'), encoding='utf-8'):
        m = re.match(r'\|\s*(\d+)\s*\|\s*(.*?)\s*\|', t)      # an editor may pad the columns
        if m:
            ask[m[1]] = m[2]
    by = {}
    for r in s:
        by.setdefault((r['video'], r['stage']), {}).setdefault(int(r['round']), []).append(r)

    def n(rs, v):
        return sum(r['result'] == v for r in rs)
    w = ['# Edit scores', '', "Made by `ewai-check-edit`. Don't edit this page: it is rewritten after every check.", '',
         '**First try** is the number to watch. It is the score before Claude fixed what the checker found, so it shows whether the editing skill itself is getting better.', '',
         "| Date | Video | Checked | First try: yes / no / can't tell | Still no after fixes | Editing skill version |", '|---|---|---|---|---|---|']
    for (v, stage), rd in by.items():
        a, b = rd[min(rd)], rd[max(rd)]
        w.append('| %s | %s | %s | %d / %d / %d | %s | %s |' % (a[0]['date'], v, stage, n(a, 'YES'), n(a, 'NO'), n(a, "CAN'T TELL"),
                                                                n(b, 'NO') if len(rd) > 1 else 'one round', a[0]['editor_version']))
    if not by:
        w.append('| — | No checks saved yet | — | — | — | — |')
    if len({r['checks_version'] for r in s}) > 1:
        w += ['', 'The question list changed between some of these checks, so compare those scores with care.']
    fails, miss = {}, {}
    for (v, stage), rd in by.items():
        for r in rd[min(rd)]:
            if r['result'] == 'NO' and v not in fails.setdefault(r['question'], []):
                fails[r['question']].append(v)
    for r in l:
        if r['checker'] == 'missed':
            miss.setdefault(r['question'], []).append('%s at %s' % (r['video'], r['time']))
    keys = [q for q in ask if fails.get(q) or miss.get(q)]
    if keys:
        w += ['', '## What keeps going wrong', '', '| Question | Failed on the first try | Sam fixed it, the checker missed it |', '|---|---|---|']
        for q in sorted(keys, key=lambda q: -len(fails.get(q, [])) - len(miss.get(q, []))):
            w.append('| %s. %s | %s | %s |' % (q, ask[q], ', '.join(fails.get(q, [])) or '—', ', '.join(miss.get(q, [])) or '—'))
    new = [r for r in l if r['kind'] == 'new']
    if new:
        w += ['', '## Suggested questions', '', 'From things Sam fixed that no question covers. Only Sam adds one to `checks.md`.', '']
        w += ['- %s (%s at %s: %s)' % (r['new_question'], r['video'], r['time'], r['change']) for r in new]
    bad = [r for r in s if r['checker_said'] == 'NO' and r['result'] == 'YES']
    if bad:
        w += ['', '## When the checker was wrong', ''] + ['- %s, question %s: %s' % (r['video'], r['question'], r['note'].replace('Checker was wrong: ', '')) for r in bad]
    if p:
        w += ['', '## Practice runs', '', '| Date | Practice edit | Known faults caught | Other things reported |', '|---|---|---|---|']
        w += ['| %s | %s | %s of %s | %s |' % (r['date'], r['name'], r['caught'], r['known'], r['also_reported']) for r in p]
    f = path('SCORES.md')
    with open(f, 'w', encoding='utf-8') as h:
        h.write('\n'.join(w) + '\n')
    print('Updated', f)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='cmd')

    def cmd(name, fn, need, **opt):
        q = s.add_parser(name)
        for n in need:
            q.add_argument('--' + n, required=True)
        for n, k in opt.items():
            q.add_argument('--' + n.replace('_', '-'), **k)
        q.set_defaults(fn=fn)
    many, flag, must = dict(nargs='+'), dict(action='store_true'), dict(nargs='+', required=True)
    cmd('snapshot', c_snapshot, ['video', 'timeline'])
    cmd('score', c_score, ['video', 'card'], stage=dict(choices=['handover', 'export'], required=True), round=dict(type=int, required=True),
        wrong=many, short=flag, date={}, editor=dict(help='skill version, for an older edit'))
    cmd('compare', c_compare, ['video', 'timeline'], takes=many)
    cmd('lessons', c_lessons, ['video'], set=must, date={})
    cmd('practice-save', c_practice_save, ['name', 'video'], takes=must, first=dict(help='first cut, if no snapshot was saved'),
        timeline=dict(help="Sam's final edit"), faults={}, tuned_on=flag)
    cmd('practice-build', c_practice_build, ['name', 'out'])
    cmd('practice-score', c_practice_score, ['name', 'card'])
    cmd('practice-cut', c_practice_cut, ['name'], timeline={})
    cmd('show', lambda a: show(), [])
    a = p.parse_args()
    if not a.cmd:
        p.error('Pick a command')
    a.fn(a)


if __name__ == '__main__':
    main()
