# 版ごとの違い

## 1.5.5 より前を使わない

- snap の `duckdb` は 1.1.3 (2026-09 時点)。41 GB の Parquet を読むと「No magic bytes」で、当たり外れつきに失敗した (2026-09-28)。原因を追いかけて時間を使ったが、版を上げれば済んだ。
- 1.3.2 は duckdb-spatial の空間関数で原因不明の core dump を起こす (2026-09-15)。落ち方が「変なコアダンプ」なので、原因がスクリプトの側にあるように見える。
- `uvx` で一時的に入れるのではなく、プロジェクトに `uv add "duckdb>=1.5.5"` を入れて固定する。再現が要るものは Dockerfile で版と sha256 を固定する。

## 2.0 で変わったこと (2026-11-09 確認)

`duckdb>=1.5.5` の指定は 2.0.0 を取る。

- 関係 (`con.sql(...)`) に `fetchone()` が無い。`fetchall()[0]` か `con.execute(...).fetchone()` を使う。
- `duckdb.sql(Statement)` が、文の末尾の `;` で構文エラーになる。
- `ST_Distance_Sphere` は `set geometry_always_xy = true` (または false) を明示しないと止まる。2.1 で true が既定になる予定。

1.5 と 2.0 の両方で通すなら、`con.execute(...).fetchone()` を使い、`geometry_always_xy` を明示し、文の末尾の `;` を付けない。直していない古いスクリプトは `duckdb>=1.5.5,<2` に固定して流す。
