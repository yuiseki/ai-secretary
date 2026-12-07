# VOICEVOX

`http://127.0.0.1:50021` の HTTP API。2026-12-07 の版は 0.26.1 (`curl -fsS http://127.0.0.1:50021/version`)。動いていなければ、VOICEVOX のアプリを起動してポートが開くのを待つ。

## 合成は 2 段階

1. `POST /audio_query?text=<URL エンコードした文>&speaker=<ID>` で query の JSON を得る
2. その JSON の値を書き換えてから `POST /synthesis?speaker=<ID>` に送ると WAV が返る

日本語の文は URL エンコードが要る。漏れると `audio_query` が失敗する。

## 既定値 (owner-attention-call、音声コマンドの応答と同じ)

| 値 | 既定 | 備考 |
|---|---|---|
| speaker | 89 (Voidoll) | 一覧は `curl -fsS http://127.0.0.1:50021/speakers \| jq '.[].name'`。名前と style ID の対応は版で変わりうるので、選んだら一度鳴らして確かめる |
| volumeScale | 2.5 | 1.0 では小さく感じる。2.5 でわずかにクリップする (測ったときは全サンプルの約 0.032%)。歪みが気になれば 2.2 前後 |
| speedScale | 1.25 | 音声コマンドの応答で使う値。話しかけるときは 1.0 でもよい |

## 文例 (敬語、短く)

- ユイさま、作業が終わりました。
- ユイさま、確認をお願いします。
- ユイさま、5 分ほど休憩しませんか。
