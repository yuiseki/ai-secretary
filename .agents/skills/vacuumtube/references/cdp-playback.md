# CDP で選んで再生する

## 流れ

1. `curl -fsS http://127.0.0.1:9992/json/list` から、URL に `youtube.com/tv` を含む `page` を取る。
2. CDP の `Runtime`、`Page`、必要なら `Input` を有効にする。
3. `location.hash` が `#/watch?...` なら、必要に応じて `location.hash = '#/'` でホームに戻す。
4. shadow DOM まで含めて `ytlr-tile-renderer` を列挙し、見えているタイルを取り出して、頼まれた内容で点をつける (下)。
5. 選ぶ。まず DOM の `tile.click()` か `focus()`。反応しなければ、タイルの中心へ `Input.dispatchMouseEvent`。先に `wmctrl -a VacuumTube` で前に出すと通りやすい。
6. `location.hash` が `#/watch?v=...` に変われば成功。

設定のオーバーレイ (`#vt-settings-overlay-root`) が重なっていると、タイルが少なく見えたり押せなかったりする。DOM で有無を見て、必要なら一時的に `display:none` にする。

## 画面の状態として見る値

`location.href`、`location.hash`、`document.title`、`document.activeElement?.tagName`、`document.body?.innerText` の先頭、オーバーレイの有無、見えているタイルの数とタイトル。

動画の要素は `window.yt?.player?.utils?.videoElement_ || document.querySelector("video")` で、`paused`、`currentTime`、`muted`、`volume`。選んだ直後は `paused=true`、`currentTime=0`、`muted=true` に見えることがある。遷移していて持ち主に聞こえていれば成功としてよい。

## 選び方

BGM、音楽:

- 加点: `ambient`、`ambience`、`relax`、`study`、`focus`、`music`、`bgm`、`lofi`、`jazz`、`piano`、`sleep`、`atmosphere`、`chill`、`deep focus`、`flow state`、`serene`、`ethereal`、`winter`、`hyperflow`
- 減点: `news`、`速報`、`総理`、`国会`、`ウクライナ` などのニュース

ライブニュース、最新ニュース:

- 加点: `live`、`news`、`breaking`、`ライブ`、`速報`、`会見`、`ANN`、`TBS`、`NHK`、`BBC`、`Reuters`、頼まれた語 (`国連総会`、`停戦` など)
- 新しさの加点: `minutes ago`、`hours ago`、`分前`、`時間前`、`live`
- 減点: 長い BGM や環境音

特定の話題 (国連総会など) は、次の順で探す。

1. ホームの見えているタイル
2. ホームの DOM にあるが見えていないタイル
3. 外部の検索で動画 ID を見つけ、`location.hash = '#/watch?v=<動画 ID>'`

「最新」を頼まれたら、タイトルより `○分前` などの表示を重く見る。候補が曖昧なら、2 から 3 件を示して聞く。

## 成功の条件

- `location.hash` が `#/watch?v=...`
- `document.body.innerText` の先頭が視聴画面の表示 (再生時間、概要、チャンネル登録など) に変わった
- (任意) `video.currentTime` が増える、または持ち主が再生を確かめた
