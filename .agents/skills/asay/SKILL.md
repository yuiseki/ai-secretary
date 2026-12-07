---
name: asay
description: >
  このデスクトップ (KDE Plasma、PipeWire) で、VOICEVOX の声と字幕で持ち主に話しかける、通知音や効果音を鳴らす、
  音が聞こえないときに出力先を切り分ける。「VOICEBOX で話しかけて」「VOICEVOX で〜と言って」「作業完了を音声で知らせて」
  「通知音を鳴らして」「いま音が出るか確かめて」と言われたとき、audio-play や audio-speak-voicebox と呼ばれたときに使う。
---

# asay

a* スタックの「口」。VOICEVOX (`http://127.0.0.1:50021`) で WAV を作り、字幕オーバーレイ acaption (`127.0.0.1:47832`) に渡して、声と字幕を合わせて出す。実装は `repos/__yuiseki/_yuiclaw/asay` (Python のライブラリ。CLI はまだ無い)。

「VOICEBOX」と言われても、実体は VOICEVOX。

## 持ち主を呼ぶだけなら

部屋にいるかを見て声か ntfy かを選ぶ `owner-attention-call` を使う。このスキルは、声で話すこと自体が目的のとき。

## 話しかける

1. VOICEVOX が動いているか: `curl -fsS http://127.0.0.1:50021/version`
2. 字幕オーバーレイが動いているか: `yuiclaw voice-command operator status` の overlay の行。止まっていれば `yuiclaw voice-command operator start-overlay`
3. 合成して acaption に `speak` を送る。

```bash
TEXT='ユイさま、作業が終わりました。'
SPEAKER=89; VOLUME=2.5; OUT=/tmp/asay-speak.wav
ENC=$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$TEXT")
curl -fsS -X POST "http://127.0.0.1:50021/audio_query?text=${ENC}&speaker=${SPEAKER}" \
  | jq --argjson v "$VOLUME" '.volumeScale=$v' \
  | curl -fsS -X POST "http://127.0.0.1:50021/synthesis?speaker=${SPEAKER}" \
      -H 'Content-Type: application/json' --data-binary @- > "$OUT"
python3 - "$TEXT" "$OUT" <<'PY'
import json, socket, sys
p = {"type": "speak", "text": sys.argv[1], "wav_path": sys.argv[2], "wait": True}
with socket.create_connection(("127.0.0.1", 47832), timeout=5) as s:
    s.sendall((json.dumps(p, ensure_ascii=False) + "\n").encode()); s.shutdown(socket.SHUT_WR)
    print(s.recv(4096).decode().strip())
PY
```

- 既定は話者 89 (Voidoll)、`volumeScale` 2.5。音量を上げないと、システムの音量が最大でも小さく聞こえる。
- 話し終えたら、聞こえたかを持ち主に確かめる。合成の成功と、聞こえたことは別。
- Python から呼ぶなら `asay.voicevox.VoiceVoxSpeaker` と `acaption.ipc_client.AcaptionIpcClient` (使い方は `owner-attention-call/scripts/call_owner.py`)。

## 詳細

- 話者、音量、速さ、日本語の URL エンコード: [references/voicevox.md](references/voicevox.md)
- acaption の IPC (`speak` と `notify`、字幕だけ出す): [references/acaption-ipc.md](references/acaption-ipc.md)
- 通知音や効果音、聞こえないときの切り分け (出力先、1kHz のテスト音、`notify-send` は鳴らない): [references/sound-and-sinks.md](references/sound-and-sinks.md)
- 聞き取る側は `ahear` スキル
