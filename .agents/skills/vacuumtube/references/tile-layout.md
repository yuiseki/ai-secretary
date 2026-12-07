# 4 台を 2x2 に並べる

無音の 4 台 (`:9993` から `:9996`) を、KWin で 2x2 に並べる。並べ方は 2 つ。

| `LAYOUT` | 置き場 | 1 枚の大きさ |
|---|---|---|
| `corner` | 画面の右下の 1920x1080 | 960x540 |
| `full` | 画面全体を 4 つに | 画面の縦横の半分 (4096x2160 なら 2048x1080、3840x2160 なら 1920x1080) |

KWin のタイル状態だと、`wmctrl` や `xdotool` での移動は無視されやすい。KWin のスクリプトで `frameGeometry` を直接書く (Plasma 5.27 の `workspace.clientList()`)。

```bash
LAYOUT=corner   # または full
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
read SCREEN_W SCREEN_H < <(xrandr --current \
  | awk '/ connected primary / { split($4, a, "+"); split(a[1], b, "x"); print b[1], b[2]; exit }')
case "$LAYOUT" in
  corner) BASE_X=$((SCREEN_W - 1920)); BASE_Y=$((SCREEN_H - 1080)); CELL_W=960; CELL_H=540 ;;
  full)   BASE_X=0; BASE_Y=0; CELL_W=$((SCREEN_W / 2)); CELL_H=$((SCREEN_H / 2)) ;;
esac
for p in 9993 9994 9995 9996; do
  eval "PID_$p=$(lsof -nP -iTCP:$p -sTCP:LISTEN -t | head -n1)"
done
JS=/tmp/kwin_layout_4cams_$LAYOUT.js
cat > "$JS" <<EOF
var x0 = $BASE_X, y0 = $BASE_Y, w = $CELL_W, h = $CELL_H;
var targets = [
  { pid: $PID_9993, x: x0,     y: y0     },  // 左上
  { pid: $PID_9994, x: x0 + w, y: y0     },  // 右上
  { pid: $PID_9995, x: x0,     y: y0 + h },  // 左下
  { pid: $PID_9996, x: x0 + w, y: y0 + h }   // 右下
];
var clients = workspace.clientList();
for (var t = 0; t < targets.length; ++t) {
  for (var i = 0; i < clients.length; ++i) {
    var c = clients[i];
    if (c.pid !== targets[t].pid) continue;
    try { c.fullScreen = false; } catch (e) {}
    var g = c.frameGeometry;
    g.x = targets[t].x; g.y = targets[t].y; g.width = w; g.height = h;
    c.frameGeometry = g;
    break;
  }
}
EOF
PLUGIN=kwin_layout_4cams_$LAYOUT
qdbus org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript "$JS" "$PLUGIN" >/dev/null
qdbus org.kde.KWin /Scripting org.kde.kwin.Scripting.start >/dev/null
sleep 1
qdbus org.kde.KWin /Scripting org.kde.kwin.Scripting.unloadScript "$PLUGIN" >/dev/null || true
wmctrl -lpG | rg 'VacuumTube'
```

## 読み方の注意

- `wmctrl -lG` が出すのはクライアント領域。タイトルバー (28px) の分だけ `y` が大きく、高さが小さく見える (`corner` で 540 が 512 に見える)。下のパネルの予約領域があると、さらに小さく見える。
- `full` で本当に隙間なく見せたいなら、パネルの自動で隠す設定か、枠なしの表示が要る。
- 1 枚の大きさが思ったのと違うときは、DCI 4K (4096x2160) か UHD (3840x2160) かを `xrandr --current` で確かめる。

## 持ち主に見てもらうこと

- 4 台が選んだ置き場に 2x2 で収まっているか
- それぞれが意図した場所のカメラか
- 音が出ていないか
