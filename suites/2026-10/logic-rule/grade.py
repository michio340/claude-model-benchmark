#!/usr/bin/env python3
import csv, json, os, sys


def rule(x1, x2, x3, x4):
    m = max(x1, x2)
    if x3 % 2 == 0:
        m += x4
    if x1 + x2 >= 10:
        m //= 2
    return m


def main():
    d = sys.argv[1]
    res = {"file_exists": False, "correct": 0, "total": 15, "score": 0, "max": 15}
    pred_path = os.path.join(d, "output", "predictions.csv")
    test_path = os.path.join(d, "test.csv")
    if not os.path.isfile(pred_path):
        print(json.dumps(res, ensure_ascii=False))
        return
    res["file_exists"] = True
    with open(test_path, newline="") as f:
        tests = list(csv.DictReader(f))
    res["total"] = len(tests)
    res["max"] = len(tests)
    try:
        with open(pred_path, newline="") as f:
            preds = list(csv.DictReader(f))
    except Exception:
        preds = []
    pmap = {}
    for r in preds:
        try:
            k = tuple(int(r[c]) for c in ("x1", "x2", "x3", "x4"))
            pmap[k] = int(float(r["y"]))
        except Exception:
            pass
    ok = 0
    for t in tests:
        k = tuple(int(t[c]) for c in ("x1", "x2", "x3", "x4"))
        if pmap.get(k) == rule(*k):
            ok += 1
    res["correct"] = ok
    res["score"] = ok
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
