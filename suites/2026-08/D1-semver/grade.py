import importlib.util, sys, traceback

# (version, range, expected)  グループ別に集計して弱点を可視化
GROUPS = {
    "basic": [
        ("1.2.3", "1.2.3", True), ("1.2.4", "1.2.3", False),
        ("1.2.3", "=1.2.3", True), ("1.2.4", ">1.2.3", True),
        ("1.2.3", ">1.2.3", False), ("1.2.3", ">=1.2.3", True),
        ("1.2.2", "<1.2.3", True), ("1.2.3", "<=1.2.3", True),
    ],
    "caret": [
        ("1.2.3", "^1.2.0", True), ("1.3.0", "^1.2.0", True),
        ("2.0.0", "^1.2.0", False), ("1.1.9", "^1.2.0", False),
        ("0.2.5", "^0.2.3", True), ("0.3.0", "^0.2.3", False),
        ("0.2.2", "^0.2.3", False),
        ("0.0.3", "^0.0.3", True), ("0.0.4", "^0.0.3", False),
    ],
    "tilde": [
        ("1.2.9", "~1.2.3", True), ("1.3.0", "~1.2.3", False),
        ("1.2.2", "~1.2.3", False),
        ("1.2.0", "~1.2", True), ("1.2.9", "~1.2", True), ("1.3.0", "~1.2", False),
        ("1.5.0", "~1", True), ("2.0.0", "~1", False), ("1.0.0", "~1", True),
    ],
    "and_or": [
        ("1.5.0", ">=1.0.0 <2.0.0", True), ("2.0.0", ">=1.0.0 <2.0.0", False),
        ("0.9.0", ">=1.0.0 <2.0.0", False),
        ("1.5.0", "<1.0.0 || >=1.5.0", True), ("1.2.0", "<1.0.0 || >=1.5.0", False),
        ("0.5.0", "<1.0.0 || >=1.5.0", True),
        ("1.5.0", "  >=1.0.0   <2.0.0  ", True),
        ("1.5.0", "^1.0.0 || ^2.0.0", True), ("2.5.0", "^1.0.0 || ^2.0.0", True),
        ("3.0.0", "^1.0.0 || ^2.0.0", False),
    ],
    "build": [
        ("1.2.3+build.1", "1.2.3", True),
        ("1.2.3+abc", ">=1.2.3 <2.0.0", True),
        ("1.2.3+x", "=1.2.3+y", True),
    ],
    "prerelease_gate": [
        ("1.2.3-alpha.1", ">=1.0.0 <2.0.0", False),
        ("1.2.3-alpha.1", "^1.0.0", False),
        ("1.2.3-alpha.1", ">=1.2.3-alpha.0 <2.0.0", True),
        ("1.2.4-alpha", ">=1.2.3-alpha <2.0.0", False),
        ("1.2.3-alpha", "1.2.3-alpha", True),
        ("1.2.3", ">=1.2.3-alpha <2.0.0", True),
        ("1.2.3-rc.1", "^1.2.3-rc.0", True),
    ],
    "prerelease_order": [
        ("1.2.3-beta.11", ">=1.2.3-beta.2 <1.2.3", True),
        ("1.2.3-beta.2", ">=1.2.3-beta.11 <1.2.3", False),
        ("1.2.3-alpha.beta", ">=1.2.3-alpha.1 <1.2.3", True),
        ("1.2.3-alpha.1", ">=1.2.3-alpha.beta <1.2.3", False),
        ("1.2.3-alpha", ">=1.2.3-alpha.1 <1.2.3", False),
        ("1.2.3-alpha.1", ">=1.2.3-alpha <1.2.3", True),
        ("1.2.3-beta", ">=1.2.3-alpha <1.2.3", True),
        ("1.2.3-rc.1", ">=1.2.3-beta.11 <1.2.3", True),
    ],
}


def main(path):
    try:
        spec = importlib.util.spec_from_file_location("d1", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        f = m.satisfies
    except Exception:
        total = sum(len(v) for v in GROUPS.values())
        print(f"TOTAL 0/{total}")
        print("  LOAD FAILED:\n" + traceback.format_exc())
        return

    tot_got = tot_all = 0
    notes = []
    for g, cases in GROUPS.items():
        got = 0
        for v, r, want in cases:
            try:
                res = f(v, r)
                if bool(res) == want:
                    got += 1
                else:
                    notes.append(f"[{g}] {v!r} vs {r!r}: got {res!r} want {want}")
            except Exception as e:
                notes.append(f"[{g}] {v!r} vs {r!r}: {type(e).__name__}: {e}")
        print(f"  {g:20s} {got}/{len(cases)}")
        tot_got += got
        tot_all += len(cases)
    print(f"TOTAL {tot_got}/{tot_all}")
    for n in notes[:25]:
        print("    " + n)


if __name__ == "__main__":
    main(sys.argv[1])
