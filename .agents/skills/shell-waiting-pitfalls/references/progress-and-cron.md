# 進捗の表示、監視のフィルタ、cron

## rsync の --info=progress2 の分母 (2026-10-06)

`rsync --info=progress2` の百分率と残り時間を、進捗として読まない。増分再帰では、その時点までに列挙し終えたファイルの集合が分母になる。全体ではない。

Project Gutenberg の main (718.5 GiB) を取っているとき、表示は「67%、残り 1:46」だった。実体はこうだった。

```
経過 4 時間 27 分
取得 17.7 GiB / 718.5 GiB = 2.47%
平均 1.13 MiB/s
残り 176 時間 (7.3 日)
```

`ps -o etimes= -p <pid>` で経過の秒を取り、`du -sb <dest>` で実際のバイト数を取って、配布元が公表している総量 (Gutenberg なら `metadata.json`) で割る。

遅いときはミラーを疑う。同じ `GUTINDEX.ALL` (9,471,425 バイト) を測ると、`rsync.ibiblio.org` が 2.01 MB/s、`gutenberg.pglaf.org` が 14.74 MB/s で 7 倍違った。rsync は取得済みを飛ばすので、途中で宛先を変えても取り直しにならない。長いものは、複数のミラーで短いファイルを 1 本ずつ測ってから始める。

## mawk はパイプの入力を溜める (2026-11-06)

mawk 1.3.4 で `tail -F file | awk '... {print; exit}'` を監視に使うと、行が書かれても awk が読まず、30 分間なにも通知が来なかった。4 秒空けて 2 行流すと、2 行とも同じ秒に処理された (strftime で確認)。

監視には `grep --line-buffered` を使うか、`awk -W interactive`、または `while read` のループで書く。

## cron の python (2026)

cron の PATH は `/usr/bin:/bin` しかない。対話シェルの `python3` が anaconda などのものでも、cron から呼ぶと `/usr/bin/python3` になり、依存のパッケージが入っていない。crontab ではインタプリタを明示する。

```
0 * * * * cd <repo> && .venv/bin/python tools/foo.py >> log 2>&1
```

気づけなかった理由: 分類器を読む関数が ImportError を握りつぶして None を返し、「全件を LLM に回します」と警告するだけだった。3 日間、カスケードが全く効いていなかった。警告はログに 67 回出ていたが、tail しか見ていなかった。

- ログは tail でなく `grep -c` で数える。同じ警告が何十回も出ているのは、tail では見えない。
- 任意の依存が欠けたのが配備の誤り (モデルのファイルはあるのに joblib が無い) なら、黙って縮退させず、使っている python (`sys.executable`) と入れ方を出して止める。データが壊れているときだけ縮退させる。
- pickle した scikit-learn のモデルは、保存したときの版に合わせる。
