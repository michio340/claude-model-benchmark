# タスクL1: 構造化抽出

以下の日本語の問い合わせメール本文から、指定スキーマのJSONを抽出せよ。

---
件名: 【至急】ご請求内容の相違について（10月分）

株式会社ミナトデザイン 経理ご担当者様

いつもお世話になっております。合同会社アオゾラ・ワークスの田村と申します。

10月14日に受領いたしました請求書（番号 INV-2025-1042）ですが、
弊社発注書 PO-8871 の内容と金額が相違しております。

発注時: ロゴ制作一式 380,000円（税別）、バナー制作5本 @24,000円（税別）
請求書: ロゴ制作一式 380,000円（税別）、バナー制作6本 @24,000円（税別）

バナーは当初5本でご発注しており、6本目は11月分として別途発注予定のものです。
つきましては、請求書の再発行をお願いできませんでしょうか。

なお、支払期日は11月30日となっておりますが、
再発行に伴い12月15日への変更をご相談させていただければ幸いです。

お手数をおかけしますが、10月28日までにご返信いただけますと助かります。

合同会社アオゾラ・ワークス
田村 圭吾
tamura@aozora-works.example.jp
03-5555-0198
---

## 出力スキーマ

```json
{
  "sender": {"company": string, "person": string, "email": string, "phone": string},
  "invoice_number": string,
  "po_number": string,
  "discrepancy": {
    "item": string,
    "ordered_qty": number,
    "invoiced_qty": number,
    "unit_price_excl_tax": number
  },
  "correct_total_excl_tax": number,
  "requested_actions": [string],
  "payment_due_original": "YYYY-MM-DD",
  "payment_due_requested": "YYYY-MM-DD",
  "reply_deadline": "YYYY-MM-DD",
  "urgency": "high" | "medium" | "low"
}
```

## 制約
- 年は2025年とする。
- `correct_total_excl_tax` は「発注書どおりの正しい税別合計」を計算して数値で入れること。
- `requested_actions` は依頼されている具体的アクションを短い日本語の文字列で列挙。
- 出力は **JSONのみ**。前置き・解説・コードフェンス一切なし。

## 提出方法
結果を `OUTPUT_PATH`（下で指定）に書き込むこと。ファイルの中身はJSONのみ。
