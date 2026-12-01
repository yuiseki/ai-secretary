# duckdb-wasm の OPFS と空間検索

ブラウザの duckdb-wasm に地点のデータを持たせる PoC で測った (2026-09-26)。

## OPFS

- `@duckdb/duckdb-wasm` 1.33.1-dev57.0 (DuckDB 1.5.4) は `opfs://` を開けるが、`Buffering missing file: opfs:/...` と出てメモリに書く。永続化しない。1.32.0 (DuckDB 1.4.3) は、再起動の後も復元できる。
- 1.32.0 でも、既存の DB を空 (0 バイト) の WAL で開くと、COMMIT が `File is not opened in write mode` で失敗する。大きさ 0 のファイルは直接 I/O に登録されず、WAL を再生するための読み取りのハンドルが残るため。OPFS に seed の DB を丸ごとコピーしたときに起きる。open の前に `db.registerFileHandle(path + '.wal', handle, BROWSER_FSACCESS, true)` を呼ぶ。読み取りだけのテストでは見つからないので、再起動の後の書き込みを必ず試す。
- ROLLBACK のエラー (`cannot rollback - no transaction is active`) が、本当の原因を隠す。ROLLBACK の失敗は握りつぶし、元のエラーを投げる。
- 同じオリジンの 2 つ目のタブは、`createSyncAccessHandle` のロックで開けない。
- json 拡張も `extensions.duckdb.org` から自動で読み込まれる。オフラインにするなら、spatial と json の両方を自分で配信し、`SET GLOBAL custom_extension_repository` と `autoinstall_extension_repository` をそこへ向ける。

## 空間検索

- `ST_Distance_Sphere` は [lat, lon] の順 (この版)。両辺に `ST_FlipCoordinates` を掛ける。
- `RTREE_INDEX_SCAN` は、テーブルスキャンの直上のフィルタにしか効かない。相関 EXISTS はハッシュ結合と全件走査になる。距離の関数を同じフィルタに入れても全件走査に戻る。`WITH geo AS MATERIALIZED (矩形の ST_Intersects)` に分け、正確な距離は外で測る。
- 遅さの元は木の探索ではなく、候補の行を 1 行ずつ取り出す fetch (列の多い表で約 0.05 ms/行)。細い専用の表と整数のキーで半分になった。候補の数に比例するので、広い範囲では全件走査のほうが速い。
- ヘッドレスの Chromium は SwiftShader で描くので、地図を 1 回描き直すたびに約 90 ms メインスレッドを取られる。ページの中で測った時間が数倍に膨らむ。性能を測るときは `--use-gl=angle --use-angle=gl-egl --ignore-gpu-blocklist` を付ける。
