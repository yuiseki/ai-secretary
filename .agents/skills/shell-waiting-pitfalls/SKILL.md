---
name: shell-waiting-pitfalls
description: シェルで裏の処理の終わりを待つ、止める、進み具合を測る、定期実行するときの落とし穴。until pgrep や pkill -f で待つ・止めるとき、ssh 越しにリモートの状態を待つとき、kubectl や gh run list で新しい版や CI の実行を待つとき、tail -F | awk で行を監視するとき、rsync の進捗率や残り時間を読むとき、cron から python を呼ぶときに使う。
---

# shell-waiting-pitfalls

待つ条件や進捗の表示が、測りたい対象とは別の理由で変わると、終わっていないものを「終わった」と言い、終わったものを永久に待つ。どれも黙って起きる。

## 待つ前に 1 度考える

「この条件は、対象以外の何に一致しうるか」。

| 書き方 | 一致してしまうもの | 代わりに |
|---|---|---|
| `until ! pgrep -f "foo"` / `pkill -f "foo"` | 待機や ssh 自身のコマンド行 (`bash -c "<文字列全部>"`) | 本体の PID を確かめて `tail --pid=<PID> -f /dev/null` で待つ。ログや成果物の中身 (`== done ==`) で判定する |
| `until ! ssh host 'pgrep ...'` | ssh の接続失敗 (非ゼロが「完了」に見える) | ssh の終了コードを分け、不通なら待ち続ける |
| `kubectl get pods \| grep ...Running` | 古いリビジョンの Pod | リビジョン名で絞るか `latestReadyRevisionName` を見る |
| push 直後の `gh run list -L 1` | 前の実行、または null | `headSha` で絞り、空の間は待つ |
| `gh run list --commit <短い SHA>` | 何にも一致しない | `git rev-parse` の完全な SHA を渡す |

詳しい実例は [references/wait-conditions.md](references/wait-conditions.md)。

## 監視のフィルタ

`tail -F file | awk '...'` を監視に使うと、mawk がパイプの入力を溜めて、行が来ても処理しない。30 分なにも通知が来なかった例がある。`grep --line-buffered`、`awk -W interactive`、`while read` のループで書く。監視が黙って期限切れになったら、フィルタが行を食べていないかを疑う。

## 進捗の表示

`rsync --info=progress2` の割合と残り時間は、全体に対する値ではない。「67%、残り 1:46」の表示で、実際は 2.47%、残り 7 日だった。経過時間 (`ps -o etimes= -p <pid>`) と実際の量 (`du -sb <dest>`) を、配布元が公表する総量で割って測る。[references/progress-and-cron.md](references/progress-and-cron.md)

## cron

cron の PATH は `/usr/bin:/bin` だけなので、素の `python3` は対話シェルと別物になる。crontab ではインタプリタを venv のパスで明示する。ログは tail でなく `grep -c` で数える。[references/progress-and-cron.md](references/progress-and-cron.md)
