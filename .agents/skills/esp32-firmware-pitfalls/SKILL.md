---
name: esp32-firmware-pitfalls
description: ESP32 と ESP32-S3 の機器 (M5Stack Cardputer ADV、StopWatch、ATOMS3R、XIAO S3、StampFly など) でファームを焼く、入れ替える、シリアルのログを読むときの落とし穴。シリアルを開くたびに rst:0x15 で再起動するとき、Meshtastic を鍵と ID を保ったまま入れ替えるとき、esptool の read-flash が途中で落ちるとき、ArduPilot の ESP32 ビルドでセンサが入っていないとき、Meshtastic のコンソールが黙るとき、ファームの入れ替え後に SD が cardType=0 になるとき、Meshtastic 2.8 が BLE で再起動を繰り返すとき、M5GFX の画面が遅い・真っ暗になるときに使う。
---

# esp32-firmware-pitfalls

ESP32 の機器で、症状の原因を機体の故障に求める前に疑うことの一覧。どれも、ビルドや書き込みは成功し、エラーも出ないまま起きた。

## 焼いたものが意図したものか

- ArduPilot の ESP32 ビルドは、ブランチを切り替えたら必ず `./waf configure --board=...` からやり直す。`hwdef.dat` は configure のときに `build/<board>/hwdef.h` へ変換されるので、`./waf copter` だけだと前のブランチの hwdef のまま、センサの入っていないファームが黙ってできる。焼く前に `hwdef.h` と `hwdef.dat` の時刻と中身を比べる。[references/flashing.md](references/flashing.md)
- 統合イメージ (`.factory.bin`) を 0x0 に焼くと nvs が消える。設定と鍵を残すなら、パーティションの表が同じことを確かめて app0 だけを焼く。[references/flashing.md](references/flashing.md)

## シリアルを開くとリセットする

Linux の cdc_acm は、ボーレートが 0 でないポートを開いた瞬間に DTR と RTS を立てる。ESP32-S3 の内蔵 USB-Serial/JTAG ではこれがリセットの線なので、開くたびに `rst:0x15 (USB_UART_CHIP_RESET)` で再起動する。pyserial で開く前に `dtr=False` にしても、カーネルが先に立てるので効かない。

```sh
stty -F "$PORT" 0 raw -echo -hupcl clocal   # ボーレート 0
```

この後は `os.open` と `os.read` で読み、termios に触らない。ログの冒頭に `rst:` の行があれば、自分がリセットしたと疑う。CP2104 などの USB シリアル変換の機体では、`-hupcl` が無いと次に開いたときに必ずリセットする。

## 共有バスとファームの入れ替え

ソフトリセットは、前のファームが残した周辺機器の状態を消さない。バスを共有する機体でファームを入れ替えたら、最初の 1 回は電源を切って立ち上げる。SD の `cardType=0` を「カードの故障」と読む前に、バスを共有する相手を疑う。[references/cardputer-and-meshtastic.md](references/cardputer-and-meshtastic.md)

## 必要なときに読む

| 場面 | reference |
|---|---|
| app0 だけ焼く、read-flash が落ちる、ArduPilot の hwdef | [flashing.md](references/flashing.md) |
| Cardputer ADV、Meshtastic のコンソール、LoRa と SD、2.8 の BLE | [cardputer-and-meshtastic.md](references/cardputer-and-meshtastic.md) |
| M5GFX の表示の速さ、画面が真っ暗 | [m5-display.md](references/m5-display.md) |
