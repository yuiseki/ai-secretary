# 無音の 2 台目以降とライブカメラ

メインを動かしたまま、無音の VacuumTube を別の CDP ポートで起動し、TV 版のチャンネルの `streams` からライブカメラを開く。

## 1. 無音のインスタンスを起動する

`scripts/start_silent_instance.sh` がまとめて行うこと:

- null sink `vacuumtube_silent` を作るか再利用して、ミュートする
- `~/.config/VacuumTube` を複製する (同じプロファイルを同時に使うと、壊れるかロックで取り合う)
- 複製側の `flags.txt` の `--remote-debugging-port` を指定のポートに直す (直さないとメインの 9992 とぶつかり、`Cannot start http server for devtools`、`bind() failed` になる)
- tmux で起動し、CDP が応答するのを確かめる
- 画面は既定で自動に探す (`--display auto`)

```bash
.agents/skills/vacuumtube/scripts/start_silent_instance.sh \
  --session vacuumtube-bg-2 --port 9993 --sink vacuumtube_silent \
  --instance-dir ~/.cache/yuiclaw/vacuumtube-multi/instance2
```

4 台にするときは、`--session vacuumtube-bg-3` から `-5`、`--port 9994` から `9996`、`--instance-dir .../instance3` から `instance5` に変えて繰り返す。

```bash
for p in 9993 9994 9995 9996; do curl -fsS "http://127.0.0.1:$p/json/version" | jq -r '.Browser'; done
pactl get-sink-mute vacuumtube_silent   # Mute: yes
```

## 2. ライブカメラを開く

チャンネルのページは数秒で別の動画へ勝手に移ることがある。手で遷移して選ぶとこの競争に負けるので、「遷移、すぐ解析、動画 ID を抜く、すぐ `#/watch`」を 1 本で行う `scripts/open_tv_channel_live_tile_fast.js` を使う。成功すると JSON (`videoId`、`finalHref`、`method` など) を返す。

```bash
node .agents/skills/vacuumtube/scripts/open_tv_channel_live_tile_fast.js \
  --cdp-port 9993 \
  --browse-url '<下の表の URL>' --keyword '<キーワード>' --verify-regex '<確かめる正規表現>'
```

| 場所 | URL (`--browse-url`) | `--keyword` | `--verify-regex` |
|---|---|---|---|
| 渋谷 (FNN) | `https://www.youtube.com/tv/@FNNnewsCH/streams#/browse?c=UCoQBJMzcwmXrRSHBFAlTsIw` | `いまの渋谷` | `渋谷\|スクランブル交差点\|Shibuya\|FNN` |
| 新宿 (TBS NEWS DIG) | `https://www.youtube.com/tv/@tbsnewsdig/streams#/browse?c=UC6AG81pAkf6Lbi_1VC5NmPA` | `新宿駅前のライブカメラ` | `新宿駅前\|Shinjuku` |
| 池袋 (サンシャイン60通り) | `https://www.youtube.com/tv/@%E3%82%B5%E3%83%B3%E3%82%B7%E3%83%A3%E3%82%A4%E3%83%B360%E9%80%9A%E3%82%8A%E3%83%A9%E3%82%A4%E3%83%96%E3%82%AB%E3%83%A1%E3%83%A9/streams#/browse?c=UCEloGRn_GCcr-I_6f5MYJPw` | `サンシャイン60通りライブカメラ` | `サンシャイン60通り\|池袋\|Sunshine\|ikebukuro` |
| 秋葉原 (Cerevo) | `https://www.youtube.com/tv/@Cerevolivecamera/streams#/browse?c=UCrGS8VyrgCqYwaogH5bQpxQ` | `秋葉原ライブカメラ` | `秋葉原\|Akihabara\|Cerevo` |

4 台の割り当て (2026-12-07 に開けたもの。ライブの動画 ID は配信が切り替わると変わるので、毎回上の表の検索で開く):

| ポート | 場所 | その日の動画 ID |
|---|---|---|
| 9993 | 渋谷 / FNN | `dfVK7ld38Ys` |
| 9994 | 秋葉原 / Cerevo | `4cA_-WAm-SE` |
| 9995 | 池袋 / サンシャイン60通り | `0HCO9fncu_4` |
| 9996 | 新宿 / TBS NEWS DIG | `u7kCTaCX_J4` |

以前 9996 に使っていた浅草 (TBS NEWS DIG、`urE7veQRlrQ`) は、2026-12-07 には `#/watch` がホームに戻されて開けなかった。予備に挙げていた三ノ輪 (`MZEvlESu6I0`) は、ライブカメラではなく「三ノ輪駅前ライブカメラ 跡地」の交通事故の動画になっていたので使わない。

## チャンネルごとの癖

- 4 台とも「エラーが発生しました」「ログインすると YouTube を快適にご利用いただけます」と出る、またはアカウントの画面に `YuisekinTV` が無いときは、ログインが切れている。無音側はメインのプロファイルの複製なので、メイン (9992) で「アカウントを追加」から持ち主にログインし直してもらい、無音側を PID で止めて `start_silent_instance.sh` で起動し直す (複製が作り直される)。しばらく起動していないと切れる (2026-12-07)。

- `#/browse` だけ (`c=` なし) だとタイルが 0 件になるか、数秒でホームに戻されておすすめのタイルが混ざる。必ず `#/browse?c=<チャンネル ID>`。
- `/tv/@.../streams` だけだと TV のホーム (`#/`) に戻ることがある。
- タイルの文言は長い (`【LIVE】新宿駅前のライブカメラ ... | TBS NEWS DIG`)。`--keyword` は短く。
- `--verify-regex` を広げすぎない。TBS は `TBS NEWS DIG` だけだと別の動画に一致する。秋葉原は別チャンネル (オノデン ch など) のおすすめに混ざるので `Cerevo` を入れる。
- TBS では、動画 ID に直接 `#/watch?v=...` で飛ぶと、まれにアカウントの画面に落ちる。`Enter` を 1 回送ると戻り、目的の動画に戻ることがある。戻らなければもう一度 `#/watch?v=...`。
- TBS の街頭カメラが TV の `#/browse?c=...` に出ないことがある。そのときは web の `https://www.youtube.com/channel/<チャンネル ID>/streams` から動画 ID を拾い、TV の `#/watch` がホームに弾かれたら web の `https://www.youtube.com/watch?v=...` で開く。

## 確かめる

```bash
curl -fsS http://127.0.0.1:9992/json/list | jq -r '.[] | select(.type=="page") | .url'   # メインはそのまま
for p in 9993 9994 9995 9996; do
  printf '%s ' "$p"
  curl -fsS "http://127.0.0.1:$p/json" | jq -r 'map(select(.type=="page" and (.url|contains("youtube.com/tv"))))[0].url'
done
pactl get-sink-mute vacuumtube_silent
```
