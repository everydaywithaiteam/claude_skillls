#!/usr/bin/env python3
"""Suggest one small change to ewai-edit-video, test it on a copy, and let Sam decide.

  brief                                      what keeps going wrong, what can be tested, past suggestions
  new    --name N --question 13 --why "..."  copy the skill twice: old/ stays as it is, new/ gets the one change
  diff   --name N                            show the change, and refuse it if it is too big
  build  --name N --test T --out DIR         two folders, a and b, for two fresh agents. One has the change
  score  --name N --test T --out DIR         old against new
  decide --name N --yes | --no --why "..."   after Sam answered. --yes copies the changed file into the live skill
  tests                                      the saved tests
  check  --test T --file F                   score any one file against a test

Everything lives in "Everyday With AI/edit_scores/coach". The only live file this can change is one .md
of ewai-edit-video, and only in "decide --yes". It cannot change checks.md.
"""
import argparse, difflib, filecmp, hashlib, json, os, random, re, shutil, sys

HERE = os.path.dirname(os.path.realpath(__file__))
SKILLS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(SKILLS, 'ewai-check-edit/scripts'))
import edit_log as log                                                        # noqa: E402

LIVE = os.path.join(SKILLS, 'ewai-edit-video')
ROOT = os.path.join(log.ROOT, 'coach')
MAX_LINES = 12
LOG = ['date', 'name', 'question', 'why', 'file', 'result', 'answer', 'reason']
TESTED_BY = {**dict.fromkeys('1234', 'practice-cut (needs a separate Tella copy)'), **dict.fromkeys(('9', '10', '11', '17'), 'a picture test'),
             '13': 'a captions test'}


def run_dir(name):
    d = os.path.join(ROOT, 'runs', log.safe(name))
    return d if os.path.isdir(d) else sys.exit('No suggestion called %s' % name)


def test(name):
    f = os.path.join(ROOT, 'tests', log.safe(name), 'test.json')
    return dict(json.load(open(f, encoding='utf-8')), dir=os.path.dirname(f)) if os.path.exists(f) else sys.exit('No test called %s' % name)


def tests():
    d = os.path.join(ROOT, 'tests')
    return sorted(t for t in (os.listdir(d) if os.path.isdir(d) else []) if os.path.exists(os.path.join(d, t, 'test.json')))


def past():
    return log.rows('coach/suggestions.csv')


# ---- what to work on ---------------------------------------------------------------------------

def c_brief(a):
    first = {}
    for r in log.rows('scores.csv'):
        k = (r['video'], r['stage'])
        first[k] = min(first.get(k, 99), int(r['round']))
    bad = {}
    for r in log.rows('scores.csv'):
        if r['result'] == 'NO' and int(r['round']) == first[r['video'], r['stage']]:
            bad.setdefault(r['question'], []).append((r['video'], '%s, first %s check, %s: %s' % (r['video'], r['stage'], r['where'], r['note'])))
    for r in log.rows('lessons.csv'):
        if r['kind'] == 'fault':
            bad.setdefault(r['question'], []).append((r['video'], '%s at %s, Sam fixed it (checker %s): %s' % (r['video'], r['time'], r['checker'], r['change'])))
    print('Faults, most videos first. Faults the checker got wrong are left out.\n')
    for q, v in sorted(bad.items(), key=lambda i: (-len({x[0] for x in i[1]}), -len(i[1]))):
        print('Question %s: %d videos. Tested by: %s' % (q, len({x[0] for x in v}), TESTED_BY.get(q, 'NOTHING YET, so do not suggest a rule for it')))
        for x in v:
            print('  - ' + x[1])
    print('\nSaved tests: ' + (', '.join('%s (%s)' % (t, test(t)['kind']) for t in tests()) or 'none'))
    print('\nPast suggestions:')
    for r in past():
        print('  - %s, question %s: %s. %s %s' % (r['name'], r['question'], r['answer'], r['result'], r['reason']))
    if not past():
        print('  none')


# ---- the copy and the change -------------------------------------------------------------------

def files(d):
    return sorted(os.path.relpath(os.path.join(p, f), d) for p, _, fs in os.walk(d) for f in fs)


