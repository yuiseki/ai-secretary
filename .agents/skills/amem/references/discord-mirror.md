# Discord への転送

`~/.config/yuiclaw/.env` を読み込んでから `amem keep` すると、記録が Discord にも流れる (`acomm --discord --agent` 経由)。2026-12-07 に、`set -a` を付けない `source ~/.config/yuiclaw/.env; amem keep ...` で届くことを持ち主が確かめた。 ただし `.env` の行には `export` が無いので、`source` だけでは子プロセスに変数が渡らない。amem 以外の Python のスクリプト (`call_owner.py` など) に渡すときは `set -a; source ~/.config/yuiclaw/.env; set +a` にする。

```bash
source ~/.config/yuiclaw/.env; amem keep "<何をしたか>" --kind activity --source claude
```

## 記録とは別に、今すぐ知らせたいとき

確認や判断を頼む、重大なエラーを知らせるなど、記録とは別に持ち主に届けたいときは `acomm` スキルを使う。記録が正なので、まず `amem keep`、そのうえで必要なときだけ送る。

## 届かないとき

- `.env` を同じコマンド行で読み込んでいるか (別の Bash 呼び出しで読み込んでも引き継がれない)。
- それでも届かなければ `acomm --agent "<文>" --discord` を直接試し、どちらの側の問題かを切り分ける。
