---
name: chromium-desktop
description: |
  GUIデスクトップ上のChromiumブラウザをxdotool/wmctrl/xclipで操作する。
  Use when the user wants Claude to control a visible Chromium browser window on the desktop,
  navigate to URLs, interact with pages, or take screenshots of the browser.
  Triggers: "Chromiumを操作して", "ブラウザで開いて", "chromium-desktop", "GUIブラウザ操作",
  "デスクトップでブラウザを開いて", "画面に表示しながらブラウザを操作"
---

# chromium-desktop

GUIデスクトップ上のChromiumをCLIツール（xdotool/wmctrl/xclip/scrot）で操作するスキル。

## 必要ツール

```bash
sudo apt-get install -y wmctrl xdotool xclip scrot
```

## 基本ワークフロー

### 1. Chromiumを起動

```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
chromium-browser --new-window "https://example.com" &
sleep 3
wmctrl -l | grep -i chromium
```

### 2. ウィンドウをフォーカス

```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
wmctrl -a "ページタイトル - Chromium"
```

### 3. URLナビゲーション

**ASCII URLの場合（xdotool type）:**
```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
xdotool key ctrl+l
sleep 0.3
xdotool type --clearmodifiers "https://example.com"
sleep 0.3
xdotool key Return
```

**日本語・特殊文字を含むURLの場合（xclip経由）:**
```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
echo -n "https://ja.wikipedia.org/wiki/東京都" | xclip -selection clipboard
xdotool key ctrl+l
sleep 0.3
xdotool key ctrl+a
xdotool key ctrl+v
sleep 0.3
xdotool key Return
```

### 4. スクリーンショットで確認

```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
sleep 3
scrot /tmp/screenshot.png
# Read ツールで画像ファイルを読み込み、内容を目視確認する
```

## 重要なコツ（ハマりやすい落とし穴）

### 画面 (DISPLAY) は毎回調べて export する
`DISPLAY` は再起動のたびに `:0` と `:1` を行き来するので、決め打ちしない。Bash ツールの呼び出しをまたぐと環境変数は消えるので、呼び出しごとに先頭で `eval "$(.../desktop_env.sh)"` する。`export` されるので、`&&` やパイプ (`echo ... | xclip`) の先のコマンドにも渡る。以前の `DISPLAY=:1 cmd` の形は、その 1 コマンドにしか効かず、`&&` の後やパイプの片側で抜けていた。

### 日本語入力は必ずxclip経由
`xdotool type` は日本語・マルチバイト文字で文字化け・欠落が発生する。
必ず `xclip -selection clipboard` → `ctrl+v` 貼り付けを使う。

### sleepで待機を入れる
- キー操作間: `sleep 0.3`
- ページ遷移後の確認: `sleep 3`

## よく使うキー操作

```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
xdotool key ctrl+l      # アドレスバーにフォーカス
xdotool key ctrl+t      # 新規タブ
xdotool key ctrl+w      # タブを閉じる
xdotool key ctrl+r      # リロード
xdotool key ctrl+f      # ページ内検索
xdotool key Return      # Enter
xdotool key Escape      # Escape
xdotool key space       # 下スクロール（1ページ分）
xdotool key ctrl+End    # ページ最下部へ
xdotool key ctrl+Home   # ページ最上部へ
```

## 座標クリック

スクリーンショットで座標を確認してからクリックする。

```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
xdotool mousemove 960 400
xdotool click 1
```

## playwright-cli との使い分け

| 用途 | 推奨 |
|---|---|
| GUIで見せながら操作 | chromium-desktop（このスキル） |
| 自動テスト・スクレイピング | playwright-cli スキル |
| headlessで高速実行 | playwright-cli スキル |
