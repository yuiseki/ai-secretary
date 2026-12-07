---
name: amem
description: >
  amem コマンドで、手元の記憶 (~/.amem) に作業の記録を足す、探す、今日の分を見る。
  作業の節目や完了の報告で `amem keep` するとき (Discord への転送を含む)、
  「amem で記録して」「amem-discord で報告して」「記憶を検索して」「今日の文脈を見せて」と言われたときに使う。
---

# amem

手元の記憶 `~/.amem` を操作する CLI。作業の記録が正で、Discord への転送はその写し。

## 記録する (いちばん使う)

AGENTS.md の Ongoing Logging と同じ書き方で、`.env` を読み込んでから記録する。読み込むと Discord にも転送される。

```bash
source ~/.config/yuiclaw/.env; amem keep "<何をしたか>" --kind activity --source <codex|gemini|agy|claude>
```

- 記録は持ち主の言語 (日本語) で、何をしたかが後から分かる一文にする。
- タスクの完了を報告するときは、報告の前に必ず記録する。
- 細かな途中経過ごとには記録しない。節目ごと。
- API キーや個人情報は書かない。Discord にも流れる。

## 探す、見る

```bash
amem today                     # 今日の記録
amem search "<語>" --top-k 5   # 探す (remember も同じ)
amem context --task "<作業>"   # 作業に関係する記憶をまとめて出す
```

検索の当たりが少なければ `amem index --rebuild`。

## 詳細

- サブコマンドの一覧 (get、set、triage、owner、agent、各エージェントへの橋渡し): [references/commands.md](references/commands.md)
- Discord への転送と、記録とは別に今すぐ知らせたいとき: [references/discord-mirror.md](references/discord-mirror.md)
- 持ち主へ直接送る、返事を待つ: `acomm` スキル
