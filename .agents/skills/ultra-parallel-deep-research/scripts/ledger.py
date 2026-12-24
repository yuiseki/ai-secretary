#!/usr/bin/env python3
"""複数のエージェントが同時に使う調査の台帳。使い方は ledger.py -h と SKILL.md。

テーマの錠  locks/topic-<テーマ>.lock  台帳のファイルに書けるのは、錠の持ち主だけ
題材の錠    locks/subject-<題材>.lock  調べる前に取る。同じ題材を 2 人が調べない
登録の錠    locks/.add                 重なりの検査と追記を 1 人ずつ行う (flock)
"""
import argparse, collections, datetime as dt, fcntl, json, os, re, sys, unicodedata
from pathlib import Path
from urllib.parse import quote

CONFIG = {
    'fields': ['subject', 'q', 'text', 'url', 'source', 'quotes', 'kind'],
    'group_fields': {},            # 例 {"人物の旅": ["when", "place"]}
    'kinds': ['一次', '二次'],
    'text_chars': [40, 400],
    'forbid': '',                  # q と text に出てはいけない正規表現
    'review': '日本一|世界一|日本初|世界初|唯一|最古|最初|初めて',  # 引用に無ければ audit が印を付ける
    'similar': 0.55,               # 問いの 2 文字組の一致率。これ以上は重なり
    'known': [],                   # 既に手元にある問いのファイル (1 行 1 問、台帳の場所からの相対パス)
}
RESERVED = {'id', 'by', 'at', 'dropped', 'numbers_not_in_quotes'}
ROOT = LOCKS = BOOK = RAW = CFG = None


