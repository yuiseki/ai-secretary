# 焼く、入れ替える

## Meshtastic を鍵と ID を保ったまま入れ替える (2026-08-29)

Cardputer ADV のカスタムの Meshtastic から公式の Meshtastic 2.7.22 へ、ノードの ID、秘密鍵、チャンネル、所有者名を保ったまま入れ替えた。

- Meshtastic の設定の本体は spiffs (LittleFS) にある (`prefs`、`config.proto`、`channels.proto`)。nvs ではない。spiffs を触らなければ ID も鍵も残る。
- 成り立つ条件は、パーティションの表が同じこと。公式の `env:m5stack-cardputer-adv` は `board_build.partitions = default_8MB.csv` で、実機と完全に一致した。実機は `esptool --no-stub read-flash 0x8000 0xC00` で読み (32 バイトごとに `aa50` で始まるエントリ)、配布の .bin の 0x8000 にも同じ表が埋まっていることを確かめる。
- app0 だけを焼く。配布物が `.factory.bin` でも、0x10000 から後ろが app なので切り出す。

```python
app = open(factory, "rb").read()[0x10000:]   # 先頭が 0xE9 であること
```

```sh
esptool --port <by-id のパス> write-flash 0x10000 app.bin
```

- `.factory.bin` を 0x0 に焼かない。統合イメージは隙間を 0xFF で埋めていて、esptool は書き込む前にセクタを消すので、nvs (0x9000) が消える。spiffs (0x670000) には届かないが、nvs には BLE のボンディングの鍵などが入っている。
- otadata を確かめる。`app1` が 0xFF なら app0 が動いている。seq0=1、seq1=0xFFFFFFFF は ota_0 を指す。動いていないほうのスロットに焼いても反映されない。
- 設定を残すと、残したくない設定も残る。メモリの都合で `bluetooth.enabled: false` にしていたカスタムから入れ替えると、BLE は立たないまま。入れ替えの後に `--get bluetooth.enabled` を見る。変えた後は再起動が要る (`rebootCount` が増えたかで確かめる)。
- BLE の確認でスキャンに出なくても慌てない。スマホがつないだ時点で広告は止まる。
- 入れ替える前に、fullflash、spiffs、nvs、パーティションの表を退避しておく。戻すなら fullflash を 0x0 へ。

## read-flash が途中で落ちる (2026-08-29)

`Packet content transfer stopped`、`Corrupt data, expected 0x1000 bytes`。`--no-stub` だけでは足りない。大きさの閾値ではなく断続的な失敗で、256 KB は 3 回続けて落ち、64 KB と 32 KB は通り、20 KB が落ちた。64 KB に分けて 6 回まで再試行すると 8 MB まで終わる。書き込みは 1 回で通った (2.2 MB を 13.5 秒、`Hash of data verified`)。

16 MB 全体の read-flash は stub でも約 25 分かかる (毎秒 11 KB ほど)。ssh 越しに流すなら、timeout を短くすると先に切れる。

## ArduPilot の ESP32 ビルドとブランチの切り替え (2026-08-15)

ESP32 では `hwdef.dat` は configure のときに `build/<board>/hwdef.h` へ変換される。ブランチを切り替えて `./waf copter` だけを流すと、前のブランチの hwdef.h がそのまま使われ、コンパスも ToF も入っていないファームが黙ってできる。ビルドは成功し、エラーも警告も出ない。

ToF が `No Data` を返し続けたので、センサの故障、電源、アドレスの衝突を疑って長い時間を使った。実際には、ToF のコードがファームに入っていなかった。

```sh
grep -n "I2C_ADDR_INIT_LIST\|COMPASS" build/esp32s3m5stampfly/hwdef.h
stat -c '%y %n' build/esp32s3m5stampfly/hwdef.h \
  libraries/AP_HAL_ESP32/hwdef/esp32s3m5stampfly/hwdef.dat
```

書き込みのスクリプトに、`hwdef.dat` が `hwdef.h` より新しければ止める検査を入れておく。症状の原因を機体に求める前に、焼いたバイナリが本当に意図したものかを確かめる。
