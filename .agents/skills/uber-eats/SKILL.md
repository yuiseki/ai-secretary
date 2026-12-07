---
name: uber-eats
description: >
  持ち主の Uber Eats の注文履歴を集めて分析する、過去の傾向と時間帯からお店を提案する、指定の商品を注文する。
  「おなかすいた」「何か食べたい」「Uber Eats オススメ教えて」「今日のお昼/夜は何がいいかな」「Uber Eats の注文を分析して」
  「直近 30 日の出前の傾向」「Uber Eats でこの商品を注文して」「そのお店はなくなった」と言われたとき、
  uber-eats-analysys、uber-eats-recommend、uber-eats-exec-order と呼ばれたときに使う。
---

# uber-eats

3 つの仕事は同じデータとログイン状態を共有する。

| 仕事 | 詳細 |
|---|---|
| 分析: 領収書メールと注文履歴から、件数、金額、店、時間帯、メニューを集計する | [references/analysis.md](references/analysis.md) |
| 提案: 時間帯とご無沙汰の店から、いま開いている店を理由つきで勧める | [references/recommend.md](references/recommend.md) |
| 注文: 指定の商品をカートに入れて注文を確定する | [references/order.md](references/order.md) |

## 注文の確定は、必ず持ち主の承認を得てから

注文の確定は代金が発生し、取り消せない。確定のボタンを押す前に、店、商品、数量、合計金額、届け先を持ち主に見せ、「確定してよい」と言われてから押す。「注文して」と頼まれていても、確定の直前にもう一度聞く。提案や分析の流れの中で、頼まれていない注文をしない。

## データの置き場 (`~/Workspaces` からの相対パス、どれも git の外)

| パス | 中身 |
|---|---|
| `.ai-secretary/uber-analysis/` | 主データ。Gmail の領収書 (`raw_by_year/uber_YYYY.json`) と集計結果。全体の件数と金額はここが正 |
| `.ai-secretary/uber_eats_data/` | 補完データ。ubereats.com の注文詳細 (`uber_eats_NNN.json`)、メニュー明細の正。期間は主データより短いことがある |
| `.ai-secretary/uber-eats-knowlegde/<店名>.md` | 閉店、配達範囲外などで頼めない店。提案から外す |
| `.cookie/user-eats.cookie.json` | ブラウザから書き出した Cookie |
| `.ai-secretary/uber-auth-state.json` | Playwright 用のログイン状態 |

## ログイン状態を作る (提案、詳細の取得、注文で共通)

```bash
python3 .agents/skills/uber-eats/scripts/cookie_to_state.py \
  .cookie/user-eats.cookie.json .ai-secretary/uber-auth-state.json
playwright-cli -s=uber open --browser=firefox
playwright-cli -s=uber state-load .ai-secretary/uber-auth-state.json
```

ログイン画面に戻されたら、Cookie の期限切れを疑い、持ち主に書き出し直しを頼む。Cookie もログイン状態も中身を表示しない。
