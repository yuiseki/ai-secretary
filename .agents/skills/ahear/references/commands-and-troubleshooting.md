# 音声コマンドとトラブルの切り分け

## 対応している音声コマンド (代表)

実装は `repos/__yuiseki/_yuiclaw/arouter/scripts/voice_command_runtime.py` の `parse_command()`。

- 音楽: 「音楽を再生して」「音楽を停止して」
- 動画: 「動画を再開して」「動画の再生を止めて」
- ニュース: 「ニュースライブを再生して」「朝のニュースを見せて」「夕方のニュースが見たい」
- YouTube (VacuumTube) の画面: 「YouTube のホームに移動して」「YouTube を全画面にして」「YouTube を大きく/小さくして」「4 分割モード」

「ホーム画面に戻って」だけでは発火しない。他のアプリを誤って操作しないよう、「YouTube」と言う必要がある。

## 切り分けの順

1. `status` で server、listener、agent、overlay の状態を見る。
2. `logs-agent` で、次の行が順に出ているかを見る。
   - `source=...` (期待したマイクか)
   - `transcript #...`
   - `command #... intent=...`
   - `action #... done ...` か `error`
3. whisper の backend なら `logs-server` で、モデルと推論の受信を見る。

## よくある詰まり

| 症状 | 見るところ |
|---|---|
| agent が何も聞かない | listener が残っていてマイクを取り合っている。`restart-agent` で止まる |
| コマンドは動くが声が出ない | `logs-agent` の `VOICEVOX audio sink:`。出力先が違えば `WHISPER_AGENT_AUDIO_SINK`。聞こえ方の切り分けは `asay` スキル |
| 短いノイズをコマンドと取る、発話を取りこぼす | `WHISPER_AGENT_DEBUG=1` で VAD を見る。1 秒前後はっきり話すと安定する |
| VacuumTube の操作が不安定 | `~/vacuumtube.sh` で remote debugging を有効にして起動しているか、`http://127.0.0.1:9992/json/version` が返るか。詳細は `vacuumtube` スキル |
| `notify-send` の通知で音が鳴らない | 仕様。表示だけ (`asay` の sound-and-sinks.md) |

## 報告に含めること

モード (listen-only か agent)、backend とモデル、マイクの source、期待どおりに文字起こしとコマンドが動いたか、持ち主の手動確認の結果 (聞こえた、動いた、遅い)。
