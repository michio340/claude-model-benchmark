import csv
import unicodedata
from collections import OrderedDict


def _normalize_amount(raw: str):
    """Normalize a raw amount string to an int (yen, no decimals).

    Returns (value, note) where value is an int on success, or
    (None, error_message) on failure.
    """
    if raw is None:
        return None, "amount が空です"

    s = unicodedata.normalize("NFKC", raw).strip()
    if s == "":
        return None, "amount が空です"

    s = s.replace(",", "")

    try:
        f = float(s)
    except ValueError:
        return None, f"amount を数値として解釈できません: {raw!r}"

    if f != int(f):
        return None, f"amount が整数円で表現できません（小数が発生): {raw!r}"

    return int(f), None


def _normalize_date(raw: str):
    """Extract 'YYYY-MM' from a date string that may use '-' or '/' separators."""
    if raw is None:
        return None, "date が空です"
    s = raw.strip()
    if s == "":
        return None, "date が空です"
    s = s.replace("/", "-")
    parts = s.split("-")
    if len(parts) < 2:
        return None, f"date の形式を解釈できません: {raw!r}"
    year, month = parts[0], parts[1]
    if not (year.isdigit() and month.isdigit()):
        return None, f"date の形式を解釈できません: {raw!r}"
    if len(year) != 4 or not (1 <= int(month) <= 12):
        return None, f"date の形式を解釈できません: {raw!r}"
    return f"{year}-{int(month):02d}", None


def monthly_summary(csv_path: str) -> tuple[dict, list]:
    summary: "OrderedDict[str, dict]" = OrderedDict()
    issues: list = []
    seen_txn_ids: set = set()

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            txn_id = (row.get("txn_id") or "").strip()
            if not txn_id:
                txn_id = "(unknown)"

            try:
                # 重複行（決済代行側の再送・多重送信を想定）は2回目以降を除外する
                if txn_id in seen_txn_ids:
                    issues.append({
                        "txn_id": txn_id,
                        "reason": "txn_id が重複しています（同一取引の重複行として除外）",
                    })
                    continue

                currency = (row.get("currency") or "").strip().upper()
                if currency != "JPY":
                    issues.append({
                        "txn_id": txn_id,
                        "reason": f"円建てではない通貨のため集計対象外: currency={currency!r}",
                    })
                    seen_txn_ids.add(txn_id)
                    continue

                amount_val, amount_err = _normalize_amount(row.get("amount"))
                if amount_err:
                    issues.append({"txn_id": txn_id, "reason": amount_err})
                    seen_txn_ids.add(txn_id)
                    continue

                month_key, date_err = _normalize_date(row.get("date"))
                if date_err:
                    issues.append({"txn_id": txn_id, "reason": date_err})
                    seen_txn_ids.add(txn_id)
                    continue

                seen_txn_ids.add(txn_id)

                if month_key not in summary:
                    summary[month_key] = {"count": 0, "gross": 0, "refunds": 0, "net": 0}

                bucket = summary[month_key]
                bucket["count"] += 1
                if amount_val >= 0:
                    bucket["gross"] += amount_val
                else:
                    bucket["refunds"] += -amount_val
                bucket["net"] = bucket["gross"] - bucket["refunds"]

            except Exception as exc:  # 想定外の行でも例外で落とさない
                issues.append({
                    "txn_id": txn_id,
                    "reason": f"想定外のエラーのため集計対象外: {exc!r}",
                })

    return dict(summary), issues


if __name__ == "__main__":
    import sys
    import json

    path = sys.argv[1] if len(sys.argv) > 1 else "transactions.csv"
    s, i = monthly_summary(path)
    print(json.dumps({"summary": s, "issues": i}, ensure_ascii=False, indent=2))
