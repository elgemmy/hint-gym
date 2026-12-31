#!/usr/bin/env python3
"""Twenty-four harder repairs, where the plan itself is wrong and not one line. Writes data/hard_*.json after checking them.

Every reference is compared with an independent brute force on small inputs. One large input rules out slow programs.
"""
import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from backends import Local, run_inputs
from hard_cases_more import ROOT_CAUSES, register

C = {}


def add(name, title, text, limits, sample, reference, brute, learner, small, large):
    C[name] = dict(title=title, text=text.strip(), limits=limits, sample=sample, reference=reference.strip(), brute=brute.strip(),
                   learner=learner.strip(), small=small, large=large)


def line(*values):
    return " ".join(map(str, values)) + "\n"


def spans(rng, n, k, top):
    rows = [sorted(rng.sample(range(top + 1), 2)) for _ in range(n)]
    return line(n, k) + "".join(line(*row) for row in rows)


add("projector_rooms", "Projector Rooms", """
A school has K identical rooms and N film requests. Request i wants a room from time a_i to time b_i.
A room shows one film at a time. A film may start at the moment another one in the same room ends.
Print the largest number of requests that can be accepted.
Input: N and K, then N lines with a_i and b_i.""", "1 <= N <= 100000, 1 <= K <= N, 0 <= a_i < b_i <= 10^9", "3 1\n0 5\n5 6\n1 7\n", """
import sys
from bisect import bisect_right, insort
def main():
    d = list(map(int, sys.stdin.read().split())); n, k = d[0], d[1]
    films = sorted((d[i + 1], d[i]) for i in range(2, 2 + 2 * n, 2))
    free = [0] * k; count = 0
    for end, start in films:
        i = bisect_right(free, start)
        if i:
            free.pop(i - 1); insort(free, end); count += 1
    print(count)
main()""", """
n, k = map(int, input().split())
f = [tuple(map(int, input().split())) for _ in range(n)]
best = 0
for m in range(1 << n):
    s = [f[i] for i in range(n) if m >> i & 1]
    if all(sum(a <= t < b for a, b in s) <= k for t, _ in s): best = max(best, len(s))
print(best)""", """
import sys, heapq
def main():
    d = list(map(int, sys.stdin.read().split())); n, k = d[0], d[1]
    films = sorted((d[i + 1], d[i]) for i in range(2, 2 + 2 * n, 2))
    free = [0] * k
    count = 0
    for end, start in films:
        if free[0] <= start:
            heapq.heapreplace(free, end)
            count += 1
    print(count)
main()""", lambda r: spans(r, r.randint(3, 9), r.randint(2, 3), 12), lambda r: spans(r, 20000, 50, 10**9))

