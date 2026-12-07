# 注文

指定の商品をカートに入れ、注文を確定する。確定は代金が発生して取り消せないので、5 の前に必ず持ち主の承認を得る (SKILL.md)。

## 流れ

1. ログイン状態を作り、playwright-cli に読み込む (SKILL.md)。
2. 店のページで商品をカートに入れる。

```javascript
const item = page.locator('text=すた丼元祖盛り(腹十分目)').first();
await item.click({ force: true });
await page.waitForTimeout(2000);
await page.locator('button[data-testid="add-to-cart-button"]').first().click({ force: true });
```

3. `/checkout` で `magicUpsell` (追加の勧め) が出たら、必ず「スキップ」で閉じる。

```javascript
const skip = page.locator('button:has-text("スキップ"), button:has-text("Skip")').first();
if (await skip.isVisible()) { await skip.click({ force: true }); await page.waitForTimeout(3000); }
```

4. 確定の前に、画面から店、商品、数量、合計金額、届け先を読み取って持ち主に見せ、承認を待つ。
5. 承認を得てから確定する。

```javascript
const confirm = page.locator('button:has-text("注文を確定する")').last();
if (await confirm.isVisible()) { await confirm.click({ force: true }); await page.waitForTimeout(15000); }
```

6. 成功を確かめる。
   - URL が `ubereats.com/jp/orders/...` に移ったか。
   - 「ご注文の品を準備しています…」など、進行中の文言が出ているか。
   - 必要なら `gog gmail search 'from:noreply@uber.com "領収書"'` で領収書を確かめる。

## 詰まったとき

- ボタンが押せない: `force: true` を付ける。
- ログイン画面に戻される: Cookie の期限切れか、`sameSite` の変換を疑う。`cookie_to_state.py` で作り直す。
- 商品が見つからない: 届け先の住所 (`lat`、`lng`) の設定を確かめる。
