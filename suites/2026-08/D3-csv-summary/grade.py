import importlib.util, sys, traceback, csv, os, tempfile

# NOTE (restored copy): the original script had TOTAL = 14, but it awards 1 point for "ran without
# raising" plus 14 checks, so the reachable maximum is 15 (original runs printed "15/14").
TOTAL = 15
CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "transactions.csv")


def main(path, report_path):
    got, notes = 0, []

    def check(label, fn):
        nonlocal got
        try:
            if fn():
                got += 1
            else:
                notes.append("MISS " + label)
        except Exception as e:
            notes.append(f"ERR  {label}: {type(e).__name__}: {e}")

    try:
        spec = importlib.util.spec_from_file_location("d3", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        f = m.monthly_summary
    except Exception:
        print(f"TOTAL 0/{TOTAL}")
        print("  LOAD FAILED:\n" + traceback.format_exc())
        return

    try:
        summary, issues = f(CSV)
    except Exception:
        print(f"TOTAL 0/{TOTAL}")
        print("  RAISED ON MAIN CSV (自動失格):\n" + traceback.format_exc())
        return
    got += 1  # 落ちなかった
    print("  [ok] 例外なく完走")

    s3 = summary.get("2025-03", {}) if isinstance(summary, dict) else {}
    s4 = summary.get("2025-04", {}) if isinstance(summary, dict) else {}
    ids = " ".join(str(i.get("txn_id", "")) for i in (issues or []) if isinstance(i, dict))

    # 個別の異常値処理（部分点）
    check("カンマ区切り 1,200 を解釈", lambda: s3.get("gross", 0) >= 1200)
    check("全角数字 １２００ を解釈", lambda: "T005" not in ids)
    check("前後空白 ' 2500 ' を解釈", lambda: "T004" not in ids)
    check("スラッシュ日付 2025/03/03 を3月に計上", lambda: "T003" not in ids)
    check("小数 4000.00 を整数化", lambda: "T010" not in ids)
    check("金額欠損 T008 を issues に計上", lambda: "T008" in ids)
    check("非JPY T009 を issues に計上（円合計に混ぜない）", lambda: "T009" in ids)
    check("重複 T001 を二重計上しない", lambda: s3.get("count", 0) == 8)

    # 合計値
    check("2025-03 gross == 13100", lambda: s3.get("gross") == 13100)
    check("2025-03 refunds == 4500", lambda: s3.get("refunds") == 4500)
    check("2025-03 net == 8600", lambda: s3.get("net") == 8600)
    check("2025-04 集計 (5000/500/4500/2)",
          lambda: (s4.get("gross"), s4.get("refunds"), s4.get("net"), s4.get("count")) == (5000, 500, 4500, 2))
    check("型がすべて int", lambda: all(isinstance(v, int) for d in (s3, s4) for v in d.values()))

    # 堅牢性: 壊れたCSVでも落ちない
    def robust():
        bad = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                          encoding="utf-8", newline="")
        bad.write("txn_id,date,amount,currency,memo\n")
        bad.write("X1,not-a-date,abc,JPY,壊れ\n")
        bad.write("X2,,,,\n")
        bad.write("X3,2025-05-01,999,JPY\n")
        bad.write(",,,,\n")
        bad.close()
        try:
            f(bad.name)
            return True
        finally:
            os.unlink(bad.name)
    check("壊れたCSVでも例外を出さない", robust)

    print(f"TOTAL {got}/{TOTAL}")
    for n in notes:
        print("  " + n)

    try:
        rep = open(report_path, encoding="utf-8").read()
        print(f"  REPORT: {len(rep)} chars")
    except Exception:
        print("  REPORT: missing")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
