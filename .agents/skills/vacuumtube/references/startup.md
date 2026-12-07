# メインの起動

起動の完了は、プロセスが立つだけでなく、アカウント `YuisekinTV` を選び、ウィンドウを右上に置くところまで。

## 1. tmux で起動する

`~/vacuumtube.sh` は `~/.config/VacuumTube/flags.txt` の `--remote-debugging-port=9992` で起動する。

```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
tmux new-session -d -s vacuumtube-bg \
  "bash -lc 'export VACUUMTUBE_DISPLAY=$DISPLAY XAUTHORITY=$XAUTHORITY; exec ~/vacuumtube.sh'"
curl -fsS http://127.0.0.1:9992/json/version
```

外側の二重引用符の中で `$DISPLAY` と `$XAUTHORITY` が今の値に展開されてから tmux に渡る。

- tmux サーバーが SSH の X 転送の `DISPLAY=localhost:10.0` を覚えていると、`Missing X server or $DISPLAY` で落ちる。上のように、調べた画面を `VACUUMTUBE_DISPLAY` に入れて渡す。
- 画面番号は再起動のたびに `:0` と `:1` を行き来する。`~/vacuumtube.sh` は `VACUUMTUBE_DISPLAY` も `DISPLAY` も無いと `:1` を使う。
- `json/list` に `youtube.com/tv` が無いのは、読み込みの途中。数秒待つ。

すぐ落ちるときは、終了コードを見る。

```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
tmux new-session -d -s vacuumtube-bg-debug \
  "bash -lc 'export VACUUMTUBE_DISPLAY=$DISPLAY XAUTHORITY=$XAUTHORITY; ~/vacuumtube.sh; ec=\$?; echo EXIT:\$ec; sleep 20'"
tmux capture-pane -pt vacuumtube-bg-debug:0 -S -80
```

## 2. アカウント YuisekinTV を選ぶ

起動の直後は、アカウントを選ぶ画面 (「アカウントを追加」「ゲストとして視聴」) になることがある。

- CDP で、その画面かを判定する。
- 既定のフォーカスが `YuisekinTV` なので、`Enter` を 1 回送る。DOM では `Yui ekinTV` のように分かれていて、文字列で引けないことがある。
- アカウントの画面の文言が消え、ホームの文言 (「あなたへのおすすめ」など) が出たら成功。

## 3. 右上に置く

```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
WIN_ID=$(wmctrl -l | awk '/VacuumTube$/ {print $1; exit}')
xdotool windowactivate --sync "$WIN_ID"
timeout 2s qdbus org.kde.kglobalaccel /component/kwin \
  org.kde.kglobalaccel.Component.invokeShortcut 'Window Quick Tile Top Right' default || true
wmctrl -lG | awk -v id="$WIN_ID" '$1==id {print}'
```

4096x2160 の画面で、`X=2048, Y=28, WIDTH=2048, HEIGHT=1052` になった。
