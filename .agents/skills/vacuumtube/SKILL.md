---
name: vacuumtube
description: >
  VacuumTube (YouTube TV のデスクトップアプリ) を remote debugging (CDP) で直接操作して、BGM、音楽、ニュースを選んで再生する。
  無音の 2 台目以降を並べて起動し、渋谷、新宿、池袋、秋葉原などのライブカメラを開いて、画面の右下か画面全体に 2x2 で敷き詰める。
  「BGM 再生して」「音楽再生して」「ライブニュース再生して」「国連総会の最新ニュース動画見たい」「VacuumTube を起動して」
  「ライブカメラを 4 つ並べて」「渋谷のライブカメラを無音で開いて」と言われたとき、
  vacuumtube-silent-live-cam、vacuumtube-live-cam-tile、vacuumtube-live-cam-tile-full と呼ばれたときに使う。
---

# vacuumtube

VacuumTube (`/opt/VacuumTube/vacuumtube`、起動は `~/vacuumtube.sh`) は Electron の YouTube TV。Chromium や playwright-cli ではなく、CDP で DOM を読んで操作する。

| インスタンス | CDP | tmux セッション | 音 |
|---|---|---|---|
| メイン | `127.0.0.1:9992` | `vacuumtube-bg` | 鳴る |
| 無音の 2 台目以降 | `:9993` から | `vacuumtube-bg-2` から | `vacuumtube_silent` (null sink、ミュート) に流す |

## 決まり

- 画面は CDP の DOM で判断する。スクリーンショットに頼らない。
- `Esc` を連打しない。終了や想定外の遷移を招く。戻るときは `location.hash = '#/'`。
- 止めるときは、そのインスタンスの CDP ポートで PID を引いて止める。`pkill -f '/opt/VacuumTube/vacuumtube'` はメインも無音側も全部止める (AGENTS.md の決まりにも反する)。

```bash
kill -TERM "$(lsof -nP -iTCP:9992 -sTCP:LISTEN -t | head -n1)"   # メインだけを止める
```

- 無音側はメインと同じプロファイル (`user-data-dir`) を同時に使わない。複製を使う (`scripts/start_silent_instance.sh` が作る)。
- 見え方と聞こえ方は自動では確かめきれない。最後に持ち主に目で見てもらう。

## 生きているか

```bash
curl -fsS http://127.0.0.1:9992/json/version
curl -fsS http://127.0.0.1:9992/json/list | jq '.[] | {type,title,url}'
tmux ls | rg '^vacuumtube-bg'
```

`json/version` が返らなければ、remote debugging なしで起動しているか、止まっている。起動し直す ([references/startup.md](references/startup.md))。

## 詳細

| したいこと | 読むもの |
|---|---|
| メインを起動する、アカウント `YuisekinTV` を選ぶ、右上に置く | [references/startup.md](references/startup.md) |
| BGM、音楽、ニュース、特定の話題の動画を選んで再生する | [references/cdp-playback.md](references/cdp-playback.md) |
| 無音の 2 台目以降を起動して、ライブカメラを開く | [references/live-cams.md](references/live-cams.md) |
| 4 台のライブカメラを右下の Full HD 領域か、画面全体に 2x2 で並べる | [references/tile-layout.md](references/tile-layout.md) |

画面の番号は `desktop-windows-layout/scripts/desktop_env.sh` で毎回調べる。ウィンドウ配置の一般は `desktop-windows-layout` スキル、再起動後の復旧は `system-reboot-bringup` スキル。ソースは `repos/_youtube/VacuumTube`。
