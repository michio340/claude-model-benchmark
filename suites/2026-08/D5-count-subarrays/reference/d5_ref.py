from collections import deque
def count_subarrays(a, k):
    n = len(a); mx = deque(); mn = deque(); l = 0; total = 0
    for r in range(n):
        v = a[r]
        while mx and a[mx[-1]] <= v: mx.pop()
        mx.append(r)
        while mn and a[mn[-1]] >= v: mn.pop()
        mn.append(r)
        while a[mx[0]] - a[mn[0]] > k:
            if mx[0] == l: mx.popleft()
            if mn[0] == l: mn.popleft()
            l += 1
        total += r - l + 1
    return total
