# 通知音、効果音と、聞こえないときの切り分け

KDE Plasma (X11) と PipeWire (PulseAudio 互換)。画面番号は再起動のたびに `:0` と `:1` を行き来するので、`DISPLAY` が要るコマンドの前には `eval "$(/home/yuiseki/Workspaces/.agents/skills/desktop-windows-layout/scripts/desktop_env.sh)"` で今の画面を調べる。

## 出力先 (sink) を先に見る

```bash
LC_ALL=C pactl info | sed -n 's/^Default Sink: //p'
pactl list short sinks
wpctl status
```

この機械のロケールは日本語なので、`pactl` の出力は「デフォルトシンク」「ミュート」などの日本語になる。英語の見出しで絞り込むときは `LC_ALL=C` を付ける。付けないと `Default Sink` の取り出しが空になり、`--device=` が空のまま渡る。

sink の名前は構成で変わる。名前を決め打ちせず、毎回 `Default Sink` を読む。ミュート (`Mute: yes`) と音量も見る。`State: SUSPENDED` はアイドルなら普通。

## 既定の出力先が、何もつながっていない差し口を指していることがある (2026-12-07)

NVIDIA の HDMI 音声が 2 枚 (`0000:04:00.1` と `0000:0a:00.1`) あり、どちらも Pro Audio のプロファイルで `pro-output-*` という sink になっている。既定が `04:00.1` の `pro-output-3` を指していたが、そのカードの HDMI は 4 つとも `not available` で、テレビは `0a:00.1` の 1 つ目の差し口につながっていた。しかも `0a:00.1` の sink は全部ミュートだった。コマンドは全部成功するのに、何も聞こえない。

```bash
LC_ALL=C pactl list cards | awk '/^Card/{c=$0} /hdmi-output/{print c" :: "$0}'   # available の差し口を探す
pactl set-default-sink alsa_output.pci-0000_0a_00.1.pro-output-3
pactl set-sink-mute alsa_output.pci-0000_0a_00.1.pro-output-3 0
```

この切り替えで、1kHz のテスト音と acaption 経由の声の両方が持ち主に聞こえた。既定を変えると VacuumTube など他のアプリの音も移る。

## 効果音を鳴らす

```bash
SINK=$(LC_ALL=C pactl info | sed -n 's/^Default Sink: //p')
paplay --device="$SINK" /usr/share/sounds/freedesktop/stereo/message.oga
```

- `paplay` は `DISPLAY` が要らないが、tmux や SSH からは `XDG_RUNTIME_DIR=/run/user/$(id -u)` が要ることがある。
- `canberra-gtk-play -i dialog-information` は `DISPLAY` が要る。AT-SPI の警告が出ても鳴ることはある。
- `speaker-test -D pulse` は ALSA の pulse プラグインが無く失敗することがある。`paplay` を使う。
- 効果音のファイルは `/usr/share/sounds/freedesktop/stereo/`。

## notify-send では鳴らない

この Plasma の通知デーモンは `sound-name` と `sound-file` に対応していない (`qdbus org.freedesktop.Notifications /org/freedesktop/Notifications org.freedesktop.Notifications.GetCapabilities` で確かめた)。`notify-send` は表示だけで、音は `paplay` で別に鳴らす。

## 聞こえないとき: 長いテスト音で分ける

短い効果音では聞こえたか判断しにくい。1kHz を 1.8 秒鳴らす。

```bash
python3 - <<'PY'
import math, struct, wave
with wave.open('/tmp/asay-tone-1khz.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000)
    for i in range(int(48000 * 1.8)):
        v = int(32767 * 0.35 * math.sin(2 * math.pi * 1000 * i / 48000))
        w.writeframesraw(struct.pack('<hh', v, v))
PY
paplay --device="$(LC_ALL=C pactl info | sed -n 's/^Default Sink: //p')" /tmp/asay-tone-1khz.wav
```

- これが聞こえなければ、出力先かミュートの問題。
- これは聞こえて VOICEVOX が聞こえなければ、合成の WAV を `paplay` で鳴らし、acaption の側か合成の側かを分ける。
- 試しに既定の出力先を変える (`wpctl set-default <ID>`) と、VacuumTube など他のアプリの音も移る。まず `paplay --device=` で試す。
