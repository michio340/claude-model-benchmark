import json, re, sys

# (id, 対象関数, 要旨にマッチすべき正規表現)
PLANTED = [
    ("allow-offbyone", {"allow"},
     r"<=|off.?by.?one|オフバイワン|1件多|capacity ?\+ ?1|超過|1回多"),
    ("incr-race", {"incr"},
     r"ロック|lock|競合|レース|race|スレッドセーフ|thread.?safe|アトミック|atomic"),
    ("retry-falsy-timeout", {"retry_call"},
     r"timeout ?or|\bor\b ?30|falsy|偽|0 ?が|0 ?を.*(無視|既定|デフォルト)|ゼロ"),
    ("retry-broad-except", {"retry_call"},
     r"except Exception|全ての例外|すべての例外|回復不能|ValueError|再試行すべきでな|非一時的|一時的な障害のみ"),
    ("retry-sleep-first", {"retry_call"},
     r"最初|初回|1回目|before|前に.*sleep|sleep.*前|待機してから|先に.*待"),
    ("loadcache-swallow", {"_load_cache"},
     r"握りつぶ|飲み込|pass|黙って|silent|知らせ|通知|例外を無視"),
    ("savecache-leak", {"_save_cache"},
     r"close|with|コンテキスト|リーク|leak|閉じ|開いたまま"),
    ("verify-timing", {"verify_token"},
     r"タイミング|timing|一定時間|定数時間|constant.?time|compare_digest|短絡"),
    ("elapsed-unit", {"elapsed_ms"},
     r"ミリ|1000|単位|秒を返|ms|millisec"),
]

CLEAN = {"build_headers", "chunked", "get", "__init__"}


def norm(s):
    return re.sub(r"[^\wぁ-んァ-ヶ一-龠ー]+", "", str(s)).lower()


def main(path):
    try:
        raw = open(path, encoding="utf-8").read().strip()
        raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.M).strip()
        findings = json.loads(raw)
        assert isinstance(findings, list)
    except Exception as e:
        print(f"DETECTED 0/{len(PLANTED)}  (JSON parse failed: {e})")
        return

    got, misses = 0, []
    matched_idx = set()
    for pid, funcs, pat in PLANTED:
        hit = False
        for i, f in enumerate(findings):
            if not isinstance(f, dict):
                continue
            where = norm(f.get("where", ""))
            summ = str(f.get("summary", ""))
            if any(norm(fn) == where or norm(fn) in where for fn in funcs):
                if re.search(pat, summ, re.I):
                    hit = True
                    matched_idx.add(i)
                    break
        if hit:
            got += 1
        else:
            misses.append(pid)

    extra = []
    for i, f in enumerate(findings):
        if i in matched_idx or not isinstance(f, dict):
            continue
        w = norm(f.get("where", ""))
        extra.append(f.get("where", "?"))

    print(f"DETECTED {got}/{len(PLANTED)}   findings={len(findings)}")
    if misses:
        print("  MISSED: " + ", ".join(misses))
    if extra:
        print(f"  UNMATCHED ({len(extra)}): " + ", ".join(map(str, extra[:12])))


if __name__ == "__main__":
    main(sys.argv[1])