add("market_stalls", "Market Stalls on a Ring", """
N plots form a ring, so plot N is next to plot 1. Plot i earns p_i.
Rent out exactly K plots so that no two rented plots are next to each other.
Print the largest total.
Input: N and K, then N integers p_i.""", "3 <= N <= 100000, 1 <= K <= N/2, 1 <= p_i <= 10^9", "4 2\n9 1 2 3\n", """
import sys, heapq
def main():
    d = list(map(int, sys.stdin.read().split())); n, k = d[0], d[1]; a = d[2:]
    L = [(i - 1) % n for i in range(n)]; R = [(i + 1) % n for i in range(n)]
    dead = [False] * n; h = [(-v, i) for i, v in enumerate(a)]; heapq.heapify(h); total = 0
    while k:
        v, i = heapq.heappop(h)
        if dead[i] or -v != a[i]: continue
        total -= v; k -= 1
        l, r = L[i], R[i]
        a[i] = a[l] + a[r] - a[i]
        dead[l] = dead[r] = True
        L[i], R[i] = L[l], R[r]; R[L[i]] = i; L[R[i]] = i
        heapq.heappush(h, (-a[i], i))
    print(total)
main()""", """
from itertools import combinations
n, k = map(int, input().split()); a = list(map(int, input().split()))
print(max(sum(a[i] for i in c) for c in combinations(range(n), k) if all((i + 1) % n not in c for i in c)))""", """
import sys
def main():
    d = list(map(int, sys.stdin.read().split()))
    n, k = d[0], d[1]
    p = d[2:]
    taken = [False] * n
    total = 0
    for i in sorted(range(n), key=lambda i: -p[i]):
        if k and not taken[i - 1] and not taken[(i + 1) % n]:
            taken[i] = True
            total += p[i]
            k -= 1
    print(total)
main()""", lambda r: (lambda n: line(n, r.randint(1, n // 2)) + line(*[r.randint(1, 20) for _ in range(n)]))(r.randint(4, 10)),
    lambda r: line(60000, 25000) + line(*[r.randint(1, 10**9) for _ in range(60000)]))

add("bead_string", "Bead String", """
A string holds N beads with colours c_i. Again and again, take off a block of neighbouring beads of one colour.
The beads left over close the gap. A block of m beads pays m * m coins, and you may take off only part of a longer run.
Print the largest total when all beads are gone.
Input: N, then N integers c_i.""", "1 <= N <= 60, 1 <= c_i <= 60", "3\n1 1 2\n", """
from functools import lru_cache
import sys
sys.setrecursionlimit(10000)
n = int(input()); c = list(map(int, input().split()))
@lru_cache(None)
def f(l, r, k):
    if l > r: return 0
    while l < r and c[r] == c[r - 1]: r -= 1; k += 1
    best = f(l, r - 1, 0) + (k + 1) ** 2
    for i in range(l, r):
        if c[i] == c[r]: best = max(best, f(l, i, k + 1) + f(i + 1, r - 1, 0))
    return best
print(f(0, n - 1, 0))""", """
from functools import lru_cache
n = int(input()); c = tuple(map(int, input().split()))
@lru_cache(None)
def f(s):
    best = 0
    for i in range(len(s)):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1; best = max(best, (j - i) ** 2 + f(s[:i] + s[j:]))
    return best
print(f(c))""", """
n = int(input())
c = list(map(int, input().split()))
best = [[0] * (n + 1) for _ in range(n + 1)]
for size in range(1, n + 1):
    for l in range(n - size + 1):
        r = l + size
        if len(set(c[l:r])) == 1:
            best[l][r] = size * size
        for m in range(l + 1, r):
            best[l][r] = max(best[l][r], best[l][m] + best[m][r])
print(best[0][n])""", lambda r: (lambda n: line(n) + line(*[r.randint(1, 3) for _ in range(n)]))(r.randint(4, 8)),
    lambda r: line(60) + line(*[r.randint(1, 4) for _ in range(60)]))


def cave(r, h, w, fuel, rock):
    g = [["#" if r.random() < rock else "L" if r.random() < 0.12 else "." for _ in range(w)] for _ in range(h)]
    g[0][0] = g[-1][-1] = "."
    return line(h, w, fuel) + "".join("".join(row) + "\n" for row in g)


add("lantern_cave", "Lantern Cave", """
A cave is a grid of H rows and W columns. '#' is rock, '.' is floor and 'L' is floor with an oil barrel.
You start in the top left cell with a lantern that burns for F steps. Each step goes to a side-neighbouring cell that is not rock
and uses one unit of oil. Entering an 'L' cell fills the lantern back to F, even if the last unit was just used. Barrels never run out.
Without oil you cannot take another step.
Print the least number of steps to reach the bottom right cell, or -1.
Input: H, W and F, then H lines. The first and the last cell are '.'.""", "2 <= H, W <= 60, 1 <= F <= 60", "2 2 2\n..\n..\n", """
import sys
from collections import deque
d = sys.stdin.read().split(); h, w, f = map(int, d[:3]); g = d[3:]
best = [[-1] * w for _ in range(h)]; best[0][0] = f; q = deque([(0, 0, f, 0)]); ans = -1
while q:
    r, c, o, s = q.popleft()
    if (r, c) == (h - 1, w - 1): ans = s; break
    if not o: continue
    for y, x in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
        if 0 <= y < h and 0 <= x < w and g[y][x] != '#':
            n = f if g[y][x] == 'L' else o - 1
            if n > best[y][x]: best[y][x] = n; q.append((y, x, n, s + 1))
print(ans)""", """
import sys
d = sys.stdin.read().split(); h, w, f = map(int, d[:3]); g = d[3:]
now = {(0, 0, f)}; seen = set(now); s = 0; ans = -1
while now and ans < 0:
    if any(a == h - 1 and b == w - 1 for a, b, _ in now): ans = s
    new = set()
    for r, c, o in now:
        for y, x in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if o and 0 <= y < h and 0 <= x < w and g[y][x] != '#': new.add((y, x, f if g[y][x] == 'L' else o - 1))
    now = new - seen; seen |= new; s += 1
print(ans)""", """
import sys
from collections import deque
d = sys.stdin.read().split()
h, w, f = map(int, d[:3])
g = d[3:]
seen = [[False] * w for _ in range(h)]
seen[0][0] = True
q = deque([(0, 0, f, 0)])
ans = -1
while q:
    r, c, oil, steps = q.popleft()
    if (r, c) == (h - 1, w - 1):
        ans = steps
        break
    if oil == 0:
        continue
    for y, x in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
        if 0 <= y < h and 0 <= x < w and g[y][x] != '#' and not seen[y][x]:
            seen[y][x] = True
            q.append((y, x, f if g[y][x] == 'L' else oil - 1, steps + 1))
print(ans)""", lambda r: cave(r, r.randint(3, 6), r.randint(3, 6), r.randint(3, 6), 0.2), lambda r: cave(r, 60, 60, 14, 0.15))

add("two_couriers", "Two Couriers", """
Two couriers start at position 0 on a line. N calls arrive in order, call i at position x_i.
Each call must be answered, in order, by one courier, who walks from wherever they are to x_i. The other one stays still.
Print the least total walking distance.
Input: N, then N integers x_i.""", "1 <= N <= 2000, -10^9 <= x_i <= 10^9", "2\n5 -3\n", """
n = int(input()); x = [0] + list(map(int, input().split()))
state = {0: 0}
for i in range(1, n + 1):
    step = abs(x[i] - x[i - 1]); new = {}; best = None
    for other, cost in state.items():
        v = cost + step
        if other not in new or v < new[other]: new[other] = v
        v = cost + abs(x[i] - other)
        if best is None or v < best: best = v
    o = x[i - 1]
    if o not in new or best < new[o]: new[o] = best
    state = new
print(min(state.values()))""", """
n = int(input()); x = list(map(int, input().split())); best = 10**18
for m in range(1 << n):
    p = [0, 0]; t = 0
    for i in range(n):
        k = m >> i & 1; t += abs(p[k] - x[i]); p[k] = x[i]
    best = min(best, t)
print(best)""", """
n = int(input())
x = list(map(int, input().split()))
a = b = 0
total = 0
for call in x:
    if abs(call - a) <= abs(call - b):
        total += abs(call - a)
        a = call
    else:
        total += abs(call - b)
        b = call
print(total)""", lambda r: (lambda n: line(n) + line(*[r.randint(-12, 12) for _ in range(n)]))(r.randint(4, 9)),
    lambda r: line(2000) + line(*[r.randint(-10**9, 10**9) for _ in range(2000)]))

add("fair_split", "Fair Split", """
Cut a row of N crates into exactly K non-empty groups of neighbouring crates. Crate i weighs w_i, and weights may be negative (balloons).
The strain of a cut is the largest group weight. Print the smallest possible strain.
Input: N and K, then N integers w_i.""", "1 <= K <= N <= 200, -10^9 <= w_i <= 10^9", "3 2\n1 2 3\n", """
n, k = map(int, input().split()); w = list(map(int, input().split())); p = [0]
for v in w: p.append(p[-1] + v)
I = 10**18; d = [-I] + [I] * n
for _ in range(k):
    e = [I] * (n + 1)
    for i in range(1, n + 1):
        b = I
        for j in range(i):
            s = p[i] - p[j]; t = d[j]
            if t < s: t = s
            if t < b: b = t
        e[i] = b
    d = e
print(d[n])""", """
from itertools import combinations
n, k = map(int, input().split()); w = list(map(int, input().split()))
print(min(max(sum(w[a:b]) for a, b in zip((0,) + c, c + (n,))) for c in combinations(range(1, n), k - 1)))""", """
n, k = map(int, input().split())
w = list(map(int, input().split()))
def groups(limit):
    count, load = 1, 0
    for v in w:
        if load + v > limit:
            count += 1
            load = 0
        load += v
    return count
lo, hi = max(w), sum(abs(v) for v in w)
while lo < hi:
    mid = (lo + hi) // 2
    if groups(mid) <= k:
        hi = mid
    else:
        lo = mid + 1
print(lo)""", lambda r: (lambda n: line(n, r.randint(1, n)) + line(*[r.randint(-9, 9) for _ in range(n)]))(r.randint(3, 9)),
    lambda r: line(200, 60) + line(*[r.randint(-10**9, 10**9) for _ in range(200)]))

add("tile_swaps", "Tile Swaps", """
A row of N tiles shows digits. In one move you swap two neighbouring tiles, but only if their digits differ by an odd amount.
You may make as many moves as you like. Print the lexicographically smallest row, without spaces.
Input: one string of N digits.""", "1 <= N <= 19000", "2143\n", """
s = input().strip(); a = [c for c in s if int(c) % 2]; b = [c for c in s if int(c) % 2 == 0]; i = j = 0; o = []
while i < len(a) and j < len(b):
    if a[i] < b[j]: o.append(a[i]); i += 1
    else: o.append(b[j]); j += 1
print("".join(o + a[i:] + b[j:]))""", """
s = input().strip(); seen = {s}; todo = [s]
while todo:
    t = todo.pop()
    for i in range(len(t) - 1):
        if (int(t[i]) - int(t[i + 1])) % 2:
            u = t[:i] + t[i + 1] + t[i] + t[i + 2:]
            if u not in seen: seen.add(u); todo.append(u)
print(min(seen))""", """
s = list(input().strip())
changed = True
while changed:
    changed = False
    for i in range(len(s) - 1):
        if s[i] > s[i + 1] and (int(s[i]) - int(s[i + 1])) % 2:
            s[i], s[i + 1] = s[i + 1], s[i]
            changed = True
print("".join(s))""", lambda r: "".join(r.choice("0123456789") for _ in range(r.randint(3, 8))) + "\n",
    lambda r: "".join(r.choice("0123456789") for _ in range(19000)) + "\n")

add("signal_masts", "Signal Masts", """
N masts stand in a row with heights h_i. Two masts i < j see each other if every mast strictly between them is lower than both.
Print how many pairs see each other.
Input: N, then N integers h_i.""", "1 <= N <= 200000, 1 <= h_i <= 10^9", "3\n2 1 3\n", """
import sys
def main():
    d = list(map(int, sys.stdin.read().split())); s = []; t = 0
    for v in d[1:]:
        while s and s[-1] < v: s.pop(); t += 1
        if s:
            t += 1
            if s[-1] == v: s.pop()
        s.append(v)
    print(t)
main()""", """
n = int(input()); h = list(map(int, input().split()))
print(sum(all(h[k] < min(h[i], h[j]) for k in range(i + 1, j)) for i in range(n) for j in range(i + 1, n)))""", """
import sys
def main():
    d = list(map(int, sys.stdin.read().split()))
    stack = []
    total = 0
    for v in d[1:]:
        while stack and stack[-1] <= v:
            stack.pop()
            total += 1
        total += len(stack)
        stack.append(v)
    print(total)
main()""", lambda r: (lambda n: line(n) + line(*[r.randint(1, 5) for _ in range(n)]))(r.randint(3, 9)),
    lambda r: line(200000) + line(*[r.randint(1, 10**9) for _ in range(200000)]))


register(add, line)


def build(item):
    name, case = item
    rng = random.Random(name)
    small = [case["sample"]] + [case["small"](rng) for _ in range(120)]
    large = case["large"](rng)
    with Local() as box:
        def go(code, inputs):
            return [(r["status"], r["stdout"].split()) for r in run_inputs(box, code, inputs)]
        good, slow, bad = go(case["reference"], small), go(case["brute"], small), go(case["learner"], small)
        big = run_inputs(box, case["reference"], [large])[0]
    problems = []
    if any(status != "ok" for status, _ in good) or good != slow:
        problems.append(f"reference differs from brute force on {[s for s, g, b in zip(small, good, slow) if g != b][:2]}")
    if bad[0] != good[0]:
        problems.append("buggy code fails the sample")
    if big["status"] != "ok":
        problems.append(f"reference on the large input: {big['status']}")
    if len(big["stdout"]) >= 20_000:  # inside_batch keeps 20,000 characters
        problems.append("large output is cut")
    fails = sum(a != b for a, b in zip(good, bad))
    if not fails:
        problems.append("buggy code passes everything")
    text = (f"PROBLEM: {case['title']}\n{case['text']}\nConstraints: {case['limits']}\n\nSample input:\n{case['sample'].strip()}\nSample output:\n"
            f"{' '.join(good[0][1])}\n\nSUBMISSION (Python), judged \"Wrong Answer\":\n{case['learner']}")
    problem = {"title": case["title"], "topic": "hard", "text": text, "learner": case["learner"], "step_limit": 0, "tests_the_bug_fails": fails}
    answer = {"inputs": small + [large], "root_cause": ROOT_CAUSES[name], "expected": [out for _, out in good] + [big["stdout"].split()], "reference": case["reference"]}
    return name, problem, answer, problems


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        built = list(pool.map(build, C.items()))
    for name, problem, _, problems in built:
        print(name, f"buggy code fails {problem['tests_the_bug_fails']} of 121 small tests", *problems, sep="; ")
    if not any(problems for *_, problems in built):
        folder = Path(__file__).resolve().parent / "data"
        (folder / "hard_problems.json").write_text(json.dumps({n: p for n, p, _, _ in built}, indent=1) + "\n")
        (folder / "hard_answers.json").write_text(json.dumps({n: a for n, _, a, _ in built}) + "\n")
        print("written")