def c_new(a):
    d = os.path.join(ROOT, 'runs', log.safe(a.name))
    if os.path.exists(d):
        sys.exit('%s already exists. Give this suggestion a new name.' % a.name)
    waiting = [n for n in (os.listdir(os.path.join(ROOT, 'runs')) if os.path.isdir(os.path.join(ROOT, 'runs')) else [])
               if os.path.exists(os.path.join(ROOT, 'runs', n, 'why.json')) and n not in {r['name'] for r in past()}]
    if waiting:
        sys.exit('One at a time: %s is still waiting for an answer' % waiting[0])
    skip = shutil.ignore_patterns('.DS_Store', 'assets', '__pycache__')
    for v in ('old', 'new'):
        shutil.copytree(LIVE, os.path.join(d, v), ignore=skip)
    log.dump(dict(question=a.question, why=a.why), os.path.join(d, 'why.json'))
    print('Make the one change in %s/new. Leave old alone.' % d)


def change(d):
    """The one changed file and its diff. Stops when the change is more than one small one."""
    o, n = os.path.join(d, 'old'), os.path.join(d, 'new')
    if files(o) != files(n):
        sys.exit('A suggestion changes one file. It adds or removes none.')
    ch = [f for f in files(o) if not filecmp.cmp(os.path.join(o, f), os.path.join(n, f), shallow=False)]
    if len(ch) != 1 or not ch[0].endswith('.md'):
        sys.exit('Change exactly one .md file. Changed now: %s' % (', '.join(ch) or 'none'))
    x, y = [open(os.path.join(v, ch[0]), encoding='utf-8').read().splitlines() for v in (o, n)]
    out = list(difflib.unified_diff(x, y, 'before/' + ch[0], 'after/' + ch[0], lineterm='', n=1))
    size = sum(l[0] in '+-' for l in out[2:])
    if size > MAX_LINES or sum(l.startswith('@@') for l in out) > 1:
        sys.exit('Too big: %d changed lines in %d places. The limit is %d lines in one place.' % (size, sum(l.startswith('@@') for l in out), MAX_LINES))
    return ch[0], '\n'.join(out)


def c_diff(a):
    print(change(run_dir(a.name))[1])


# ---- tests -------------------------------------------------------------------------------------

def c_build(a):
    d, t = run_dir(a.name), test(a.test)
    change(d)
    if os.path.isdir(a.out) and os.listdir(a.out):
        sys.exit('%s is not empty' % a.out)
    order = ['old', 'new']
    random.shuffle(order)
    for x, v in zip('ab', order):
        shutil.copytree(os.path.join(t['dir'], 'inputs'), os.path.join(a.out, x))
        shutil.copytree(os.path.join(d, v), os.path.join(a.out, x, 'skill'))
    keys = os.path.join(d, 'keys.json')
    k = json.load(open(keys)) if os.path.exists(keys) else {}
    k[os.path.abspath(a.out)] = dict(zip('ab', order))
    log.dump(k, keys)
    print('Start one fresh agent per folder, both with the same model, and give each only this, with its own folder:\n')
    print('Work only inside %s/<a or b>. Its skill/ folder holds the instructions for this job: read what the task needs, and use '
          'that copy, never the one in ~/.claude/skills/ewai-edit-video. Tella and the internet are not available, and you cannot ask '
          'questions. Commands the instructions tell you to run on local files are fine. %s Reply with "done" and one line on what you did.'
          % (os.path.abspath(a.out), t['task']))


NUM = 'zero one two three four five six seven eight nine ten eleven twelve'.split()


def norm(s):
    s = re.sub(r"[’']", '', s.lower())
    return [NUM[int(w)] if w.isdigit() and int(w) < 13 else w for w in re.findall(r'[a-z0-9]+', s)]


def srt(f):
    def ms(x):
        h, m, s = x.strip().replace(',', '.').split(':')
        return round((int(h) * 3600 + int(m) * 60 + float(s)) * 1000)
    out = []
    for b in re.split(r'\n\s*\n', open(f, encoding='utf-8-sig').read().strip()):
        l = b.split('\n')
        if len(l) < 3 or '-->' not in l[1]:
            sys.exit('%s: this is not a caption: %r' % (f, b[:80]))
        s, e = map(ms, l[1].split('-->'))
        out.append((s, e, ' '.join(l[2:])))
    return out


