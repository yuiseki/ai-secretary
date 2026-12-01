---
name: duckdb-spatial
description: DuckDB と duckdb-spatial で SQL を書く、流す、直すときの版の選び方と落とし穴。Shift_JIS や cp932 の CSV を読むとき、ST_Distance_Sphere や空間結合が遅い・止まる・おかしいとき、core dump や「No magic bytes」で落ちたとき、DuckDB 2.0 で fetchone が無いと言われたとき、rdf 拡張の execute_sparql、duckdb-wasm の OPFS と R-tree、DE-9IM の述語やパターン表を扱うとき、DuckDB への PR や Issue を出すときに使う。
---

# duckdb-spatial

DuckDB で空間 SQL を書くときに、過去に時間を失った落とし穴をまとめたもの。詳しい経緯と実測は `references/` にある。

## まず版を確かめる

- DuckDB は 1.5.5 以上を使う。それより前は空間関数で原因不明の core dump を起こす版 (1.3.2) や、大きな Parquet を当たり外れつきで読めない版 (snap の 1.1.3) がある。落ち方がスクリプトの不具合に見えるので、長い変換の途中で落ちたら、まず `select version()` を見る。
- プロジェクトに `uv add "duckdb>=1.5.5"` を入れて `uv run python` から使う。PATH にある `duckdb` や、素の `import duckdb` が拾う版を信用しない。
- `duckdb>=1.5.5` は今は 2.0 を取る。2.0 は Python の API と空間の既定が変わった。古いスクリプトを流し直すなら `duckdb>=1.5.5,<2` に固定する。

詳しくは [references/versions.md](references/versions.md)。

## すぐ効く落とし穴

- Shift_JIS (cp932) の CSV を `read_csv(..., encoding = 'shift_jis')` で直接読まない。32,000,000 バイト目の手前で 1 バイト壊して止まった例がある。Python で `encoding="cp932"` として読み、UTF-8 に書き直してから DuckDB に渡す。[references/shift-jis.md](references/shift-jis.md)
- `ST_Distance_Sphere` は点しか受けず、座標の順に注意する。2.0 では `set geometry_always_xy = true` (か false) を明示しないと止まる。メートルで測るなら、投影してから測る。
- R-tree の索引は、テーブルスキャンの直上のフィルタにしか効かない。相関 EXISTS や、同じフィルタに距離関数を混ぜると全件走査に戻る。矩形の `ST_Intersects` を `WITH ... AS MATERIALIZED` に分け、正確な距離は外で測る。
- 空間結合の ON 句に空間の条件と `<>` を並べると、`SPATIAL_JOIN` にならず `NESTED_LOOP_JOIN` になることがある。`EXPLAIN` で結合の種類を見てから大きなデータに流す。
- 相関サブクエリは総当たりに展開されうる。1 本で 40 GB を使い切って機械を止めた例がある。`memory_limit` は上限の代わりにならないので、実データを読む実行は OS の側でメモリに上限を掛けて流す。
- DuckDB Spatial 1.5.5 には `ST_Relate` が無い。DE-9IM の行列は shapely の `a.relate(b)` で取る。

## 必要なときに読む

| 場面 | reference |
|---|---|
| 版ごとの違い、2.0 の API の変化 | [versions.md](references/versions.md) |
| cp932 の CSV | [shift-jis.md](references/shift-jis.md) |
| rdf 拡張の `execute_sparql`、GeoSPARQL を SQL に下ろす | [rdf-execute-sparql.md](references/rdf-execute-sparql.md) |
| ブラウザの duckdb-wasm、OPFS、R-tree の速さ | [wasm-opfs-rtree.md](references/wasm-opfs-rtree.md) |
| DE-9IM のパターン表、述語の定義 | [de9im.md](references/de9im.md) |
| DuckDB や duckdb-spatial に PR や Issue を出す | [contributing-with-ai.md](references/contributing-with-ai.md) |
