# Shift_JIS の CSV は 32 MB の境で壊れる

DuckDB 1.5.5 で `read_csv(..., encoding = 'shift_jis')` を使い、警察庁の交通事故オープンデータ `honhyo_2024.csv` (62 MB) を全列で読んだら、149,528 行目で「Invalid unicode (byte sequence mismatch)」になって止まった (2026-10-02)。

- その行は ASCII だけ。エラー表示の `?` は元のファイルに無い。
- 位置は 31,999,999 バイト目で、10 進の 32,000,000 の切れ目の 1 バイト手前。`threads=1` でも `buffer_size` を変えても、同じ文 (`create table as select *`) なら毎回同じ行で止まる。`count(*)` は通る。
- 仮説: 文字コードの変換を固定の大きさのかたまりで行い、境目の 1 バイトを壊している。確かめたのは 1 ファイルだけ。境目が化けても有効な文字になる場所なら、止まらずに黙って値が変わる恐れがある。

## どうするか

日本の公的な CSV (cp932) は、Python で読んで UTF-8 に書き直してから DuckDB に渡す。

```python
with open(src, encoding="cp932", newline="") as f, open(dst, "w", encoding="utf-8", newline="") as g:
    for line in f:
        g.write(line)
```

32 MB を超える Shift_JIS のファイルを、DuckDB の `encoding` で直接読まない。
