# acaption の IPC

acaption は字幕だけを出す Electron のオーバーレイ (`repos/__yuiseki/_yuiclaw/acaption`)。`127.0.0.1:47832` で、1 行の JSON を TCP で受ける。

## 起動と確かめ方

```bash
yuiclaw voice-command operator status         # overlay の行
yuiclaw voice-command operator start-overlay  # tmux セッション acaption-overlay で起動
yuiclaw voice-command operator logs-overlay
```

`start-overlay` が `acaption failed to become ready` で終わり、`logs-overlay` に `Missing X server or $DISPLAY` が出るときは、画面を明示する。サンドボックスの中など `/tmp/.X11-unix` が見えないと、自動の検出が効かない。

```bash
eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"
CAPTION_OVERLAY_DISPLAY="$DISPLAY" CAPTION_OVERLAY_XAUTHORITY="$XAUTHORITY" \
  yuiclaw voice-command operator start-overlay
```

画面番号は再起動のたびに `:0` と `:1` を行き来するので決め打ちしない。

## speak: 声と字幕

```json
{"type":"speak","text":"承知しました","wav_path":"/tmp/ack.wav","wait":true}
```

- `wav_path` の WAV を acaption の側で鳴らし、字幕を前後 500 ms ずつ余分に出す。
- `wait: true` なら、鳴り終わるまで返事をしない。

## notify: 字幕だけ

```json
{"type":"notify","text":"完了","duration_ms":2400}
```

`duration_ms` は 600 から 15000 の間に丸められる。音は出ない。

## 送り方

```bash
python3 - <<'PY'
import json, socket
p = {"type": "notify", "text": "通知テストです", "duration_ms": 1800}
with socket.create_connection(("127.0.0.1", 47832), timeout=5) as s:
    s.sendall((json.dumps(p, ensure_ascii=False) + "\n").encode()); s.shutdown(socket.SHUT_WR)
    print(s.recv(4096).decode().strip())
PY
```

Python のコードからは `acaption.ipc_client.AcaptionIpcClient` (`acaption/python/src`)。

## 字幕は出るが声が出ない

1. `logs-overlay` で再生のエラーを見る。
2. WAV を `paplay` で直接鳴らして、acaption の側か出力先の側かを分ける ([sound-and-sinks.md](sound-and-sinks.md))。
