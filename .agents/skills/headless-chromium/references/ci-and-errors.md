# CI で待つ、エラーを拾う、snap の Chromium

## CI では Vite の起動表示が色付きになる (2026-09-26)

子プロセスの Vite の標準出力に "Local:" が出るのを待つコードは、手元では動くが、GitHub Actions では無言のまま止まる。picocolors は CI の環境 (や、`FORCE_COLOR` が設定されているだけでも、値が 0 でも) で色を有効にし、`ESC[1mLocal ESC[22m:` と出すため。seed の生成で 20 分以上止まり、ジョブを取り消して気づいた。

対策は、出力を解析せず、URL に fetch して応答が返るまでポーリングすること。長い処理のスクリプトには、段階ごとのログと制限時間を入れ、止まったら止まった場所が見えるようにする。

## playwright-cli console はリンクを返す (2026-10-06)

`playwright-cli console` (と `console error`) の標準出力は `- [Console](.playwright-cli/console-<時刻>.log)` というリンクだけで、メッセージの本文は含まない。本文はカレントディレクトリの `.playwright-cli/console-*.log` にあり、行は `[  307ms] [ERROR] ...` の形。

maplibre-gl 6 への移行で、標準出力を grep する検出器が全ストーリーを「errors: none」と報告し続けた。実際は `layers: unknown property "layers"` が出て、地図が描かれていなかった。

エラーの検出は、リンクからファイル名を抜き、そのファイルを grep する。作った検出器は、既知の失敗 (エラーが出るページ) に一度当てて拾えることを確かめてから使う。

## snap の Chromium はホームの外を読めない (2026-08-28)

Ubuntu の `/usr/bin/chromium-browser` は snap 版で、home インターフェースの外にあるファイルを読めない。ホームへのシンボリックリンクの先がホームの外 (`/Workspaces` など) なら読めない。`~/.cache` のような隠しディレクトリも読めない。

Chromium を裏で使う変換ツール (marp-cli の PDF、PPTX の出力など) でこれが起きると、失敗ではなく「Some of the local files are missing and will be ignored」という警告だけが出て、画像の抜けた成果物が普通にできる。出力の大きさが素通りのときと変わらないことが手がかりになる。

- 対処: ホームの直下の、隠しでないディレクトリへ md と画像を丸ごとコピーしてそこでビルドし、成果物を戻す。
- Playwright の Chromium (`~/.cache/ms-playwright/.../chrome`) に切り替える手もあるが、Ubuntu の AppArmor で unprivileged userns が閉じていると `No usable sandbox` で落ち、サンドボックスを切る必要が出る。ステージングのほうが何も弱めない。
- 成果物の中身 (pptx なら `ppt/media/` の数) を数えて確かめる。
