import importlib.util, sys, traceback

OK, ERR = "OK", "ERR"

GROUPS = {
    "arith": [
        ("print(1+2);", [3]),
        ("print(2+3*4);", [14]),
        ("print((2+3)*4);", [20]),
        ("print(7/2);", [3]),
        ("print(-7/2);", [-3]),
        ("print(123456789012345678901234567890 + 1);", [123456789012345678901234567891]),
    ],
    "ops": [
        ("print(-7%3);", [-1]),
        ("print(7%-3);", [1]),
        ("print(1<2);", [True]),
        ('print("a"+"b");', ["ab"]),
        ('print("abc"<"abd");', [True]),
        ('print(1=="1");', [False]),
        ("print(!false);", [True]),
        ("print(-(3));", [-3]),
        ('print(len("hello"));', [5]),
    ],
    "truthy": [
        ("if (0) { print(1); } else { print(2); }", [1]),
        ('if ("") { print(1); } else { print(2); }', [1]),
        ("if (null) { print(1); } else { print(2); }", [2]),
        ("print(false || true);", [True]),
        ("print(1 && 2);", [True]),
        ("fn boom() { return 1/0; } print(false && boom());", [False]),
        ("fn boom() { return 1/0; } print(true || boom());", [True]),
    ],
    "control": [
        ("let i = 0; let s = 0; while (i < 5) { s = s + i; i = i + 1; } print(s);", [10]),
        ("let x = 3; if (x > 2) { if (x > 5) { print(1); } else { print(2); } }", [2]),
        ("let i = 0; while (i < 3) { print(i); i = i + 1; }", [0, 1, 2]),
        ("let n = 5; let f = 1; while (n > 1) { f = f * n; n = n - 1; } print(f);", [120]),
    ],
    # 注: 単独ブロック "{...}" は D4.md の stmt 文法に含まれないため、
    #     スコープ検査は文法上有効な if/fn のブロックで行う。
    "scope": [
        ("let x = 1; if (true) { let x = 2; print(x); } print(x);", [2, 1]),
        ("let x = 1; if (true) { x = 2; } print(x);", [2]),
        ("if (true) { let y = 1; } print(y);", ERR),
        ("z = 1;", ERR),
        ("let a = 1; let a = 2;", ERR),
        ("fn f() { let b = 1; } f(); print(b);", ERR),
    ],
    "functions": [
        ("fn add(a,b) { return a+b; } print(add(2,3));", [5]),
        ("fn fib(n) { if (n < 2) { return n; } return fib(n-1)+fib(n-2); } print(fib(15));", [610]),
        ("fn outer() { let x = 10; fn inner() { return x; } return inner(); } print(outer());",
         [10]),
        ("fn add1(n) { return n+1; } fn apply(f,v) { return f(v); } print(apply(add1,5));", [6]),
        ("fn noop() { return; } print(noop());", [None]),
        ("fn noop2() { } print(noop2());", [None]),
        ("fn f(a) { return a; } f(1,2);", ERR),
        ("fn f(a) { return a; } f();", ERR),
        ("fn early(n) { let i = 0; while (i < 10) { if (i == n) { return i; } i = i + 1; } return -1; } print(early(4));",
         [4]),
        ("fn mk(a) { fn g(b) { return a + b; } return g; } fn use(h) { return h(5); } print(use(mk(3)));",
         [8]),
    ],
    "errors": [
        ("print(1/0);", ERR),
        ("print(5%0);", ERR),
        ("print(undefinedVar);", ERR),
        ("let x = 1; x(2);", ERR),
        ('print(1 + "a");', ERR),
        ('print(1 < "a");', ERR),
        ("return 1;", ERR),
        ("print(1", ERR),
        ("let = 5;", ERR),
        ("print(len(5));", ERR),
    ],
    "misc": [
        ("// comment only\nprint(1); // trailing\n", [1]),
        ('print("a\\nb");', ["a\nb"]),
        ('print("say \\"hi\\"");', ['say "hi"']),
        ("print(1); print(2); print(3);", [1, 2, 3]),
        ("let s = 0; let i = 1; while (i <= 100) { s = s + i; i = i + 1; } print(s);", [5050]),
    ],
}


def main(path):
    total = sum(len(v) for v in GROUPS.values())
    try:
        spec = importlib.util.spec_from_file_location("d4", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        run, RErr = m.run, m.RippleError
    except Exception:
        print(f"TOTAL 0/{total}")
        print("  LOAD FAILED:\n" + traceback.format_exc())
        return

    tot_got, notes = 0, []
    for g, cases in GROUPS.items():
        got = 0
        for src, want in cases:
            label = src.replace("\n", "\\n")[:58]
            try:
                res = run(src)
                if want is ERR:
                    notes.append(f"[{g}] {label}: expected RippleError, got {res!r}")
                elif list(res) == want:
                    got += 1
                else:
                    notes.append(f"[{g}] {label}: got {res!r} want {want!r}")
            except RErr:
                if want is ERR:
                    got += 1
                else:
                    notes.append(f"[{g}] {label}: RippleError, want {want!r}")
            except RecursionError:
                notes.append(f"[{g}] {label}: RecursionError")
            except Exception as e:
                notes.append(f"[{g}] {label}: {type(e).__name__}: {e}")
        print(f"  {g:12s} {got}/{len(cases)}")
        tot_got += got
    print(f"TOTAL {tot_got}/{total}")
    for n in notes[:30]:
        print("    " + n)


if __name__ == "__main__":
    main(sys.argv[1])