def norm(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', str(s)))


def digits(s):
    return set(re.findall(r'\d+(?:\.\d+)?', re.sub(r'(?<=\d),(?=\d{3})', '', norm(s))))


def grams(s):
    s = re.sub(r'[、。?!「」・]|でしょうか|のですか|ますか|なぜ', '', norm(s))
    return {s[i:i + 2] for i in range(len(s) - 1)}


def now():
    return dt.datetime.now().strftime('%Y-%m-%dT%H:%M:%S')


def take(path, agent, note=''):
    """O_EXCL で錠を作る。作れた 1 人だけが True。"""
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        return False
    with os.fdopen(fd, 'w') as f:
        json.dump({'agent': agent, 'at': now(), 'note': note}, f, ensure_ascii=False)
    return True


def held(path):
    try:
        return json.loads(path.read_text() or '{}')
    except FileNotFoundError:
        return {}


def topic_lock(t):
    return LOCKS / f'topic-{t}.lock'


def subject_lock(s):
    return LOCKS / f"subject-{quote(norm(s), safe='')[:200]}.lock"


def topics():
    return [(l.split('\t') + ['', '', ''])[:4] for l in (ROOT / 'topics.tsv').read_text().splitlines()[1:] if l.strip()]


def rows(p):
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


def entries():
    return [e for p in sorted(BOOK.glob('*.jsonl')) for e in rows(p) if not e.get('dropped')]


def closed():
    p = ROOT / 'deadline'
    return p.exists() and p.read_text().strip() != '' and now()[:16] >= p.read_text().strip()


def cmd_init(a):
    for d in ('locks', 'ledger', 'raw'):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    brief = Path(__file__).resolve().parents[1] / 'references/brief-template.md'
    for name, body in {'config.json': json.dumps(CONFIG, ensure_ascii=False, indent=2) + '\n', 'topics.tsv': 'slug\tgroup\ttitle\thint\n',
                       'deadline': '', 'BRIEF.md': brief.read_text() if brief.exists() else ''}.items():
        if not (ROOT / name).exists():
            (ROOT / name).write_text(body)
    print('OK', ROOT)


def cmd_check(a):
    """起動の前に、テーマの一覧と設定の誤りを探す。"""
    ts, bad = topics(), []
    for s, n in collections.Counter(t[0] for t in ts).items():
        if n > 1: bad.append(f'テーマの名前が重なっています: {s}')
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', s): bad.append(f'テーマの名前は英小文字、数字、ハイフンだけ: {s}')
    bad += [f'題か手がかりが空です: {t[0]}' for t in ts if not (t[2] and t[3])]
    bad += [f"config の known がありません: {k}" for k in CFG['known'] if not (ROOT / k).is_file()]
    bad += [f"group_fields の組がテーマに無い: {g}" for g in CFG['group_fields'] if g not in {t[1] for t in ts}]
    if '【' in (ROOT / 'BRIEF.md').read_text(): bad.append('BRIEF.md に、埋めていない【】が残っています')
    if not (ROOT / 'deadline').read_text().strip(): bad.append('deadline が空です (例 2030-01-31T18:30)')
    elif not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d', (ROOT / 'deadline').read_text().strip()): bad.append('deadline の形が違います (例 2030-01-31T18:30)')
    elif closed(): bad.append('deadline を過ぎています')
    if not ts: bad.append('テーマがありません')
    print('NG' if bad else f'OK テーマ {len(ts)}', *bad, sep='\n- ' if bad else ' ')
    return 2 if bad else 0


def cmd_next(a):
    if closed():
        print('CLOSED 期限です。新しいテーマは取らず、報告して終わってください'); return 0
    for slug, group, title, hint in topics():
        if (LOCKS / f'done-{slug}').exists() or not take(topic_lock(slug), a.agent):
            continue
        if (LOCKS / f'done-{slug}').exists():   # 見てから取るまでの間に、前の持ち主が閉じた
            topic_lock(slug).unlink(); continue
        src = RAW / slug / 'sources'; src.mkdir(parents=True, exist_ok=True)
        need = CFG['fields'] + CFG['group_fields'].get(group, [])
        print(f'TOPIC {slug}\n組: {group}\nテーマ: {title}\n手がかり: {hint}\n原文の置き場: {src}\nJSON の項目: {" ".join(need)}')
        return 0
    print('EMPTY 残りのテーマはありません'); return 0


def cmd_subject(a):
    p = subject_lock(a.name)
    if take(p, a.agent, a.name) or held(p).get('agent') == a.agent:
        print('OK', a.name); return 0
    print(f"TAKEN {a.name} は {held(p).get('agent')} が調べています。別の題材へ移ってください"); return 3


def cmd_search(a):
    w = norm(a.word)
    for e in entries():
        if w in norm(e.get('q', '') + e.get('text', '')):
            print(e['id'], e['q'])
    for k in CFG['known']:
        for i, l in enumerate((ROOT / k).read_text(errors='replace').splitlines(), 1):
            if w in norm(l):
                print(f'{k}:{i}: {l[:220]}')
    return 0


def fetched(base):
    """取得の記録にある (url, 保存したファイル名)。"""
    logs = [r for p in (base / 'fetch-log.jsonl', base.parent / 'fetch-log.jsonl') for r in rows(p)]
    return {(r.get('url'), r.get('file')) for r in logs if r.get('status', 'OK') == 'OK'}


def problems(a, e, group):
    need = CFG['fields'] + CFG['group_fields'].get(group, [])
    err = [f'足りない項目: {k}' for k in need if not e.get(k)] + [f'使えない項目名: {k}' for k in RESERVED & set(e)]
    if err:
        return err, []
    if held(topic_lock(a.topic)).get('agent') != a.agent:
        err.append('このテーマの錠を持っていません')
    if held(subject_lock(e['subject'])).get('agent') != a.agent:
        err.append('題材の錠を持っていません。先に subject で取ってください')
    if e['kind'] not in CFG['kinds']:
        err.append(f"kind は {' か '.join(CFG['kinds'])}")
    lo, hi = CFG['text_chars']
    if not lo <= len(e['text']) <= hi:
        err.append(f"text は {lo}〜{hi} 文字 (今は {len(e['text'])})")
    if CFG['forbid'] and (m := re.search(CFG['forbid'], e['q'] + e['text'])):
        err.append(f'使えない言葉か記号: {m[0]}')
    qs = e['quotes']
    if not isinstance(qs, list) or not all(isinstance(q, str) and len(q) <= 160 and len(norm(q)) >= 8 for q in qs):
        return err + ['quotes は 8 文字以上 160 文字以下の引用の並びにしてください'], []
    base = (RAW / a.topic / 'sources').resolve(); src = base / Path(e['source']).name
    if not src.is_file():
        return err + [f'原文が見つかりません: {src.name}'], []
    raw = src.read_text(errors='replace'); body = norm(raw)
    err += [f'引用が原文にありません: {q}' for q in qs if norm(q) not in body]
    if (e['url'], src.name) not in fetched(base):
        err.append('この url をこの source に保存した記録が、fetch-log.jsonl にありません')
    miss = sorted(digits(e['q'] + e['text']) - digits(' '.join(qs)))
    if miss and not e.get('number_note'):
        err.append(f'引用に無い数字 {miss}: その数字を含む引用を足す。読み替えや計算で出した数なら、number_note に出し方を書く')
    year = re.match(r'\d{4}', norm(e.get('when', '')))
    if year and year[0] not in digits(raw) and not e.get('when_note'):
        err.append(f'when の年 {year[0]} が原文にありません。推測なら入れない。元号などからの読み替えなら、when_note に出し方を書く')
    return err, miss


def cmd_add(a):
    try:
        e = json.loads(sys.stdin.read())
    except json.JSONDecodeError as x:
        print('REJECT JSON として読めません:', x); return 2
    group = {t[0]: t[1] for t in topics()}.get(a.topic)
    err, miss = problems(a, e, group) if isinstance(e, dict) else (['JSON は 1 件の {} にしてください'], [])
    if err:
        print('REJECT', *err, sep='\n- '); return 2
    with open(LOCKS / '.add', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        old = [(k, l) for k in CFG['known'] for l in (ROOT / k).read_text(errors='replace').splitlines() if l.strip()]
        g = grams(e['q'])
        s, i, o = max(((len(g & h) / max(1, len(g | h)), i, o) for i, o in old + [(x['id'], x['q']) for x in entries()] for h in [grams(o)]), default=(0, '', ''))
        if s >= CFG['similar']:
            print(f'DUPLICATE {i} と似ています ({s:.2f}): {o}'); return 4
        f = BOOK / f'{a.topic}.jsonl'
        row = {'id': f'{a.topic}-{len(rows(f)) + 1:02d}', **e, 'numbers_not_in_quotes': miss, 'by': a.agent, 'at': now()}
        with f.open('a') as w:
            w.write(json.dumps(row, ensure_ascii=False) + '\n')
    print('ADDED', row['id']); return 0


def cmd_done(a):
    p = topic_lock(a.topic)
    if held(p).get('agent') != a.agent:
        print('REJECT このテーマの錠を持っていません'); return 2
    (LOCKS / f'done-{a.topic}').write_text(json.dumps({'agent': a.agent, 'at': now(), 'note': a.note}, ensure_ascii=False))
    p.unlink(); print('DONE', a.topic); return 0


def cmd_reopen(a):
    d = LOCKS / f'done-{a.topic}'
    if not d.exists() or not take(topic_lock(a.topic), a.agent):
        print('REJECT 閉じていないか、ほかの人が作業中です'); return 2
    d.unlink(missing_ok=True); print('OK', a.topic); return 0


def cmd_drop(a):
    """取り下げる。行は残して dropped に理由を書くので、番号がずれない。"""
    topic = a.id.rsplit('-', 1)[0]
    if held(topic_lock(topic)).get('agent') != a.agent:
        print('REJECT このテーマの錠を持っていません。reopen で取ってください'); return 2
    with open(LOCKS / '.add', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        f = BOOK / f'{topic}.jsonl'; rs = rows(f); hit = [e for e in rs if e['id'] == a.id]
        if hit:
            hit[0]['dropped'] = a.reason
            new = f.with_suffix('.new')
            new.write_text(''.join(json.dumps(e, ensure_ascii=False) + '\n' for e in rs)); os.replace(new, f)
    print('DROPPED' if hit else 'REJECT その id はありません', a.id); return 0 if hit else 2


def cmd_release(a):
    """親だけが使う。終わったエージェントが残した錠を外し、テーマを未着手に戻す。"""
    p = topic_lock(a.topic)
    if held(p).get('agent') != a.agent:
        print(f"REJECT 今の持ち主は {held(p).get('agent')} です"); return 2
    n = 0
    for s in LOCKS.glob('subject-*.lock'):
        h = held(s)
        if h.get('agent') == a.agent and norm(h.get('note')) not in {norm(e['subject']) for e in entries()}:
            s.unlink(); n += 1
    p.unlink(); print('RELEASED', a.topic, f'未登録の題材の錠 {n} 個も外しました'); return 0


def cmd_status(a):
    es, group = entries(), {t[0]: t[1] for t in topics()}
    print(f"登録 {len(es)} 件", dict(collections.Counter(e['kind'] for e in es)))
    print('組ごと', dict(collections.Counter(group.get(e['id'].rsplit('-', 1)[0], '?') for e in es)))
    print('担当ごと', dict(collections.Counter(e['by'] for e in es)))
    ls = sorted(LOCKS.glob('topic-*.lock'))
    print(f"テーマ {len(group)}、済み {len(list(LOCKS.glob('done-*')))}、作業中 {len(ls)}、期限 {(ROOT / 'deadline').read_text().strip()}{' (過ぎた)' if closed() else ''}")
    for p in ls:
        print(' ', p.stem[6:], held(p).get('agent'), held(p).get('at'))
    return 0


def cmd_audit(a):
    """選ぶ前に人が読む物へ印を付けて audit.tsv に出す。台帳は書き換えない。"""
    es, group, flags = entries(), {t[0]: t[1] for t in topics()}, collections.defaultdict(list)
    for e in es:
        t, q = e['q'] + e['text'], norm(' '.join(e['quotes']))
        if e['numbers_not_in_quotes']: flags[e['id']].append('数字は読み替え ' + ','.join(e['numbers_not_in_quotes']))
        if e.get('when_note'): flags[e['id']].append('年は読み替え')
        if CFG['review']:
            flags[e['id']] += ['引用に無い強い言葉 ' + w for w in sorted(set(re.findall(CFG['review'], t))) if w not in q]
    seen = collections.defaultdict(list); sets = {e['id']: grams(e['q'] + e['text']) for e in es}
    for i, s in sets.items():
        near = collections.Counter(j for g in s for j in seen[g])
        flags[i] += [f'重なり {j}' for j, n in near.items() if n / max(1, min(len(s), len(sets[j]))) >= 0.42]
        for g in s: seen[g].append(i)
    out = [(e, flags[e['id']]) for e in es]
    (ROOT / 'audit.tsv').write_text('id\t組\t注意\t問い\n' + ''.join(f"{e['id']}\t{group.get(e['id'].rsplit('-', 1)[0], '?')}\t{' / '.join(f)}\t{e['q']}\n" for e, f in out))
    print(f'登録 {len(es)}、注意なし {sum(not f for _, f in out)} (機械の点検だけ。内容の正しさは保証しない)'); return 0


COMMANDS = {'init': [], 'check': [], 'next': ['agent'], 'subject': ['agent', 'name'], 'search': ['word'], 'add': ['agent', 'topic'], 'done': ['agent', 'topic', 'note'],
            'reopen': ['agent', 'topic'], 'drop': ['agent', 'id', 'reason'], 'release': ['agent', 'topic'], 'status': [], 'audit': []}


def main(argv=None):
    global ROOT, LOCKS, BOOK, RAW, CFG
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('-C', dest='root', required=True, help='台帳のフォルダ'); s = ap.add_subparsers(dest='c', required=True)
    for c, args in COMMANDS.items():
        q = s.add_parser(c)
        for x in args: q.add_argument(x)
    a = ap.parse_args(argv)
    ROOT = Path(a.root).resolve(); LOCKS, BOOK, RAW = ROOT / 'locks', ROOT / 'ledger', ROOT / 'raw'
    if a.c != 'init':
        if not (ROOT / 'config.json').is_file():
            print('REJECT 台帳のフォルダではありません。先に init:', ROOT); return 2
        CFG = {**CONFIG, **json.loads((ROOT / 'config.json').read_text())}
    if getattr(a, 'topic', None) and a.topic not in {t[0] for t in topics()}:
        print('REJECT そのテーマはありません:', a.topic); return 2
    return globals()['cmd_' + a.c](a)


if __name__ == '__main__':
    sys.exit(main())
