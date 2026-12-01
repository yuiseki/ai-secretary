# 待つ条件、止める条件の実例

5 つとも同じ構図。対象を特定せず、状態だけを見ている。

## pgrep と pkill は自分に一致する (2026-08-14)

`ssh host '... pgrep -f "foo" ...'` や `pkill -f "foo"` は、自分自身のコマンド行が pattern に一致して自滅する。ssh が渡すコマンドの文字列は、リモートで `bash -c "<文字列全部>"` として展開され、その文字列に検索の語が含まれるため。

1 日で 3 回踏んだ。

1. `pkill -f "meshtastic.*listen"` が、自分の ssh のセッションを kill して exit 255。
2. ブラケット記法 `[m]eshtastic.*listen` に変えても、コマンド行の別の場所に `meshtastic` と `--listen` が両方あったので、また自滅した。
3. `until ! pgrep -f "[b]uild.sh"; do sleep 5; done; ... /path/to/build.sh` という待機のループが、同じ行の後半の `build.sh` を自分で見つけて永久に待ち、3 つのループが互いを待つデッドロックになった。

プロセスの存在で待たない、止めない。

- 待つときは、ログや成果物の中身で判定する: `until grep -qE "^== done ==|^FAILED:|error: " build.log; do sleep 5; done`
- 止めたい常駐は、PID を書き出させるか、systemd で管理して `systemctl stop` を使う。
- どうしても pgrep が要るなら、スクリプトのファイルに書いて `bash script.sh` として流し、pattern をコマンド行に出さない。
- ビルドの終わりも `pgrep -f "cmake --build"` で見ない。ninja の出力の行 (`^\[\d+/\d+\]` や、自分で置いた `== done ==`) を見る。

## エージェントの裏の待機でも同じ (2026-10-15)

探索の終わりを `until ! pgrep -f "bench.run_explore --out ..."; do sleep 30; done` で裏に流して待った。待機自身の `bash -c` のコマンド行にその文字列があるので永久に終わらず、終わりの通知が来ない。探索は夜に終わり、GPU は翌朝まで遊んだ。起動の直後の確認の `pgrep -af` が表示したのも、待機の bash の PID だった。

裏の待機は、起動した本体の PID を確かめてから `tail --pid=<PID> -f /dev/null; <後始末>` を流す。PID はコマンド行に数字しか出ないので、自分には当たらない。起動の直後に `pgrep -af "tail --pid=<PID>"` で、待機があることと、本体の PID がまだ生きていることを確かめる。

## ssh の失敗を「完了」と読む (2026-08-27)

`until ! ssh host 'pgrep -q -f foo'; do sleep 30; done` は、ssh がつながらないと非ゼロを返し、`!` で真になってループを抜ける。接続の失敗が完了に見える。相手は load average 24 でイメージを展開中で、ssh は `Connection timed out during banner exchange` で落ちていた。ベンチマークはまだ走っていたのに「終了」と報告した。

```sh
out=$(timeout 30 ssh -o ConnectTimeout=20 host '...' 2>&1); rc=$?
if [ "$rc" != 0 ]; then echo "ssh 不通。継続監視"; sleep 30; continue; fi
case "$out" in *"1/1"*) break;; esac
```

負荷を掛ける作業の相手に ssh で問い合わせる構成では、必ず起きるものとして扱う。

## 古いリビジョンに一致する (2026-08-28)

Knative の新しいリビジョンの起動を待つのに、`grep -E "^trident-[0-9]+-deployment"` で `2/2 Running` を探した。古いリビジョン `trident-00005` が `2/2 Running` のままだったので、新しい `trident-00006` が `ContainerCreating` の段階で「起動」と判定した。リビジョン名で絞る (`grep "^trident-00006-"`) か、`latestReadyRevisionName` を見る。世代が並ぶ仕組みでは、世代を指定しない問い合わせは常に古いほうにも当たる。

## push 直後の gh run list (2026-09-29、2026-11)

push やマージの直後に `gh run list -L 1` で実行の番号を取ると、新しい実行がまだ作られておらず、前の実行か null が返る。null のまま `gh run watch` すると即座に失敗し、「CI が失敗」と報告しかけた。実際には成功していた。

`gh run list --commit` に短い SHA (7 桁) を渡すと、何も一致しない。CI は 1 分で成功していたのに、空の一覧を 10 分待ち続けたことが 2 回ある。

実行の番号は `select(.headSha|startswith("<sha>"))` で絞り (`--commit` を使うなら `git rev-parse` の完全な SHA)、空か null の間は until のループで待ってから watch する。待機の失敗を CI の失敗と読まない。
