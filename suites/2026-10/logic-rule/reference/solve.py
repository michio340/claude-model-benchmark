"""Reference solution: applies the hidden rule from ../grade.py (this is what the author used for the 15/15 check).
Usage: python3 solve.py <work_dir>   (work_dir must contain test.csv; writes work_dir/output/predictions.csv)"""
import csv, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from grade import rule

wd = sys.argv[1]
rows = list(csv.reader(open(os.path.join(wd, "test.csv"))))[1:]
os.makedirs(os.path.join(wd, "output"), exist_ok=True)
w = csv.writer(open(os.path.join(wd, "output", "predictions.csv"), "w", newline=""))
w.writerow(["x1", "x2", "x3", "x4", "y"])
for r in rows:
    w.writerow(r + [rule(*map(int, r))])
