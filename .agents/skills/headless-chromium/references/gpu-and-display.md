# GPU と DISPLAY

## Docker の中の Chromium で GPU を使う (2026-10-26)

Debian trixie の chromium 156、`docker run --gpus all`、`NVIDIA_DRIVER_CAPABILITIES=all`、RTX 3060 で確かめた。

- 動く最小のフラグ: `--ignore-gpu-blocklist --use-angle=vulkan --enable-features=Vulkan --enable-unsafe-webgpu --disable-gpu-vsync --disable-frame-rate-limit`。WebGL2 のレンダラは「ANGLE (NVIDIA, Vulkan ...)」になる。`EXT_disjoint_timer_query_webgl2` も使える。
- `VulkanFromANGLE` を足すと、GPU プロセスが起動の直後 (約 300 ms) に落ちる。それより前に作った WebGL と 2D canvas のコンテキストは全部失われる。当たり判定が全部 0 になったり、2D canvas の変換行列が消えたりして、もっともらしい数字が出る。
- コンテナの中のネイティブの EGL (device platform、pbuffer) と GLES3 は、NVIDIA で問題なく動く。

## WebGPU (2026-10-30 に訂正)

- headless では、コンテナの中でもホストでも、どのフラグでも SwiftShader にしかならない。
- headless をやめ、コンテナの中で起動した Xvfb の上で画面ありの Chromium にすると、Debian 版でも `nvidia ampere` のアダプタが出る (timestamp-query、subgroups あり)。WebGL2 も同じ設定で ANGLE Vulkan のまま、数字も headless と同じ。
- フレームの時間を計るとき: キャンバスに描いて `onSubmittedWorkDone` を待つと、毎回表示が挟まり Xvfb で 81 ms。オフスクリーンなら 2.3 ms で、うち GPU は 0.05 ms。比べるなら timestamp-query の GPU の時間で。

## DISPLAY が headless の WebGL2 を固める (2026-11-10)

Playwright 1.65、chromium 1254 で確かめた。

- 症状: `getContext("webgl2")` が null を返さずに、ページごと固まる。MapLibre を読むと、main.js の実行の直後から `evaluate` が返らない。どの ANGLE のフラグ (swiftshader、vulkan、gl-egl) でも、古い chromium でも同じ。
- 原因: `DISPLAY` が SSH の X 転送 (`localhost:11.0`) を指していて、ANGLE が `xcb_connect` に失敗し、GPU プロセスが初期化のエラーで終わる。`--enable-logging=stderr` で `DisplayVkXcb.cpp:59 (initialize): xcb_connect() failed` が出る。
- 対処: `env -u DISPLAY`。Playwright なら `launchOptions.env` から `DISPLAY` と `WAYLAND_DISPLAY` を除く。`--use-angle=swiftshader --enable-unsafe-swiftshader` で WebGL2 が出る。

## SwiftShader の描画は時間を食う (2026-09-26)

ヘッドレスの Chromium は SwiftShader で描くので、地図を 1 回描き直すたびに約 90 ms メインスレッドを取られる。ページの中で測った壁時計の時間が数倍に膨らむ。性能を測るときは `--use-gl=angle --use-angle=gl-egl --ignore-gpu-blocklist` を付ける。
