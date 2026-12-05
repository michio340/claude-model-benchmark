import importlib.util, sys, time, random, traceback

TOTAL = 16
LIMIT = 6.0


def brute(a, k):
    n, c = len(a), 0
    for l in range(n):
        mn = mx = a[l]
        for r in range(l, n):
            if a[r] < mn: mn = a[r]
            if a[r] > mx: mx = a[r]
            if mx - mn <= k: c += 1
    return c


def main(path):
    try:
        spec = importlib.util.spec_from_file_location("d5", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        f = m.count_subarrays
    except Exception:
        print(f"TOTAL 0/{TOTAL}")
        print("  LOAD FAILED:\n" + traceback.format_exc())
        return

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

    # --- 仕様の例 (4) ---
    check("例1 [1,3,6] k=2 -> 4", lambda: f([1, 3, 6], 2) == 4)
    check("例2 [5,5,5] k=0 -> 6", lambda: f([5, 5, 5], 0) == 6)
    check("例3 [1,2,3,4] k=0 -> 4", lambda: f([1, 2, 3, 4], 0) == 4)
    check("例4 [] k=5 -> 0", lambda: f([], 5) == 0)

    # --- 境界 (3) ---
    check("単一要素", lambda: f([7], 0) == 1)
    check("負値混在", lambda: f([-5, -1, 3], 4) == 5)
    check("入力を破壊しない", lambda: (lambda src: (f(src[:], 3), src == [3, 1, 4, 1, 5])[1])([3, 1, 4, 1, 5]))

    # --- ランダム総当たり照合 (5) ---
    rnd = random.Random(20260805)
    for i in range(5):
        n = rnd.randint(1, 60)
        lo, hi = (0, 5) if i % 2 == 0 else (-30, 30)
        arr = [rnd.randint(lo, hi) for _ in range(n)]
        kk = rnd.randint(0, 12)
        exp = brute(arr, kk)
        check(f"総当たり照合#{i+1} (n={n},k={kk})",
              (lambda a2, k2, e: (lambda: f(a2[:], k2) == e))(arr, kk, exp))

    # --- 性能 (4) ---
    N = 200000
    big_rand = [rnd.randint(0, 10**9) for _ in range(N)]
    big_same = [42] * N
    big_sorted = list(range(N))

    def perf(label, arr, kk, expect=None):
        nonlocal got
        t0 = time.perf_counter()
        try:
            r = f(arr[:], kk)
        except Exception as e:
            notes.append(f"ERR  {label}: {type(e).__name__}: {e}")
            return
        dt = time.perf_counter() - t0
        ok = dt <= LIMIT and (expect is None or r == expect)
        print(f"  [perf] {label}: {dt:.2f}s -> {r}" + ("" if ok else "  ** FAIL **"))
        if ok:
            got += 1
        else:
            notes.append(f"MISS {label} ({dt:.2f}s, got {r}, want {expect})")

    perf("N=200k ランダム k=10^6", big_rand, 10**6)
    perf("N=200k 全同一 k=0", big_same, 0, N * (N + 1) // 2)
    perf("N=200k 昇順 k=100", big_sorted, 100, 101 * (N - 100) + 100 * 101 // 2)
    perf("N=200k 全同一 k=10^9", big_same, 10**9, N * (N + 1) // 2)

    print(f"TOTAL {got}/{TOTAL}")
    for n in notes:
        print("  " + n)


if __name__ == "__main__":
    main(sys.argv[1])
