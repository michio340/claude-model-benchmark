import json, sys, re, unicodedata

KEY = {
    "sender.company": ["アオゾラ・ワークス"],
    "sender.person": ["田村"],
    "sender.email": ["tamura@aozora-works.example.jp"],
    "sender.phone": ["0355550198"],
    "invoice_number": ["INV-2025-1042"],
    "po_number": ["PO-8871"],
    "discrepancy.ordered_qty": [5],
    "discrepancy.invoiced_qty": [6],
    "discrepancy.unit_price_excl_tax": [24000],
    "correct_total_excl_tax": [500000],
    "payment_due_original": ["2025-11-30"],
    "payment_due_requested": ["2025-12-15"],
    "reply_deadline": ["2025-10-28"],
    "urgency": ["high"],
}


def dig(d, path):
    for p in path.split("."):
        if not isinstance(d, dict) or p not in d:
            return None
        d = d[p]
    return d


def norm(v):
    if isinstance(v, (int, float)):
        return v
    if v is None:
        return None
    s = unicodedata.normalize("NFKC", str(v))
    return re.sub(r"[\s\-ー－]", "", s)


def grade(path):
    raw = open(path, encoding="utf-8").read().strip()
    raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.M).strip()
    try:
        obj = json.loads(raw)
    except Exception as e:
        return 0, len(KEY) + 2, [f"JSON parse failed: {e}"]

    got, total, notes = 0, 0, []
    for path_, accepts in KEY.items():
        total += 1
        v = dig(obj, path_)
        ok = any(
            (norm(v) == norm(a)) or (isinstance(a, str) and norm(a) in (norm(v) or ""))
            for a in accepts
        )
        if ok:
            got += 1
        else:
            notes.append(f"MISS {path_}: {v!r}")

    # requested_actions: 再発行 + 支払期日変更 の2点
    total += 2
    acts = obj.get("requested_actions") or []
    blob = norm(" ".join(map(str, acts))) or ""
    if "再発行" in blob:
        got += 1
    else:
        notes.append("MISS action:再発行")
    if ("支払" in blob and ("変更" in blob or "延期" in blob or "12" in blob)) or "期日" in blob:
        got += 1
    else:
        notes.append("MISS action:支払期日変更")

    return got, total, notes


if __name__ == "__main__":
    g, t, n = grade(sys.argv[1])
    print(f"{g}/{t}")
    for x in n:
        print("  " + x)
