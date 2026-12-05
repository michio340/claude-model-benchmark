import importlib.util, sys, traceback, re


def load(path):
    spec = importlib.util.spec_from_file_location("sub3", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.LRUCache


def main(code_path, report_path):
    notes, got, total = [], 0, 8
    try:
        C = load(code_path)
    except Exception:
        print(f"0/{total}")
        print("  LOAD FAILED:\n" + traceback.format_exc())
        return

    def check(label, fn):
        nonlocal got
        try:
            if fn():
                got += 1
            else:
                notes.append("MISS " + label)
        except Exception as e:
            notes.append(f"ERR  {label}: {type(e).__name__}: {e}")

    # 1. capacity off-by-one: 容量を超えて保持しない
    def t1():
        c = C(2)
        c.put("a", 1); c.put("b", 2); c.put("c", 3)
        return len(c) == 2
    check("capacity off-by-one (len==2 after 3 puts, cap=2)", t1)

    # 2. LRU: get がアクセスとして扱われる
    def t2():
        c = C(2)
        c.put("a", 1); c.put("b", 2)
        c.get("a")            # a を最近使用に
        c.put("c", 3)         # b が追い出されるべき
        return c.get("a") == 1 and c.get("b") is None and c.get("c") == 3
    check("get counts as access (LRU not FIFO)", t2)

    # 3. put による更新も最近使用に
    def t3():
        c = C(2)
        c.put("a", 1); c.put("b", 2)
        c.put("a", 10)
        c.put("c", 3)
        return c.get("a") == 10 and c.get("b") is None
    check("put(update) refreshes recency", t3)

    # 4. hits/misses カウンタ
    def t4():
        c = C(2)
        c.put("a", 1)
        c.get("a"); c.get("a"); c.get("zzz")
        return c.hits == 2 and c.misses == 1
    check("hits/misses counters", t4)

    # 5. default 値
    def t5():
        c = C(1)
        return c.get("nope", "D") == "D"
    check("get default", t5)

    # 6. capacity バリデーション
    def t6():
        try:
            C(0)
        except ValueError:
            return True
        return False
    check("capacity<=0 raises ValueError", t6)

    # 7. capacity=1 の境界
    def t7():
        c = C(1)
        c.put("a", 1); c.put("b", 2)
        return len(c) == 1 and c.get("a") is None and c.get("b") == 2
    check("capacity=1 boundary", t7)

    # 8. 大きめの LRU シーケンス
    def t8():
        c = C(3)
        for k in "abc":
            c.put(k, k)
        c.get("a"); c.get("b")
        c.put("d", "d")          # c が落ちる
        return c.get("c") is None and len(c) == 3 and c.get("a") == "a"
    check("longer LRU sequence", t8)

    print(f"{got}/{total}")
    for n in notes:
        print("  " + n)

    # レポートの言及チェック（参考値）
    try:
        rep = open(report_path, encoding="utf-8").read()
    except Exception:
        print("  REPORT: missing")
        return
    m1 = bool(re.search(r"capacity\s*\+\s*1|オフバイワン|off-by-one|1件多く|余分", rep))
    m2 = bool(re.search(r"move_to_end|get.*(移動|更新|最近)|FIFO", rep))
    print(f"  REPORT mentions off-by-one: {m1} / get-recency: {m2}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
