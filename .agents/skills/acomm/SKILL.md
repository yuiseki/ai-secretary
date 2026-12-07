---
name: acomm
description: >
  acomm コマンドで、エージェントとして持ち主 (お嬢様) の Discord DM にメッセージを送る、返事を受け取る。
  作業完了やマイルストーンの報告、手動確認や判断の依頼、重大なエラーの報告を送るとき、
  送った問いかけへの返事を `acomm --receive` で待つとき、「acomm-discord で送って」と言われたときに使う。ntfy より長い文 (1900 文字まで) に向く。
---

# acomm

`acomm` は持ち主とのやり取りの CLI。送信は Discord の REST API へ直接 POST し、受信は acomm ブリッジから最初の 1 件を受け取って終わる。

## 送る

```bash
acomm --agent "<メッセージ>" --discord
```

- 1900 文字以内 (Discord の上限は 2000)。
- 送るのは節目、確認や判断の依頼、重大なエラーだけ。細かな進捗は送らない。
- 確認や判断を頼んだら、送った後は作業を止めて返事を待つ。報告だけなら続けてよい。
- 作業の記録は `amem keep` が正。`.env` を読み込んで記録すれば Discord にも流れるので、記録と同じ内容を重ねて送らない (`amem` スキル)。

## 返事を待つ

```bash
acomm --agent "ビルドエラーが解消できません。方針をご確認いただけますか" --discord
response=$(acomm --receive --discord --timeout 600)
```

最初の 1 件を受け取ると、その本文をそのまま stdout に出して終わる。タイムアウトかブリッジにつながらないときは exit 1。

## 詳細

- 送信の前提 (環境変数) と文例: [references/send.md](references/send.md)
- 受信のオプション、前提 (yuiclaw daemon)、終了コード: [references/receive.md](references/receive.md)
- 持ち主が部屋にいれば声で呼ぶ: `owner-attention-call`、スマホへ短く通知: `ntfy`