def apart(x, y):
    """Words that differ between two sets of captions."""
    x, y = [[w for c in v for w in norm(c[2])] for v in (x, y)]
    return sum(max(j - i, m - k) for op, i, j, k, m in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if op != 'equal')


def captions(t, f):
    got, raw, good = srt(f), srt(os.path.join(t['dir'], 'inputs', t['raw'])), srt(os.path.join(t['dir'], t['approved']))
    res = []
    for q in t['must']:
        near = ' '.join(w for s, e, x in got if e > (q['at'] - 5) * 1000 and s < (q['at'] + 7) * 1000 for w in norm(x))
        res.append((' %s ' % ' '.join(norm(q['say'])) in ' %s ' % near, q['at'], q['what'], True))
    starts = {c[0] for c in raw}
    broken = sum(b[0] < x[0] for x, b in zip(got, got[1:])) + sum(e < s for s, e, _ in got)
    return res, ['Words that differ from the approved captions: %d (Tella\'s own captions: %d)' % (apart(got, good), apart(raw, good)),
                 'Captions added at a new time: %d. Tella captions gone: %d. Out of order: %d' % (
                     sum(c[0] not in starts for c in got), len(starts - {c[0] for c in got}), broken)], apart(got, good), broken


def picture(t, f):
    p = sorted(json.load(open(f, encoding='utf-8')), key=lambda r: r['from'])
    for r in p:
        r['show'] = str(r['show'])
        if r['show'] not in t['clips'] and r['show'] != 'camera':
            sys.exit('Unknown clip in the plan: %s' % r['show'])

    def at(plan, x):
        return next((r for r in plan if r['from'] <= x < r['to']), None)
    res = []
    for q in t['must']:
        r = at(p, q['at'])
        pos = r and float(r.get('in') or 0) + q['at'] - r['from']
        res.append((bool(r) and any(r['show'] == o['show'] and o.get('from', 0) <= pos <= o.get('to', 1e9) for o in q['ok']), q['at'], q['what'], not q.get('guard')))
    n = int(t['length'] * 10)
    a, b = [[(at(x, i / 10) or {}).get('show') for i in range(n)] for x in (p, t['approved'])]
    shots, i = [], 0
    for j in range(1, n + 1):
        if j == n or a[j] != a[i]:
            shots.append((i / 10, (j - i) / 10, a[i]))
            i = j
    short = [s for s in shots[1:] if s[1] < 8]
    out = [r for r in p if r['show'] != 'camera' and float(r.get('in') or 0) + r['to'] - r['from'] > t['clips'][r['show']] + .1]
    off = 100 - 100 * sum(x == y for x, y in zip(a, b)) / n
    bad = len(short) + len(out) + a.count(None) // 10
    return res, ['Same clip as the approved edit: %.0f%% of the time' % (100 - off),
                 'Shots under 8 s: %s' % (', '.join('%s at %s, %.1f s' % (s[2], log.ev.ts(s[0]), s[1]) for s in short) or 'none'),
                 'Clips that run out: %s. Nothing planned for: %.1f s. Sam alone: %.0f%%' % (
                     ', '.join(r['show'] for r in out) or 'none', a.count(None) / 10, 100 * a.count('camera') / n)], round(off), bad


def grade(t, f):
    res, notes, off, broken = dict(captions=captions, picture=picture)[t['kind']](t, f)
    return dict(caught=sum(r[0] and r[3] for r in res), known=sum(r[3] for r in res), kept=sum(r[0] and not r[3] for r in res),
                guards=sum(not r[3] for r in res), off=off, broken=broken,
                lines=['%s  %s  %s' % (('RIGHT' if r[0] else 'WRONG'), log.ev.ts(r[1]), r[2]) for r in res] + notes)


def c_check(a):
    print('\n'.join(grade(test(a.test), a.file)['lines']))


def total(r):
    return '%d of %d known faults right%s' % (r['caught'], r['known'], ', %d of %d other moments still right' % (r['kept'], r['guards']) if r['guards'] else '')


