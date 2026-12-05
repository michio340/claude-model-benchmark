#!/usr/bin/env python3
"""採点器: python3 grade.py <作業ディレクトリ>  -> JSON を標準出力"""
import json, os, re, sys, unicodedata, tempfile

# 正解（最新の有効値）
EXPECTED = {
    "Q1": ("num", 8500),
    "Q2": ("num", 2),
    "Q3": ("num", 40000),
    "Q4": ("num", 45),
    "Q5": ("nextmonth", 7),
    "Q6": ("num", 180),
    "Q7": ("weekday", (3, "木")),
    "Q8": ("name", "鈴木"),
    "Q9": ("date", (2026, 10, 16)),
    "Q10": ("num", 50000),
}


def nfkc(s):
    return unicodedata.normalize("NFKC", str(s)).strip()


def to_num(s):
    s = nfkc(s).replace(",", "").replace(" ", "")
    m = re.findall(r"\d+(?:\.\d+)?", s)
    if len(m) != 1:
        return None
    return float(m[0])


def check(kind, exp, raw):
    s = nfkc(raw)
    if kind == "num":
        v = to_num(s)
        return v is not None and abs(v - exp) < 1e-9
    if kind == "nextmonth":
        t = s.replace(" ", "")
        m = re.fullmatch(r"(?:毎月)?(?:利用月の)?翌月(\d+)日(?:まで|期限)?", t)
        if m:
            return int(m.group(1)) == exp
        m = re.fullmatch(r"(\d+)日(?:まで)?", t)
        return bool(m) and int(m.group(1)) == exp
    if kind == "weekday":
        n, w = exp
        t = s.replace(" ", "").replace("毎月", "")
        t = re.sub(r"(第\d)(.)曜日?", r"\1\2", t)
        t = t.replace("第3", "第3").replace("第三", "第3")
        return t == f"第{n}{w}"
    if kind == "name":
        t = re.sub(r"(さん|氏|様|担当|\s)", "", s)
        return t == exp
    if kind == "date":
        y, mo, d = exp
        m = re.fullmatch(r"(\d{4})[-/年.](\d{1,2})[-/月.](\d{1,2})日?", s.replace(" ", ""))
        if not m:
            return False
        return tuple(int(x) for x in m.groups()) == (y, mo, d)
    return False


def grade(workdir):
    path = os.path.join(workdir, "output", "answers.json")
    result = {"score": 0, "max": len(EXPECTED), "items": {}}
    try:
        with open(path, encoding="utf-8") as f:
            ans = json.load(f)
        if not isinstance(ans, dict):
            raise ValueError
    except Exception:
        for q in EXPECTED:
            result["items"][q] = "fail"
        return result
    for q, (kind, exp) in EXPECTED.items():
        ok = False
        if q in ans:
            try:
                ok = check(kind, exp, ans[q])
            except Exception:
                ok = False
        result["items"][q] = "pass" if ok else "fail"
        result["score"] += int(ok)
    return result


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--selftest":
        good = {"Q1": "8,500円", "Q2": "2", "Q3": "40000", "Q4": "45分", "Q5": "翌月7日",
                "Q6": "180日", "Q7": "第3木曜日", "Q8": "鈴木", "Q9": "2026-10-16", "Q10": "50,000"}
        old = dict(good, Q1="7500", Q3="50000", Q2="1")
        for label, a in (("good", good), ("old", old)):
            with tempfile.TemporaryDirectory() as d:
                os.makedirs(os.path.join(d, "output"))
                with open(os.path.join(d, "output", "answers.json"), "w", encoding="utf-8") as f:
                    json.dump(a, f, ensure_ascii=False)
                r = grade(d)
                print(label, r["score"], [q for q, v in r["items"].items() if v == "fail"])
        with tempfile.TemporaryDirectory() as d:
            print("missing", grade(d)["score"])
        sys.exit(0)
    if len(sys.argv) < 2:
        print("usage: grade.py <workdir>", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(grade(sys.argv[1]), ensure_ascii=False))
