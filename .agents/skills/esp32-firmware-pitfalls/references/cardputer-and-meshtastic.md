# Cardputer ADV と Meshtastic

## Meshtastic の USB コンソールは黙る (2026-08-23)

Meshtastic のファームの USB シリアルのコンソールを `cat` で読むと、起動のバナーの数行だけ取れて、その後は黙る。原因は `config.security.serial_enabled` ではない。`SerialConsole` のコンストラクタが `setHostDraining(false)` を呼び、`Port.setTxTimeoutMs(0)` にしている (SerialConsole.cpp の 77、187 行)。HWCDC はバッファが埋まったら書き込みを捨てる設定になり、ホストが吸っていると確定するのは、プロトコルのクライアントが話しかけたときだけ。`cat` で読んでいても、大量のログは落ちる。`serial_enabled true` にしても戻らないのは、これが理由。

実機から情報を取る経路は 3 つ。

- 数値なら、メッシュのテキストの返信で返させる。
- 画素なら、SD カードを抜いて PC で読む。
- テキストなら、Meshtastic CLI のログのレコードの経路 (`--seriallog` と `debug_log_api_enabled`)。

色や表示の確かめは、人に目で見てもらうのがどれより速い。シリアルを繰り返し開き直すとリセットのループになるので、開くのは `cat` で 1 回だけにする (ボーレート 0 で開けば開き直しても安全)。

## LoRa がソフトリセットを越えて SPI を掴む (2026-08-30)

Meshtastic から地図のファームへ入れ替えた直後に、microSD が刺さっているのに認識されなかった。

```
[sd] sent 100 dummy clocks with CS high; miso idle=1   ← 配線は生きている
APP_OP_COND failed: 1                                   ← ACMD41、FS より前の握手
f_mount failed: (3) The physical drive cannot work
[sd] sd: 20000000Hz FAIL cardType=0 size=0MB
```

Cardputer ADV の Cap LoRa-1262 は、SD と MOSI、MISO、SCK を共有し、CS だけが違う。LoRa の NSS を HIGH に保たないと、LoRa が MISO を掴み続けて SD が全く見えない。ファームは NSS を HIGH にするが、RST は HIGH (リセットの解除) にするだけで、実際にはリセットをかけない。直前まで Meshtastic が LoRa を使っていると、その状態がソフトリセットを越えて残る。

- 直し方は USB の抜き差し。RTS のパルスによるソフトリセットでは LoRa の電源が切れないので消えない。電源を切ったときだけ消える。
- 電源を切った後は、地図のファームから同じソフトリセットをしても再現しない (`20000000Hz OK cardType=3`)。壊すのは、Meshtastic から出てくる 1 回だけ。
- カードが本当に死んでいるときは、握手ではなく Read Capacity で失敗する。

## Meshtastic 2.8 は BLE で再起動を繰り返す (2026-10-01)

Cardputer ADV (ESP32-S3) で、Meshtastic 2.8.0 と 2.8.1 は、BLE を有効にすると起動の直後に落ちて、再起動を繰り返す。

```
BLE assert emi.c 164, param 00000000 00001000
Guru Meditation Error: Core 0 panic'ed (Interrupt wdt timeout on CPU0)
rst:0xc (RTC_SW_CPU_RST)
```

| 構成 | 結果 |
|---|---|
| 2.7.22 と BLE 有効 | 安定 |
| 2.8.0 と BLE 有効 | ループ |
| 2.8.1 と BLE 有効 | ループ |
| 2.8.x と BLE 無効 | 安定 |

upstream を 9/30 まで進めても直らない (`f8a8d12 fix(ble): ... (#11650)` は別の症状)。`emi.c` は ESP-IDF の側の BLE のコントローラなので、Arduino core の版の差が怪しいが未検証。

回避は `meshtastic --port <by-id のパス> --set bluetooth.enabled false`。ループの最中でも起動の合間につながるので、再試行すれば通る。設定は spiffs にあるので app を入れ替えても残る。つまり、ファームを戻すだけでは直らない。upstream に報告するなら、改造の無い素の 2.8.1 でも再現することを先に確かめる。
