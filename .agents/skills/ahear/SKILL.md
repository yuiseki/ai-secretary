---
name: ahear
description: >
  マイクの音声を日本語で聞き取る、音声コマンドの待ち受け (tmux に常駐) を起動、停止、再起動、デバッグする。
  STT は moonshine (既定) か whisper.cpp。「マイクで話しかけたい」「音声待ち受けを常駐したい」「音声コマンドが反応しない」
  「マイクを DJI に切り替えて」「whisper.cpp で音声認識したい」と言われたとき、audio-stt-whisper と呼ばれたときに使う。
---

# ahear

a* スタックの「耳」。実装は `repos/__yuiseki/_yuiclaw/ahear` (聞き取り) と `repos/__yuiseki/_yuiclaw/arouter` (音声コマンドの解釈と実行)。起動と管理は、どちらも `yuiclaw voice-command operator` から行う。

## 2 つの動かし方

| モード | 起動 | すること |
|---|---|---|
| listen-only | `yuiclaw voice-command operator start` | 発話を検知して文字に起こし、ログに出すだけ |
| agent | `yuiclaw voice-command operator start-agent` | 文字起こしをコマンドとして解釈し、VOICEVOX で応答して VacuumTube などを操作する |

- 新しいマイクやモデルは、まず listen-only で精度と発話検知 (VAD) を確かめてから agent にする。
- listener と agent を同時に走らせない (マイクの取り合い)。`start-agent` と `restart-agent` は listener を自動で止める。`restart-all` は listener の側を起動するので、agent の運用中は `restart-agent-all` を使う。

## よく使う

```bash
yuiclaw voice-command operator status
yuiclaw voice-command operator logs-agent        # logs-listener、logs-server、logs-agent-tail もある
yuiclaw voice-command operator restart-agent
yuiclaw voice-command operator stop-all          # listener、agent、overlay、server を止める
```

## STT の既定 (2026-12-07 の yuiclaw の既定値)

- `STT_BACKEND=moonshine`、`MOONSHINE_MODEL_SIZE=base`。whisper-server は使わない。
- whisper.cpp にするなら `STT_BACKEND=whisper`。ただし `repos/_voice/whisper.cpp/models/` に今あるのは `for-tests-*` だけで、`ggml-small.bin` などの本物のモデルは先に落とす必要がある。

## 手動確認

文字起こしの精度、応答の聞こえ方、体感の速さは自動テストでは保証できない。持ち主に確かめてもらう。呼ぶときは `owner-attention-call`。

## 詳細

- 環境変数 (backend、モデル、マイク、デバッグ、声を止める、sink)、マイクの選び方: [references/configuration.md](references/configuration.md)
- 対応している音声コマンド、遅さの要因、トラブルの切り分け: [references/commands-and-troubleshooting.md](references/commands-and-troubleshooting.md)
- 声の出る側は `asay`、VacuumTube の操作は `vacuumtube`、ウィンドウ配置は `desktop-windows-layout`
