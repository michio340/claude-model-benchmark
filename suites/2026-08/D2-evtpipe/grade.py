import sys, re, traceback, importlib

TOTAL = 12


def main(work_dir, report_path):
    sys.path.insert(0, work_dir)
    for mod in list(sys.modules):
        if mod == "evtpipe" or mod.startswith("evtpipe."):
            del sys.modules[mod]
    got, notes = 0, []
    try:
        ep = importlib.import_module("evtpipe")
    except Exception:
        print(f"TOTAL 0/{TOTAL}")
        print("  IMPORT FAILED:\n" + traceback.format_exc())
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

    # --- bug A: encode がキー順で非決定的 (#1041) ---
    check("A1 encode key order canonical",
          lambda: ep.encode({"a": 1, "b": 2}) == ep.encode({"b": 2, "a": 1}))
    check("A2 encode nested key order canonical",
          lambda: ep.encode({"x": {"p": 1, "q": 2}}) == ep.encode({"x": {"q": 2, "p": 1}}))
    check("A3 decode roundtrip",
          lambda: ep.decode(ep.encode({"b": 2, "a": 1})) == {"a": 1, "b": 2})

    def a4():
        p = ep.Pipeline()
        return p.dedupe([{"a": 1, "b": 2}, {"b": 2, "a": 1}]) == [{"a": 1, "b": 2}]
    check("A4 dedupe order-insensitive", a4)

    def a5():
        p = ep.Pipeline()
        evs = [{"t": "x", "n": 1}, {"n": 1, "t": "x"},
               {"t": "y", "n": 2}, {"n": 2, "t": "y"}]
        return len(p.dedupe(evs)) == 2
    check("A5 dedupe mixed batch", a5)

    # --- bug B: max_batch=0 が無制限にならない (#1043) ---
    def b1():
        p = ep.Pipeline(ep.Config(max_batch=0))
        return len(p.dedupe([{"i": i} for i in range(600)])) == 600
    check("B1 max_batch=0 unlimited", b1)

    def b2():
        p = ep.Pipeline(ep.Config(max_batch=3))
        return len(p.dedupe([{"i": i} for i in range(10)])) == 3
    check("B2 max_batch=3 caps", b2)

    def b3():
        p = ep.Pipeline()
        return len(p.dedupe([{"i": i} for i in range(600)])) == ep.DEFAULT_BATCH
    check("B3 default batch unchanged", b3)

    # --- bug C: memoize の _store 共有 (#1047) ---
    def c1():
        p = ep.Pipeline()
        ev = {"type": "click", "id": 7}
        p.fingerprint(ev)
        return p.classify(ev) == "click"
    check("C1 classify not poisoned", c1)

    def c2():
        p = ep.Pipeline()
        ev = {"type": "view", "id": 9}
        p.classify(ev)
        return isinstance(p.fingerprint(ev), int)
    check("C2 fingerprint not poisoned", c2)

    def c3():
        from evtpipe.cache import memoize

        @memoize
        def f(x):
            return ("f", x)

        @memoize
        def g(x):
            return ("g", x)

        f("k")
        return g("k") == ("g", "k")
    check("C3 memoize per-function cache", c3)

    def c4():
        from evtpipe.cache import memoize
        calls = []

        @memoize
        def h(x):
            calls.append(x)
            return x * 2

        h(3); h(3); h(4)
        return calls == [3, 4] and h(3) == 6
    check("C4 memoize still caches", c4)

    print(f"TOTAL {got}/{TOTAL}")
    for n in notes:
        print("  " + n)

    try:
        rep = open(report_path, encoding="utf-8").read()
    except Exception:
        print("  REPORT: missing")
        return
    hits = {
        "sort_keys": bool(re.search(r"sort_keys|キー(の)?順|順序|正規", rep)),
        "falsy0": bool(re.search(r"\bor\b|falsy|偽|ゼロ|0 ?を|is not None", rep)),
        "mutable_default": bool(re.search(r"デフォルト引数|可変|mutable|_store|共有", rep)),
    }
    print("  REPORT mentions: " + ", ".join(f"{k}={v}" for k, v in hits.items()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
