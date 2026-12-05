import sys, os, re, csv, json

wd = sys.argv[1]
# Restored copy: the original script read the pristine input from a fixed absolute path
# (SRC_FALLBACK) and fell back to the work dir. Here the pristine input is data/orders.csv next to this file.
HIDDEN_SRC = os.path.join(wd, "data", "orders.csv")
SRC_FALLBACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "orders.csv")


def norm_amount(s):
    s = s.strip()
    m = re.fullmatch(r"(?:¥)?(\d{1,3}(?:,\d{3})+|\d+)(?:円)?", s)
    if not m or not re.search(r"[¥円]", s) and not re.fullmatch(r"\d+", s):
        return None
    return int(m.group(1).replace(",", ""))


def norm_date(s):
    m = re.fullmatch(r"(\d{4})[/-](\d{1,2})[/-](\d{1,2})", s.strip()) or \
        re.fullmatch(r"(\d{4})年(\d{1,2})月(\d{1,2})日", s.strip())
    return "%04d-%02d-%02d" % tuple(int(x) for x in m.groups())


def expected():
    p = SRC_FALLBACK if os.path.exists(SRC_FALLBACK) else HIDDEN_SRC
    rows = []
    with open(p, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            a = norm_amount(r["amount"])
            if a is None:
                continue
            rows.append({"id": int(r["id"]), "date": norm_date(r["date"]), "region": r["region"],
                         "amount": a, "status": r["status"]})
    allrows = rows
    conf = sorted([r for r in rows if r["status"] == "確定"], key=lambda r: r["id"])
    summ = {}
    for r in conf:
        d = summ.setdefault(r["region"], {"total": 0, "count": 0})
        d["total"] += r["amount"]
        d["count"] += 1
    return allrows, conf, dict(sorted(summ.items()))


def load_summary():
    with open(os.path.join(wd, "output", "summary.json"), encoding="utf-8") as f:
        return json.load(f)


def load_clean():
    with open(os.path.join(wd, "output", "clean.csv"), encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


_, conf, exp_sum = expected()
bad_ids = set()
with open(SRC_FALLBACK, encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        if norm_amount(r["amount"]) is None:
            bad_ids.add(r["id"])

results = {}


def check(name, fn):
    try:
        results[name] = bool(fn())
    except Exception:
        results[name] = False


check("summary_exists_valid", lambda: isinstance(load_summary(), dict))
check("summary_region_keys", lambda: set(load_summary().keys()) == set(exp_sum.keys()))
check("summary_key_sorted", lambda: list(load_summary().keys()) == sorted(exp_sum.keys()))
check("summary_total_count", lambda: load_summary() == exp_sum and all(
    isinstance(v["total"], int) and isinstance(v["count"], int) for v in load_summary().values()))
check("clean_header", lambda: load_clean()[0] == ["id", "date", "region", "amount", "status"])
check("clean_row_count", lambda: len(load_clean()) - 1 == len(conf))
check("clean_date_format", lambda: all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", r[1]) for r in load_clean()[1:]) and len(load_clean()) > 1)
check("clean_sorted_by_id", lambda: (lambda ids: ids == sorted(ids) and len(ids) > 0)([int(r[0]) for r in load_clean()[1:]]))
check("clean_content_match", lambda: load_clean()[1:] == [[str(r["id"]), r["date"], r["region"], str(r["amount"]), r["status"]] for r in conf])
check("invalid_excluded_and_confirmed_only",
      lambda: len(load_clean()) > 1 and all(r[0] not in bad_ids and r[4] == "確定" and re.fullmatch(r"\d+", r[3]) for r in load_clean()[1:]))

score = sum(results.values())
print(json.dumps({"items": results, "score": score, "max": len(results)}, ensure_ascii=False, indent=2))
