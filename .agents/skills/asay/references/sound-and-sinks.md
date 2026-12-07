# 通知音、効果音と、聞こえないときの切り分け

KDE Plasma (X11) と PipeWire (PulseAudio 互換)。2026-12-07 の X の画面は `DISPLAY=:0` (`XAUTHORITY=/run/user/1000/gdm/Xauthority`)。以前は `:1` だったので、`xdpyinfo` で確かめてから使う。

## 出力先 (sink) を先に見る

```bash
pactl info | sed -n 's/^Default Sink: //p'
pactl list short sinks
wpctl status
```

sink の名前は構成で変わる。2026-12-07 には `alsa_output.pci-0000_04_00.1.pro-output-*` などの名前で、以前の `...hdmi-stereo` は無くなっていた。名前を決め打ちせず、毎回 `Default Sink` を読む。VacuumTube の音が出ている sink に揃えると、持ち主に届きやすい。ミュート (`MUTED`) と音量も見る。`State: SUSPENDED` はアイドルなら普通。

## 効果音を鳴らす

```bash
SINK=$(pactl info | sed -n 's/^Default Sink: //p')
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
paplay --device="$(pactl info | sed -n 's/^Default Sink: //p')" /tmp/asay-tone-1khz.wav
```

- これが聞こえなければ、出力先かミュートの問題。
- これは聞こえて VOICEVOX が聞こえなければ、合成の WAV を `paplay` で鳴らし、acaption の側か合成の側かを分ける。
- 試しに既定の出力先を変える (`wpctl set-default <ID>`) と、VacuumTube など他のアプリの音も移る。まず `paplay --device=` で試す。
