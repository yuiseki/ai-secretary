# 分析

データは 2 層。全体の件数、金額、期間の比較は主データ (Gmail の領収書) を正とし、メニューの頻度と店ごとのメニュー構成は補完データ (ubereats.com の注文詳細) で足す。同じ軸で値が食い違えば主データを正とし、補完データは「詳細の参考値」として別に示す。メニューの分析には、補完データがどの期間を覆っているかを必ず添える。

## 1. 主データを集める (Gmail)

`gog` で領収書メールを年ごとに取る。検索の条件は次のとおり。

```text
from:noreply@uber.com (subject:"Uber Eats" OR subject:"Uber の領収書")
```

- 全期間を本文つき (`--include-body --all`) で 1 回に取ると重い。年で分ける。最新だけなら今年の分だけ取り直す。
- `gog` は keyring の都合で、TTY が無いと `no TTY available...` で失敗することがある。そのときは TTY のある端末で流す (`gog` スキル)。

## 2. 補完データを足す (ubereats.com)

ログイン状態を作ってから (SKILL.md)、注文履歴のページで `getPastOrdersV1` の応答を拾う。スクロール 1 回でおよそ 10 件。

```bash
playwright-cli -s=uber run-code "async page => {
  const responses = [];
  page.on('response', async r => {
    if (r.url().includes('getPastOrdersV1') && r.status() === 200) {
      try { responses.push(await r.json()); } catch (e) {}
    }
  });
  await page.goto('https://www.ubereats.com/jp/orders');
  await page.waitForTimeout(5000);
  for (let i = 0; i < 10; i++) {
    await page.evaluate(() => window.scrollBy(0, 3000));
    await page.waitForTimeout(4000);
  }
  return responses;
}" > .ai-secretary/uber_eats_data/uber_eats_batch_raw.json
```

`.ai-secretary/uber_eats_data` を詳細データの正とし、取った分は既存の注文 ID と重ならないものだけを、連番のファイル (`uber_eats_NNN.json`) として足す。以前の手順にあった `merge_batch.py` は見当たらない (2026-12-07)。足すときは ID の重なりを自分で確かめる。

補完データの癖:

- `fareInfo.totalPrice` は 100 倍の値 (`146000` は 1460 円)。
- 日時は UTC。時間帯を見るときは JST に直す。

## 3. 集計する

```bash
python3 .agents/skills/uber-eats/scripts/analyze_uber_orders.py --windows 7,30
python3 .agents/skills/uber-eats/scripts/analyze_uber_orders.py --windows 7,30,90 --top-stores 30
```

- `--detail-mode auto` (既定) で、補完データがあれば重ねて集計する。`on` は補完データを必須に、`off` は無視する。
- 出力は `.ai-secretary/uber-analysis/` の `uber_orders_all.csv` と `uber_orders_summary_all.json`。
- 期間の基準時刻は実行した時刻 (`analysis_anchor`)。期間どうしを比べるときは、実行時刻を揃える。

補完データだけを CSV に並べたいとき:

```bash
for f in .ai-secretary/uber_eats_data/uber_eats_*.json; do
  jq -r '.data.ordersMap[] | select(.baseEaterOrder.isCompleted == true)
    | [.baseEaterOrder.completedAt, (.storeInfo.title // ""),
       ([(.baseEaterOrder.shoppingCart.items[]?.title)] | join(",")),
       ((.fareInfo.totalPrice // 0) / 100)] | @csv' "$f"
done > .ai-secretary/uber-analysis/uber_detail_orders.csv
```

## 出力の読み方

- `totals`: 全期間の件数、合計、平均、中央値 (主データ)。
- `analysis_windows.last_7d` など: その期間の `totals`、直前の同じ長さの期間との増減 (`compare_previous_same_length_window`)、日別、曜日別、時間帯別 (`by_day`、`by_weekday`、`by_hour`)、店の順位 (`top_stores_by_orders`、`top_stores_by_spend`)。
- 補完データがあれば、よく頼むメニュー、店ごとのメニューを足す。