def c_score(a):
    d, t = run_dir(a.name), test(a.test)
    key = json.load(open(os.path.join(d, 'keys.json'))).get(os.path.abspath(a.out)) or sys.exit('This folder was not built for %s' % a.name)
    rule = open(os.path.join(a.out, {w: x for x, w in key.items()}['new'], 'skill', change(d)[0]), encoding='utf-8').read()
    r = {v: grade(t, os.path.join(a.out, x, t['output'])) for x, v in key.items()}
    f = os.path.join(d, 'results.json')
    all_ = json.load(open(f)) if os.path.exists(f) else []
    if any(x['out'] == os.path.abspath(a.out) for x in all_):
        sys.exit('This folder is already scored')
    for v in ('old', 'new'):
        print('%s: %s\n  %s\n' % ('BEFORE' if v == 'old' else 'AFTER', total(r[v]), '\n  '.join(r[v]['lines'])))
        shutil.copy(os.path.join(a.out, {w: x for x, w in key.items()}[v], t['output']),
                    os.path.join(d, '%s-%d-%s-%s' % (log.safe(a.test), len(all_) + 1, v, t['output'])))
    all_.append(dict(test=a.test, out=os.path.abspath(a.out), tested=hashlib.md5(rule.encode()).hexdigest(), **r))
    log.dump(all_, f)
    o, n = r['old'], r['new']
    worse = n['caught'] < o['caught'] or n['kept'] < o['kept'] or n['broken'] > o['broken']
    if o['caught'] == o['known']:
        print('The old skill already gets every known fault right here, so this run cannot show an improvement.')
    print('WORSE: do not suggest this.' if worse else 'BETTER on the known faults.' if n['caught'] > o['caught'] else 'NO DIFFERENCE on the known faults.')
    if not worse and n['off'] > o['off']:
        print('But it is further from the approved edit (%d against %d), so read what else it changed.' % (n['off'], o['off']))


# ---- Sam's answer ------------------------------------------------------------------------------

def c_decide(a):
    d, name = run_dir(a.name), log.safe(a.name)
    if any(r['name'] == name for r in past()):
        sys.exit('%s already has an answer' % name)
    if a.yes == a.no:
        sys.exit('Give --yes or --no')
    f = os.path.join(d, 'results.json')
    res = json.load(open(f)) if os.path.exists(f) else []
    changed = ''
    if a.yes:
        if not res:
            sys.exit('It has not been tested yet')
        changed, _ = change(d)
        live, new = os.path.join(LIVE, changed), os.path.join(d, 'new', changed)
        if {r['tested'] for r in res} != {hashlib.md5(open(new, 'rb').read()).hexdigest()}:
            sys.exit('The rule changed after it was tested. Suggest it again under a new name.')
        if not filecmp.cmp(live, os.path.join(d, 'old', changed), shallow=False):
            sys.exit('%s changed since the copy was made. Start a new suggestion from the current skill.' % changed)
        shutil.copyfile(new, live)
    why = json.load(open(os.path.join(d, 'why.json')))
    log.add('coach/suggestions.csv', LOG, [dict(date=log.today(), name=name, question=why['question'], why=why['why'], file=changed, answer='yes' if a.yes else 'no',
            result='; '.join('%s: %d to %d of %d' % (r['test'], r['old']['caught'], r['new']['caught'], r['new']['known']) for r in res) or 'not tested', reason=a.why or '')])
    print('Saved.' + (' %s is changed. Not committed.' % live if a.yes else ' The skill is unchanged.'))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='cmd', required=True)
    for n, fn, need in (('brief', c_brief, ''), ('new', c_new, 'name question why'), ('diff', c_diff, 'name'), ('build', c_build, 'name test out'),
                        ('score', c_score, 'name test out'), ('check', c_check, 'test file'), ('decide', c_decide, 'name'),
                        ('tests', lambda a: print('\n'.join('%s (%s): %s' % (t, test(t)['kind'], test(t)['about']) for t in tests())), '')):
        q = s.add_parser(n)
        for x in need.split():
            q.add_argument('--' + x, required=True)
        if n == 'decide':
            q.add_argument('--yes', action='store_true')
            q.add_argument('--no', action='store_true')
            q.add_argument('--why')
        q.set_defaults(fn=fn)
    a = p.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
