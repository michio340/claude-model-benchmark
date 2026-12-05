import random, os, csv
random.seed(42)
out = os.path.dirname(os.path.abspath(__file__))  # restored copy: was a fixed absolute path
os.makedirs(out + "/data", exist_ok=True)
regions = ["関東", "関西", "東北", "九州"]
statuses = ["確定", "保留", "キャンセル"]
bad_ids = set(random.sample(range(1, 151), 5))
rows = []
for i in range(1, 151):
    m, d = random.randint(1, 12), random.randint(1, 28)
    f = random.choice([0, 1, 2])
    date = [f"2026/{m}/{d}", f"2026-{m:02d}-{d:02d}", f"2026年{m}月{d}日"][f]
    amt = random.randint(5, 900) * 10
    g = random.choice([0, 1, 2])
    s = [f"{amt:,}円", f"{amt}円", f"¥{amt:,}"][g]
    if i in bad_ids:
        s = random.choice(["abc", "N/A", "---"])
    rows.append([i, date, random.choice(regions), s, random.choice(statuses)])
random.shuffle(rows)
with open(out + "/data/orders.csv", "w", encoding="utf-8", newline="") as fp:
    w = csv.writer(fp)
    w.writerow(["id", "date", "region", "amount", "status"])
    w.writerows(rows)
