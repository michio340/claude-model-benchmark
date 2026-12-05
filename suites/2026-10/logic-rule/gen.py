#!/usr/bin/env python3
import csv, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from grade import rule

D = os.path.dirname(os.path.abspath(__file__))  # restored copy: was a fixed absolute path
random.seed(7)


def branch(r):
    x1, x2, x3, x4 = r
    return (x3 % 2 == 0, x1 + x2 >= 10, x1 >= x2)


def sample(n):
    while True:
        rows = [tuple(random.randint(0, 9) for _ in range(4)) for _ in range(n)]
        if len(set(rows)) < n:
            continue
        bs = {}
        for r in rows:
            bs[branch(r)] = bs.get(branch(r), 0) + 1
        if len(bs) == 8 and min(bs.values()) >= 3:
            return rows


train = sample(40)
while True:
    test = sample(15) if False else [tuple(random.randint(0, 9) for _ in range(4)) for _ in range(15)]
    if len(set(test)) == 15 and not set(test) & set(train) and len({branch(r) for r in test}) >= 6:
        break

os.makedirs(D, exist_ok=True)
with open(os.path.join(D, "train.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["x1", "x2", "x3", "x4", "y"])
    for r in train:
        w.writerow(list(r) + [rule(*r)])
with open(os.path.join(D, "test.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["x1", "x2", "x3", "x4"])
    for r in test:
        w.writerow(r)
