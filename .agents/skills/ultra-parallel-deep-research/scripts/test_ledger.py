import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pytest
TOOL = Path(__file__).with_name('ledger.py')


@pytest.fixture
def run(tmp_path):
    def f(*a, **e):
        r = subprocess.run([sys.executable, TOOL, '-C', tmp_path, *a], text=True, capture_output=True, input=json.dumps(e) if e else '')
        assert 'Traceback' not in r.stderr, r.stderr
        return r.stdout
    f.root = tmp_path
    f('init')
    (tmp_path / 'topics.tsv').write_text('slug\tgroup\ttitle\thint\n' + ''.join(f't{i}\tg{i}\tT{i}\th\n' for i in range(5)))
    return f


def config(run, **kw):
    (run.root / 'config.json').write_text(json.dumps(kw))


def fact(run, topic, i=0, **kw):
    s = run.root / 'raw' / topic / 'sources'; s.mkdir(parents=True, exist_ok=True)
    (s / 'a.txt').write_text('この駅は 1,234 年に開業した古い駅です。')
    (s.parent / 'fetch-log.jsonl').write_text('{"url": "https://e.jp/a", "file": "a.txt", "status": "OK"}\n')
    return {'subject': f'題{i}', 'q': '古い駅はいつ開業したか', 'text': 'この駅は1234年に開業しました。' + 'あ' * 90, 'url': 'https://e.jp/a',
            'source': 'a.txt', 'quotes': ['この駅は1,234年に開業した'], 'kind': '一次', **kw}


def ready(run, agent='a', topic='t0'):
    run('next', agent); run('subject', agent, '題0')
    return fact(run, topic)


def test_one_topic_and_one_subject_go_to_one_agent(run):
    with ThreadPoolExecutor(12) as p:
        out = list(p.map(lambda i: run('next', f'a{i}'), range(12)))
        sub = list(p.map(lambda i: run('subject', f'a{i}', '青函 トンネル/1'), range(12)))
    assert sorted(o.split()[1] for o in out if o.startswith('TOPIC')) == [f't{i}' for i in range(5)]
    assert sum('EMPTY' in o for o in out) == 7 and sum(o.startswith('OK') for o in sub) == 1


def test_add_checks_source_lock_and_duplicates(run):
    e = ready(run)
    assert 'ADDED t0-01' in run('add', 'a', 't0', **e)
    assert 'DUPLICATE' in run('add', 'a', 't0', **e)
    assert '錠' in run('add', 'b', 't0', **e)
    assert '引用が原文にありません' in run('add', 'a', 't0', **{**e, 'quotes': ['この駅は9999年に開業した']})
    assert 'fetch-log' in run('add', 'a', 't0', **{**e, 'url': 'https://e.jp/'})   # 前方一致では通さない
    assert '引用に無い数字' in run('add', 'a', 't0', **{**e, 'text': e['text'] + '99年'})
    assert '使えない項目名' in run('add', 'a', 't0', **{**e, 'id': 'x'})
    assert 'そのテーマはありません' in run('add', 'a', '../x', **e)


def test_group_fields_and_guessed_year(run):
    config(run, group_fields={'g0': ['when', 'place']}); e = ready(run)
    assert '足りない項目: when' in run('add', 'a', 't0', **e)
    assert 'when の年' in run('add', 'a', 't0', **{**e, 'when': '1800', 'place': '函館'})
    assert 'ADDED' in run('add', 'a', 't0', **{**e, 'when': '1234', 'place': '函館'})


def test_known_questions_and_forbidden_words(run):
    (run.root / 'old.txt').write_text('古い駅はいつ開業したか\n'); config(run, known=['old.txt'], forbid='禁句'); e = ready(run)
    assert 'DUPLICATE old.txt' in run('add', 'a', 't0', **e)
    assert '禁句' in run('add', 'a', 't0', **{**e, 'q': '禁句の橋は長いか'})
    assert 'old.txt:1' in run('search', '古い駅')


def test_reopen_drop_keeps_numbers(run):
    e = ready(run); run('add', 'a', 't0', **e); run('done', 'a', 't0', 'x')
    assert 'REJECT' in run('drop', 'a', 't0-01', '誤り')
    assert 'OK' in run('reopen', 'a', 't0') and 'REJECT' in run('reopen', 'b', 't0')
    assert 'DROPPED' in run('drop', 'a', 't0-01', '誤り') and '登録 0 件' in run('status')
    assert 'ADDED t0-02' in run('add', 'a', 't0', **e)


def test_release_returns_a_stale_topic(run):
    ready(run)
    assert 'REJECT' in run('release', 'b', 't0') and 'RELEASED' in run('release', 'a', 't0')
    assert 'TOPIC t0' in run('next', 'b') and 'OK' in run('subject', 'b', '題0')


def test_parallel_adds_lose_nothing(run):
    words = ['青森の海', '線路と山', '橋の名前', '古い峠道', '長い廊下']
    for i in range(5): run('next', f'a{i}')
    def one(i):
        run('subject', f'a{i}', f'題{i}')
        return run('add', f'a{i}', f't{i}', **fact(run, f't{i}', i, q=words[i]))
    with ThreadPoolExecutor(5) as p: out = list(p.map(one, range(5)))
    assert all('ADDED' in o for o in out), out
    assert '登録 5 件' in run('status') and '登録 5' in run('audit')


def test_deadline_stops_next_but_not_add(run):
    e = ready(run); (run.root / 'deadline').write_text('2000-01-01T00:00')
    assert 'CLOSED' in run('next', 'b') and 'ADDED' in run('add', 'a', 't0', **e) and 'DONE' in run('done', 'a', 't0', 'x')


def test_check_before_launch(run):
    out = run('check'); assert '【】' in out and 'deadline' in out
    (run.root / 'BRIEF.md').write_text('ok'); (run.root / 'deadline').write_text('2999-01-01T00:00')
    assert 'OK テーマ 5' in run('check')
    (run.root / 'topics.tsv').write_text('h\nt0\tg\tT\th\nt0\tg\tT\t\n')
    out = run('check'); assert '重なって' in out and '空です' in out
