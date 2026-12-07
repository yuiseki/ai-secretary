# 設定

どれも環境変数で、`yuiclaw voice-command operator <start|restart-agent|...>` の前に付ける。既定値は yuiclaw の `src/voice_command.rs` の `resolve_voice_command_operator_runtime_config()` が正。

## backend とモデル

| 変数 | 既定 | 意味 |
|---|---|---|
| `STT_BACKEND` | `moonshine` | `moonshine` か `whisper` |
| `MOONSHINE_MODEL_SIZE` | `base` | moonshine のモデル |
| `WHISPER_ROOT` | `<Workspaces>/repos/_voice/whisper.cpp` | whisper.cpp |
| `WHISPER_SERVER_MODEL` | `$WHISPER_ROOT/models/ggml-small.bin` | whisper のモデル |
| `WHISPER_SERVER_PORT` | `18080` | whisper-server |
| `WHISPER_LANGUAGE` | `ja` | |

whisper.cpp の small は速いが短い音を誤認識しやすく、medium は精度が上がるが待ちが延びる。遅さのほとんどは推論の時間。

```bash
STT_BACKEND=whisper \
WHISPER_SERVER_MODEL=$HOME/Workspaces/repos/_voice/whisper.cpp/models/ggml-medium.bin \
yuiclaw voice-command operator restart-agent-all
yuiclaw voice-command operator logs-server | rg 'loading model from|type\s+=\s+'
```

## マイク

既定は自動で選ぶ。優先順は DJI MIC MINI、Razer Seiren Mini、webcam でない USB マイク、その他の monitor でない source。

```bash
pactl list short sources
WHISPER_MIC_SOURCE='<source 名>' yuiclaw voice-command operator restart-agent
yuiclaw voice-command operator logs-agent | rg '^\[.*\] source='
```

DJI MIC MINI の抜き差しを見張って追従させるなら `watch-mic` (止めるのは `stop-watch-mic`)。

## デバッグと応答

| 変数 | 意味 |
|---|---|
| `WHISPER_LISTEN_DEBUG=1`、`WHISPER_LISTEN_MAX_SEGMENTS=1` | listen-only の VAD と文字起こしを詳しく出す、1 区切りで終える |
| `WHISPER_AGENT_DEBUG=1` | agent の VAD とコマンド解釈を詳しく出す |
| `WHISPER_AGENT_NO_VOICE=1` | 声の応答を止める |
| `WHISPER_AGENT_AUDIO_SINK='<sink 名>'` | 応答の出力先を決め打ちする (`pactl info` の `Default Sink` から選ぶ) |
| `WHISPER_AGENT_NO_OVERLAY=1` | 字幕オーバーレイを使わない |
| `WHISPER_AGENT_SPEAKER_ID=0` | 話者照合を切る。既定では `ahear/python/src/ahear/models/master_voiceprint.npy` (gitignore されている) と照合する |

応答の声は VOICEVOX の `volumeScale=2.5`、`speedScale=1.25`。応答を 120 ms 先に出し始めて体感を詰めている。
