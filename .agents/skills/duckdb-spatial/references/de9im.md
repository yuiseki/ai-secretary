# DE-9IM のパターン表は原典ごとに食い違う

空間の述語 (Equals、Within、Crosses、Disjoint など) の DE-9IM パターンを、仕様や証明のライブラリから写さない。照合は shapely (GEOS) の `a.relate(b)` で数秒でできる。DuckDB Spatial 1.5.5 には `ST_Relate` が無い。

## SFA 1.2.1 の自己矛盾 (2026-09-25)

SFA 1.2.1 の 6.1.15.3 は、各述語を点集合の式と DE-9IM のパターンの両方で与えて同値と主張するが、3 か所で食い違う (Lean で形式的な反例を作って確かめた)。

- Equals: `a ⊆ b ∧ b ⊆ a` と `TFFFTFFFT`。同じ点どうしで破綻する (点には境界が無く、BB が T にならない)。JTS はソースのコメントでこれを認め、`T*F**FFF*` に直している。
- Within: `(a∩b=a) ∧ (I(a)∩E(b)=∅)` は II≠∅ を含まない。多角形の辺の上の点で `T*F**F***` と食い違う。
- Crosses: 1.2.1 で次元の条件を「常に真」として削ったが、線と線では偽。同じ直線の上で重なる線分で `0********` と食い違う。

GEOS (shapely) は 3 件ともパターンの側の答えを返す。原文は https://docs.ogc.org/is/06-103r4/06-103r4.pdf (portal.ogc.org の artifact_id=25355 は HTML のリダイレクトなので、直接の URL を使う)。

## GeoSPARQL 1.1 (22-047r1) の誤記 (2026-09-25)

- Table 2 の disjoint が `FF**FF****` で 10 文字ある。
- Table 6 (関数の表) は、intersects の行に touches のパターンを載せている。
- crosses の線と線が、Table 2 では `0********`、Table 6 では `0*T***T**`。
- Requirement 44 は、関数を Simple Features のパターンに合わせると定義するので、照合は SFA の側で行う。
- crosses は面と面には当てはまらない。点と線の `T*T***T**` を面と面に当てると、overlaps と同じ集合になる。
- DE-9IM の `T` は文字ではなく、0、1、2 のどれか。文字として比べて 0 件と誤って判定したことがある。

## NetTopologySuite.Proofs の表 (2026-09-25、commit 32f684f)

grootstebozewolf/NetTopologySuite.Proofs (Rocq) の `theories/DE9IM.v` は行列の代数だけで、幾何と結ばれていない。パターンの表が JTS の `IntersectionMatrix.java` と合わない。

- `pat_disjoint` が EI と EB まで F を求める。GEOS で離れた長方形 (`FF2FF1212`) や離れた点 (`FF0FFF0F2`) が disjoint にならない。
- `pat_intersects_3` と `pat_covers_3` が、BI でなく IE を見ている。どの組も intersects_3 を満たす。
- `pat_touches_1` と `pat_touches_3` は II=F を欠き、touches_3 は EI と EB を見ている。
- `RelateAreaArea.v` などの証人の行列は手書きの定数で、GEOS の実際の出力 (重なりは `212101212` など) と違う。

## どうするか

述語は集合で定義し、行列は導出して、GEOS の実際の出力で検査する。
