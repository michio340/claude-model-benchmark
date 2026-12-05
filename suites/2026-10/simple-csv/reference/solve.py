"""Reference solution, restored from the author's verification step (it produced the 10/10 check).
Usage: python3 solve.py <work_dir>   (work_dir must contain data/orders.csv; writes work_dir/output/)"""
import csv, json, os, re, sys

wd = sys.argv[1]
os.makedirs(os.path.join(wd, "output"), exist_ok=True)
rows = []
for r in csv.DictReader(open(os.path.join(wd, "data", "orders.csv"), encoding="utf-8")):
    a = r["amount"].replace("円", "").replace("¥", "").replace(",", "")
    if not a.isdigit() or r["status"] != "確定":
        continue
    y, m, d = map(int, re.findall(r"\d+", r["date"]))
    rows.append((int(r["id"]), "%04d-%02d-%02d" % (y, m, d), r["region"], int(a), r["status"]))
rows.sort()
w = csv.writer(open(os.path.join(wd, "output", "clean.csv"), "w", encoding="utf-8", newline=""))
w.writerow("id,date,region,amount,status".split(","))
w.writerows(rows)
s = {}
for r in rows:
    x = s.setdefault(r[2], {"total": 0, "count": 0})
    x["total"] += r[3]
    x["count"] += 1
json.dump(dict(sorted(s.items())), open(os.path.join(wd, "output", "summary.json"), "w"), ensure_ascii=False)
