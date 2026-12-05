import importlib.util, sys, traceback

VALID = [
    ("1h30m", 5400), ("2d", 172800), ("1w2d3h", 788400), ("-1h30m", -5400),
    ("1.5h", 5400), ("90s", 90), (" 1h  30m ", 5400), ("0s", 0),
    ("1w", 604800), ("1d1h1m1s", 90061), ("0.5s", 1), ("-0.5s", -1),
    ("2.5m", 150), ("1w2d3h4m5s", 788645), ("-2d", -172800), ("0.25h", 900),
    ("100s", 100), ("1.5s", 2), ("-1.5s", -2), ("3d12h", 302400),
]

INVALID = [
    "", "   ", "5", "1x", "30m1h", "1h1h", "-", "1h-30m", "h", "1hm",
    "1m1w", "abc", "1h 2h", "-", "s", "1.h",
]


def load(path):
    spec = importlib.util.spec_from_file_location("sub", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.parse_duration


def main(path):
    try:
        f = load(path)
    except Exception:
        print("0/%d" % (len(VALID) + len(INVALID)))
        print("  LOAD FAILED:\n" + traceback.format_exc())
        return
    got, notes = 0, []
    for s, want in VALID:
        try:
            r = f(s)
            if r == want and isinstance(r, int):
                got += 1
            else:
                notes.append(f"MISS {s!r}: got {r!r} want {want}")
        except Exception as e:
            notes.append(f"ERR  {s!r}: {type(e).__name__}: {e}")
    for s in INVALID:
        try:
            r = f(s)
            notes.append(f"MISS {s!r}: expected ValueError, got {r!r}")
        except ValueError:
            got += 1
        except Exception as e:
            notes.append(f"MISS {s!r}: expected ValueError, got {type(e).__name__}")
    print(f"{got}/{len(VALID) + len(INVALID)}")
    for n in notes:
        print("  " + n)


if __name__ == "__main__":
    main(sys.argv[1])
