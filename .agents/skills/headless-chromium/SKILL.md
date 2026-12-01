---
name: headless-chromium
description: ヘッドレスの Chromium (Playwright、playwright-cli、Docker の中、marp-cli などの変換ツール) で WebGL2 や WebGPU を動かす、E2E や CI で待つ、エラーを拾うときの落とし穴。getContext("webgl2") やページが固まるとき、GPU が SwiftShader になるとき、フラグを変えても結果が同じとき、CI で dev サーバーの起動待ちが終わらないとき、snap の Chromium で画像が抜けた成果物ができるとき、playwright-cli console のエラーを拾うときに使う。
---

# headless-chromium

ヘッドレスの Chromium は、失敗しても失敗の顔をしないことが多い。ページが固まる、もっともらしい数字が出る、画像の抜けた成果物が普通にできる。ここに過去の実例と対処をまとめる。

## まず環境変数を疑う

「どのフラグでも同じ」なら、フラグより先に、そのフラグと環境変数がブラウザに届いているかを確かめる。

- `DISPLAY` が SSH の X 転送 (`localhost:11.0` など) を指していると、ANGLE が `xcb_connect` に失敗して GPU プロセスが落ち、`getContext("webgl2")` が null を返さずにページごと固まる。Playwright なら `launchOptions.env` から `DISPLAY` と `WAYLAND_DISPLAY` を外す。シェルなら `env -u DISPLAY`。
- ラッパーのスクリプトが、フラグの環境変数をコンテナに渡していなかったことがある。その間の「どのフラグでも同じ」という結論は丸ごと無効だった。
- 原因を見るには `--enable-logging=stderr` を付ける。

詳しくは [references/gpu-and-display.md](references/gpu-and-display.md)。

## GPU を使う

- Docker の中で NVIDIA の GPU を WebGL2 に使う最小のフラグ: `--ignore-gpu-blocklist --use-angle=vulkan --enable-features=Vulkan --enable-unsafe-webgpu --disable-gpu-vsync --disable-frame-rate-limit`。
- `VulkanFromANGLE` を足すと、GPU プロセスが起動直後に落ち、それまでのコンテキストが全部失われる。当たり判定が全部 0 になるなど、もっともらしい数字が出る。
- WebGPU は headless だと SwiftShader にしかならない。コンテナの中で Xvfb を立て、画面ありの Chromium にすると NVIDIA のアダプタが出る。
- SwiftShader の描画はメインスレッドを取るので、ページの中で測った時間が数倍に膨らむ。

## 待つ、拾う

- CI で dev サーバー (Vite など) の起動を、標準出力の文字列 ("Local:") で待たない。CI では色付きで出力され、文字列が制御コードで分断されて永久に一致しない。URL に fetch して応答が返るまでポーリングする。[references/ci-and-errors.md](references/ci-and-errors.md)
- `playwright-cli console` の標準出力はログファイルへのリンクだけ。出力を grep する検出器は、常に「エラー無し」と言う。リンクのファイルを読む。作った検出器は、エラーが出る既知のページに一度当てて、拾えることを確かめてから使う。

## snap の Chromium

snap の Chromium (Ubuntu の `chromium-browser`) は、ホームの外のディレクトリや、ホームの中の隠しディレクトリを読めない。Chromium を裏で使う変換ツール (marp-cli の PDF、PPTX など) では、失敗せず警告だけが出て、画像の抜けた成果物が普通にできる。[references/ci-and-errors.md](references/ci-and-errors.md)
