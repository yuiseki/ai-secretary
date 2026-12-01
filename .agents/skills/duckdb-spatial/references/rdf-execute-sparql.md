# rdf 拡張の execute_sparql

DuckDB の community 拡張 rdf (nonodename/duck_rdf) の `execute_sparql(sparql, mapping)` を、GeoSPARQL の問い合わせを空間 SQL に下ろす PoC で調べた (2026-09-25、DuckDB 1.5.5、rdf 6e595d2、spatial eb1e57c)。

## plan にどう入るか

- `execute_sparql` は bind_replace で、翻訳した SQL を外側の問い合わせの plan に直接埋め込む。`EXPLAIN` に `execute_sparql` のノードは出ない。外側の `ST_Intersects` や `ST_Within` は `SPATIAL_JOIN` になる。
- 外側に書いた filter は、翻訳側の DISTINCT を越えて Parquet の scan まで押し下げられる。
- 出力の列は `v_<変数名>` で、すべて VARCHAR の字句形。GEOMETRY の列は `CAST(geom AS VARCHAR)` の WKT になるので、外側で `ST_GeomFromText` が要る。Natural Earth の admin-0 10m では WKB がバイト単位で往復一致した。
- 翻訳した SQL は `SELECT DISTINCT` を付けるので、plan に `HASH_GROUP_BY` が出る。
- mapping のパスは絶対パスで渡す。`$param` の prepared parameter は使える。
- `SPATIAL_JOIN` になるかどうかは、SPARQL と関係なく問い合わせの形で決まる。ON 句の空間の条件と WHERE の `<>` が同居すると、素の SQL でも `NESTED_LOOP_JOIN` になることがある。

## geof:sfWithin を下ろすときの壁

- 組み込みでない IRI の関数は、翻訳器が例外にする。sql2rdf v2.2.2 に関数を登録する拡張点は無い。
- `rr:class` で TriplesMap を絞らない。predicate を 2 つの map で共有すると、関係の無い問い合わせまで UNION BY NAME になる。
- FILTER は DISTINCT の外側の VARCHAR の列に置かれる。FILTER より後に束縛される変数は、範囲の外として拒否される (rdflib の `translateAlgebra` は FILTER をグループの先頭に書くので衝突する)。
- VARCHAR を GEOMETRY に戻す filter (`ST_GeomFromText`、CAST) は DISTINCT を越えて押し下げられない (`length()` などは越える)。結果として `SPATIAL_JOIN` にならず、無関係な 2 辺の全組み合わせでメモリが尽きる。
- 翻訳した SQL の内側で、元の GEOMETRY 列に `ST_Within` を置けば `SPATIAL_JOIN` になる。規模に耐える下ろし方は、翻訳器の中に要る。

## 翻訳器を差し替えるとき

- community の rdf 6e595d2 の中身は sql2rdf v2.1.5 (v2.2.2 ではない)。duck_rdf 6e595d2 と、submodule の DuckDB d8cdaa3 (v1.5.5) で自前ビルドでき、`FETCHCONTENT_SOURCE_DIR_SQL2RDF` で翻訳器を差し替えられる。sql2rdf の `external/serd` submodule は自分で init する。
- 自前ビルドを `LOAD 'path'` しても、`duckdb_extensions()` は community の install_path と版を表示し続ける。本当に読まれたファイルは `/proc/<pid>/maps` で見る。
- sql2rdf の IR では `SpjRelation.whereConds` と `ColumnInfo.nativeColumnRef` (cast する前の列) を使う。flatten の後で FILTER の直下の Spj に `ST_Within(native, native)` を入れると、DuckDB が `SPATIAL_JOIN` にする。

## 空間結合の表示

- 空間結合は `ST_Contains(a, b)` を `ST_Within(b, a)` に正規化して表示する。
- `ST_Disjoint` は空間結合にならず、`BLOCKWISE_NL_JOIN` の条件になる。JSON の plan では、キーが "Conditions" でなく "Condition"。
- filter にしか使わない geometry を DISTINCT から外すと、重複の数が変わりうる。cast だけをやめて元の列をキーにすると、8.7 秒が 1.7 秒になった。
