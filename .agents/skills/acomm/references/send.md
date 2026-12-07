# 送る: acomm --agent

bridge や AI のパイプラインを経由せず、エージェント (ボット) として Discord REST API へ直接 POST する。`--discord` の代わりに `--slack`、`--ntfy` で送り先を変えられる。

## 前提

`~/.config/yuiclaw/.env` に次がある (yuiclaw の起動時に読み込まれる。読み込まれていなければ `source ~/.config/yuiclaw/.env;` を前に付ける)。

- `DISCORD_BOT_TOKEN`: ボットのトークン
- `DISCORD_NOTIFY_CHANNEL_ID`: 送り先 (持ち主との DM チャンネル)

## 文例

```bash
# 完了の報告 (送った後も続けてよい)
acomm --agent "データ分析が完了しました。結果をリポジトリにコミットしました ✨" --discord

# 確認の依頼 (送った後は止まって待つ)
acomm --agent "ビルドエラーが発生し自動解消できません。設計方針のご確認をお願いします。" --discord

# マイルストーン (続けてよい)
acomm --agent "Phase 1 完了: テスト43件全通過、プッシュ済みです。" --discord
```

何が終わったか、何をしてほしいかを、最初の 1 文で言う。API キーや個人情報は送らない。
