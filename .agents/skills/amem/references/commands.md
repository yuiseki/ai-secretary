# amem のサブコマンド (amem --help で確かめた、2026-12-07)

どのサブコマンドも `--memory-dir <path>` (既定は `~/.amem`) と `--json` を取る。`amem which` で、いま使っている記憶の場所が分かる。

## 書く

| コマンド | 用途 |
|---|---|
| `amem init` | `.amem` の骨組みを作る。既存のファイルは壊さない |
| `amem keep "<文>" [--kind activity] [--source manual] [--date YYYY-MM-DD]` | 1 行足す。`--kind` の既定は activity、`--source` の既定は manual |
| `amem capture --kind <inbox\|activity> --text "<文>"` | 種類を明示して足す |
| `amem set <diary\|owner\|acts\|tasks\|memory>` | 日記、持ち主の情報、活動、タスク、記憶を書き換える |

## 読む

| コマンド | 用途 |
|---|---|
| `amem today [--date YYYY-MM-DD]` | その日の記録 |
| `amem search "<語>" --top-k 5` (別名 `remember`) | 検索 |
| `amem list [--kind activity] [--limit 20] [--path "activity/**"] [--date ...]` (別名 `ls`) | 一覧 |
| `amem get <owner\|agent\|diary\|acts\|tasks>` | 種類ごとに取り出す |
| `amem owner`、`amem agent` | 持ち主の情報と、エージェントの人格。SessionStart の hook (`.agents/amem-hook.sh`) がこれを読む |
| `amem context --task "<作業>"` | 作業に関係する記憶をまとめる |

## 手入れ

| コマンド | 用途 |
|---|---|
| `amem index [--rebuild]` | 検索の索引を作り直す |
| `amem watch` | 変更を見張って索引を保つ |
| `amem triage memory` | 記憶を仕分ける |

## エージェントへの橋渡し

`amem codex`、`amem gemini`、`amem claude`、`amem copilot`、`amem opencode` は、記憶を文脈として渡してそのエージェントを起動する。`--prompt "<指示>"` で最初の指示を、`--resume-only` で続きからの再開だけを行う。

## 困ったとき

- `amem: command not found`: asdf の shim は `.tool-versions` のあるディレクトリでしか解決しない。`~/.cargo/bin/amem` を直接呼ぶ。
