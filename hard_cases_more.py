"""Sixteen more problems with a believable but wrong approach, and the root cause of all 24 for the spoiler judges."""

ROOT_CAUSES = {
    "projector_rooms": "Gives each film to the room that became free earliest. It should use the room that became free latest but still in time, to keep early-free rooms for films that start early.",
    "market_stalls": "Takes the dearest free plot greedily. Skipping a dear plot for its two neighbours can pay more, so a choice must be undoable (heap with merged neighbours).",
    "bead_string": "Only splits the string into independent parts. It misses removing the beads between two equal colours first, so that they join into one bigger block.",
    "lantern_cave": "Marks a cell as visited once. Arriving later with more oil can be better, so the state must include the oil left.",
    "two_couriers": "Always sends the nearer courier. The nearer one can be the wrong choice for later calls, so both choices must be kept (dynamic programming over the other courier's position).",
    "fair_split": "Binary search with greedy groups assumes that weights are not negative. With negative weights neither the greedy grouping nor the lower bound max(w) holds; it needs dynamic programming over cuts.",
    "tile_swaps": "Repeats bubble sort steps with allowed swaps only when they improve at once, and gets stuck. Even and odd digits each keep their own order and pass each other freely, so the answer is a merge of the two sequences.",
    "signal_masts": "Counts every mast left on the stack as visible. A new mast sees only the first mast that is at least as high, and equal heights must be handled.",
    "grain_piles": "Merges the two smallest piles anywhere (Huffman). Only neighbouring piles may be merged, so it needs dynamic programming over intervals.",
    "stencil_wall": "Counts colour runs. A stroke can cover a long part and be painted over later, so equal colours further apart can share a stroke; it needs dynamic programming over intervals.",
    "lamp_chain": "Always takes the smallest lamp. The best order is not greedy; choose which lamp goes last in an interval and solve both sides separately.",
    "two_walkers": "Finds the best single path twice. The best pair need not contain the best single path, so both walkers must be planned together.",
    "badge_codes": "Xors the numbers greedily in sorted order. A number that does not help at once may help combined with others; it needs a linear basis over bits.",
    "trade_windows": "Adds up the K largest separate rises. A trade may span several rises and the dips between them, so it needs dynamic programming over days and trades.",
    "repair_queue": "Skips a job that does not fit. It should add the job and drop the longest job accepted so far when time runs over.",
    "calm_stretch": "Uses a sliding window, which assumes that numbers are not negative. A too large sum can become small again later.",
    "free_ticket": "Finds the cheapest route first and then makes its dearest road free. The best route with a ticket can be a different route, so whether the ticket is used must be part of the state.",
    "festival_shade": "Picks tents greedily by cost per newly covered metre. A locally cheap tent can be a bad start; it needs the least cost to cover each prefix.",
    "guard_posts": "Compares only the two sets of alternate levels. A cheapest set can mix levels and guard both ends of a corridor; it needs a choice per node, with dynamic programming on the tree.",
    "torn_brackets": "When the balance drops below zero it turns the most recent '?' around. It should turn the one with the least extra cost among all earlier ones.",
    "road_fuel": "Charges every kilometre at the cheapest price seen so far and forgets that the tank holds only C litres.",
    "ring_dials": "Treats the digits as plain numbers. A dial can go past 9 to 0, so a dial may need extra full turns to share moves with its neighbours.",
    "twin_masks": "Compares only neighbours after sorting. The best pair need not be next to each other; build the answer from the highest bit down.",
    "lift_loads": "Takes the heaviest crate and fills up with the lightest ones. That can waste space, so it needs a search over sets of crates.",
}


def register(add, line):
    def numbers(rng, n, low, high):
        return line(*[rng.randint(low, high) for _ in range(n)])

    add("grain_piles", "Grain Piles", """
N grain piles stand in a row. In one step you merge two neighbouring piles into one, which costs the sum of their weights.
The new pile stays at that place in the row. Print the least total cost to end with a single pile.
Input: N, then N integers w_i.""", "1 <= N <= 150, 1 <= w_i <= 10^6", "4\n1 2 3 4\n", """
n = int(input()); w = list(map(int, input().split())); p = [0]
for v in w: p.append(p[-1] + v)
d = [[0] * (n + 1) for _ in range(n + 1)]
for s in range(2, n + 1):
    for l in range(n - s + 1):
        r = l + s
        d[l][r] = p[r] - p[l] + min(d[l][m] + d[m][r] for m in range(l + 1, r))
print(d[0][n])""", """
from functools import lru_cache
n = int(input()); w = tuple(map(int, input().split()))
@lru_cache(None)
def f(t):
    if len(t) == 1: return 0
    return min(t[i] + t[i + 1] + f(t[:i] + (t[i] + t[i + 1],) + t[i + 2:]) for i in range(len(t) - 1))
print(f(w))""", """
import heapq
n = int(input())
piles = list(map(int, input().split()))
heapq.heapify(piles)
cost = 0
while len(piles) > 1:
    a = heapq.heappop(piles)
    b = heapq.heappop(piles)
    cost += a + b
    heapq.heappush(piles, a + b)
print(cost)""", lambda r: (lambda n: line(n) + numbers(r, n, 1, 9))(r.randint(3, 8)), lambda r: line(150) + numbers(r, 150, 1, 10**6))

    add("stencil_wall", "Stencil Wall", """
A bare wall has N panels in a row. One stroke paints any block of neighbouring panels in one colour, over whatever was there.
Print the least number of strokes after which panel i has colour c_i for every i.
Input: N, then N integers c_i.""", "1 <= N <= 100, 1 <= c_i <= 100", "3\n1 1 2\n", """
n = int(input()); c = list(map(int, input().split()))
d = [[0] * (n + 1) for _ in range(n + 1)]
for l in range(n - 1, -1, -1):
    for r in range(l, n):
        b = 1 + d[l + 1][r]
        for m in range(l + 1, r + 1):
            if c[m] == c[l]: b = min(b, d[l + 1][m - 1] + d[m][r])
        d[l][r] = b
print(d[0][n - 1])""", """
n = int(input()); goal = tuple(map(int, input().split())); now = {(0,) * n}; seen = set(now); s = 0
while goal not in now:
    new = set()
    for t in now:
        for l in range(n):
            for r in range(l + 1, n + 1):
                for v in set(goal): new.add(t[:l] + (v,) * (r - l) + t[r:])
    now = new - seen; seen |= now; s += 1
print(s)""", """
n = int(input())
c = list(map(int, input().split()))
strokes = 1
for i in range(1, n):
    if c[i] != c[i - 1]:
        strokes += 1
print(strokes)""", lambda r: (lambda n: line(n) + numbers(r, n, 1, 3))(r.randint(3, 6)), lambda r: line(100) + numbers(r, 100, 1, 8))

    add("lamp_chain", "Lamp Chain", """
N lamps hang in a row, lamp i with brightness b_i. Take them down one by one. Taking a lamp down pays
(brightness of the nearest lamp still hanging on its left) * (its own brightness) * (the same on its right).
Where no lamp is left on a side, that side counts as 1. Print the largest total pay.
Input: N, then N integers b_i.""", "1 <= N <= 90, 1 <= b_i <= 100", "2\n3 5\n", """
n = int(input()); a = [1] + list(map(int, input().split())) + [1]
d = [[0] * (n + 2) for _ in range(n + 2)]
for s in range(2, n + 2):
    for l in range(n + 2 - s):
        r = l + s
        d[l][r] = max(d[l][m] + d[m][r] + a[l] * a[m] * a[r] for m in range(l + 1, r))
print(d[0][n + 1])""", """
from functools import lru_cache
n = int(input()); b = tuple(map(int, input().split()))
@lru_cache(None)
def f(t):
    return max(((t[i - 1] if i else 1) * t[i] * (t[i + 1] if i + 1 < len(t) else 1) + f(t[:i] + t[i + 1:]) for i in range(len(t))), default=0)
print(f(b))""", """
n = int(input())
b = list(map(int, input().split()))
total = 0
while b:
    i = b.index(min(b))
    left = b[i - 1] if i > 0 else 1
    right = b[i + 1] if i + 1 < len(b) else 1
    total += left * b[i] * right
    b.pop(i)
print(total)""", lambda r: (lambda n: line(n) + numbers(r, n, 1, 9))(r.randint(3, 7)), lambda r: line(90) + numbers(r, 90, 1, 100))

    def grid(r, h, w, pool):
        return line(h, w) + "".join(line(*[r.choice(pool) for _ in range(w)]) for _ in range(h))

    add("two_walkers", "Two Walkers", """
A garden is a grid of H rows and W columns, and cell (r, c) holds g(r, c) berries. Two walkers both go from the top left
to the bottom right cell, each moving only right or down. The berries of a cell are picked once, even if both pass it.
Print the largest number of berries that they can pick together.
Input: H and W, then H lines of W integers.""", "1 <= H, W <= 35, 0 <= g(r, c) <= 1000", "2 2\n1 2\n3 4\n", """
import sys
d = list(map(int, sys.stdin.read().split())); h, w = d[:2]; g = [d[2 + i * w:2 + i * w + w] for i in range(h)]
best = {(0, 0): g[0][0]}
for s in range(1, h + w - 1):
    new = {}
    for (a, b), v in best.items():
        for x in (a, a + 1):
            if x >= h or not 0 <= s - x < w: continue
            for y in (b, b + 1):
                if y >= h or not 0 <= s - y < w: continue
                t = v + g[x][s - x] + (g[y][s - y] if x != y else 0); k = (x, y) if x < y else (y, x)
                if t > new.get(k, -1): new[k] = t
    best = new
print(best[h - 1, h - 1])""", """
import sys
d = list(map(int, sys.stdin.read().split())); h, w = d[:2]; g = d[2:]; paths = []
def go(r, c, p):
    p = p + [r * w + c]
    if r == h - 1 and c == w - 1: paths.append(frozenset(p))
    if r + 1 < h: go(r + 1, c, p)
    if c + 1 < w: go(r, c + 1, p)
go(0, 0, [])
print(max(sum(g[i] for i in p | q) for p in paths for q in paths))""", """
import sys
d = list(map(int, sys.stdin.read().split()))
h, w = d[:2]
g = [d[2 + i * w:2 + i * w + w] for i in range(h)]
def walk():
    best = [[0] * w for _ in range(h)]
    for r in range(h):
        for c in range(w):
            up = best[r - 1][c] if r else 0
            left = best[r][c - 1] if c else 0
            best[r][c] = g[r][c] + max(up, left)
    r, c = h - 1, w - 1
    while True:
        g[r][c] = 0
        if r == 0 and c == 0:
            break
        if c == 0 or (r > 0 and best[r - 1][c] >= best[r][c - 1]):
            r -= 1
        else:
            c -= 1
    return best[h - 1][w - 1]
print(walk() + walk())""", lambda r: grid(r, r.randint(3, 4), r.randint(3, 5), [0, 0, 1, 2, 5]), lambda r: grid(r, 35, 35, range(1001)))

    add("badge_codes", "Badge Codes", """
You have N badges with numbers a_i. Choose any set of badges and xor their numbers together. Print the largest possible result.
Input: N, then N integers a_i.""", "1 <= N <= 100000, 1 <= a_i < 2^30", "2\n1 2\n", """
import sys
d = list(map(int, sys.stdin.read().split())); b = []
for v in d[1:]:
    for x in b: v = min(v, v ^ x)
    if v: b.append(v); b.sort(reverse=True)
t = 0
for x in b: t = max(t, t ^ x)
print(t)""", """
n = int(input()); s = {0}
for v in map(int, input().split()): s |= {v ^ x for x in s}
print(max(s))""", """
import sys
d = list(map(int, sys.stdin.read().split()))
best = 0
for v in sorted(d[1:], reverse=True):
    if best ^ v > best:
        best ^= v
print(best)""", lambda r: (lambda n: line(n) + numbers(r, n, 1, 63))(r.randint(3, 6)), lambda r: line(100000) + numbers(r, 100000, 1, 2**29))

    add("trade_windows", "Trade Windows", """
A stamp has price p_i on day i. You may make at most K trades. A trade buys the stamp on one day and sells it on a later day.
You never hold two stamps, but you may sell and buy again on the same day. Print the largest total profit.
Input: N and K, then N integers p_i.""", "1 <= N <= 2000, 1 <= K <= 100, 1 <= p_i <= 10^9", "3 1\n1 5 2\n", """
n, k = map(int, input().split()); p = list(map(int, input().split()))
hold = [-10**18] * (k + 1); cash = [0] * (k + 1)
for v in p:
    for j in range(1, k + 1):
        if cash[j - 1] - v > hold[j]: hold[j] = cash[j - 1] - v
        if hold[j] + v > cash[j]: cash[j] = hold[j] + v
print(cash[k])""", """
from functools import lru_cache
n, k = map(int, input().split()); p = list(map(int, input().split()))
@lru_cache(None)
def f(i, k):
    return max([0] + [p[b] - p[a] + f(b, k - 1) for a in range(i, n) for b in range(a + 1, n)]) if k else 0
print(f(0, k))""", """
n, k = map(int, input().split())
p = list(map(int, input().split()))
rises = []
start = 0
for i in range(1, n + 1):
    if i == n or p[i] < p[i - 1]:
        rises.append(p[i - 1] - p[start])
        start = i
rises.sort(reverse=True)
print(sum(rises[:k]))""", lambda r: (lambda n: line(n, r.randint(1, 3)) + numbers(r, n, 1, 20))(r.randint(4, 9)), lambda r: line(2000, 100) + numbers(r, 2000, 1, 10**9))

    def pairs(r, n, one, two):
        return line(n) + "".join(line(r.randint(*one), r.randint(*two)) for _ in range(n))

    add("repair_queue", "Repair Queue", """
A workshop has N repairs. Repair i takes d_i hours and counts only if it is finished by hour t_i.
One repair is done at a time, without breaks, starting at hour 0. You may refuse repairs.
Print the largest number of repairs that can be finished in time.
Input: N, then N lines with d_i and t_i.""", "1 <= N <= 100000, 1 <= d_i, t_i <= 10^9", "2\n2 3\n3 5\n", """
import sys, heapq
d = list(map(int, sys.stdin.read().split())); jobs = sorted((d[i + 1], d[i]) for i in range(1, len(d), 2)); h = []; t = 0
for end, need in jobs:
    heapq.heappush(h, -need); t += need
    if t > end: t += heapq.heappop(h)
print(len(h))""", """
from itertools import permutations
n = int(input()); j = [tuple(map(int, input().split())) for _ in range(n)]; best = 0
for o in permutations(j):
    t = c = 0
    for d, e in o:
        if t + d <= e: t += d; c += 1
    best = max(best, c)
print(best)""", """
import sys
d = list(map(int, sys.stdin.read().split()))
jobs = sorted((d[i + 1], d[i]) for i in range(1, len(d), 2))
time = 0
done = 0
for end, need in jobs:
    if time + need <= end:
        time += need
        done += 1
print(done)""", lambda r: pairs(r, r.randint(3, 6), (1, 8), (3, 16)), lambda r: pairs(r, 100000, (1, 10**5), (1, 10**9)))

    add("calm_stretch", "Calm Stretch", """
A log holds N readings a_i, which may be negative. Print the length of the longest block of neighbouring readings whose sum is
at most K, or 0 if there is none.
Input: N and K, then N integers a_i.""", "1 <= N <= 200000, -10^9 <= K, a_i <= 10^9", "3 3\n1 2 3\n", """
import sys
from bisect import bisect_left
d = list(map(int, sys.stdin.read().split())); k = d[1]; s = 0; top = [0]; best = 0
for j, v in enumerate(d[2:], 1):
    s += v; i = bisect_left(top, s - k)
    if j - i > best: best = j - i
    top.append(max(top[-1], s))
print(best)""", """
n, k = map(int, input().split()); a = list(map(int, input().split()))
print(max([0] + [j - i for i in range(n) for j in range(i + 1, n + 1) if sum(a[i:j]) <= k]))""", """
import sys
d = list(map(int, sys.stdin.read().split()))
n, k = d[0], d[1]
a = d[2:]
left = 0
total = 0
best = 0
for right in range(n):
    total += a[right]
    while left <= right and total > k:
        total -= a[left]
        left += 1
    best = max(best, right - left + 1)
print(best)""", lambda r: (lambda n: line(n, r.randint(-4, 8)) + numbers(r, n, -9, 9))(r.randint(3, 9)), lambda r: line(200000, 1000) + numbers(r, 200000, -10**9, 10**9))

    def roads(r, n, m, top):
        rows = [(i, i + 1) for i in range(1, n)] + [tuple(sorted(r.sample(range(1, n + 1), 2))) for _ in range(m)]
        rows = [row for row in rows if row != (1, n)]
        r.shuffle(rows)
        return line(n, len(rows)) + "".join(line(a, b, r.randint(1, top)) for a, b in rows)

    add("free_ticket", "Free Ticket", """
N towns are joined by M two-way roads, road i with toll w_i. You drive from town 1 to town N and own one ticket that makes a
single use of one road free. Print the least total toll. A route always exists.
Input: N and M, then M lines with a, b and w.""", "2 <= N <= 20000, 1 <= M <= 60000, 1 <= w_i <= 10^9", "3 2\n1 2 4\n2 3 6\n", """
import sys, heapq
d = list(map(int, sys.stdin.read().split())); n = d[0]; g = [[] for _ in range(n + 1)]
for i in range(2, len(d), 3): a, b, w = d[i:i + 3]; g[a].append((b, w)); g[b].append((a, w))
best = {(1, 0): 0}; h = [(0, 1, 0)]
while h:
    c, v, u = heapq.heappop(h)
    if c > best[v, u]: continue
    if v == n: print(c); break
    for x, w in g[v]:
        for e, z in ((c + w, u),) if u else ((c + w, 0), (c, 1)):
            if e < best.get((x, z), 10**18): best[x, z] = e; heapq.heappush(h, (e, x, z))""", """
n, m = map(int, input().split()); e = [list(map(int, input().split())) for _ in range(m)]; ans = 10**18
for f in range(m):
    d = [10**18] * (n + 1); d[1] = 0
    for _ in range(n):
        for i, (a, b, w) in enumerate(e):
            w = 0 if i == f else w; d[b] = min(d[b], d[a] + w); d[a] = min(d[a], d[b] + w)
    ans = min(ans, d[n])
print(ans)""", """
import sys, heapq
d = list(map(int, sys.stdin.read().split()))
n = d[0]
g = [[] for _ in range(n + 1)]
for i in range(2, len(d), 3):
    a, b, w = d[i:i + 3]
    g[a].append((b, w))
    g[b].append((a, w))
dist = [10**18] * (n + 1)
biggest = [0] * (n + 1)
dist[1] = 0
heap = [(0, 1)]
while heap:
    c, v = heapq.heappop(heap)
    if c > dist[v]:
        continue
    for x, w in g[v]:
        if c + w < dist[x]:
            dist[x] = c + w
            biggest[x] = max(biggest[v], w)
            heapq.heappush(heap, (dist[x], x))
print(dist[n] - biggest[n])""", lambda r: roads(r, r.randint(4, 6), r.randint(2, 6), 12), lambda r: roads(r, 20000, 40000, 10**9))

    def tents(r, n, m, wide, cost):
        rows = []
        for _ in range(n):
            a = r.randint(1, m)
            rows.append((a, min(m, a + r.randint(0, wide)), r.randint(1, cost)))
        return line(n, m) + "".join(line(*row) for row in rows)

    add("festival_shade", "Festival Shade", """
A street is M metres long. Tent i shades metres l_i to r_i (both included) and costs c_i. Tents may overlap.
Print the least total cost to shade every metre from 1 to M, or -1 if that is impossible.
Input: N and M, then N lines with l_i, r_i and c_i.""", "1 <= N, M <= 100000, 1 <= l_i <= r_i <= M, 1 <= c_i <= 10^6", "2 4\n1 2 3\n3 4 5\n", """
import sys, heapq
d = list(map(int, sys.stdin.read().split())); m = d[1]; t = sorted(tuple(d[i:i + 3]) for i in range(2, len(d), 3)); h = [(0, 0)]; best = -1
for l, r, c in t:
    while h and h[0][1] < l - 1: heapq.heappop(h)
    if not h: break
    v = h[0][0] + c; heapq.heappush(h, (v, r))
    if r == m and (best < 0 or v < best): best = v
print(best)""", """
n, m = map(int, input().split()); t = [tuple(map(int, input().split())) for _ in range(n)]; best = -1
for s in range(1 << n):
    p = [t[i] for i in range(n) if s >> i & 1]
    if all(any(l <= x <= r for l, r, _ in p) for x in range(1, m + 1)):
        c = sum(x[2] for x in p)
        if best < 0 or c < best: best = c
print(best)""", """
import sys
d = list(map(int, sys.stdin.read().split()))
n, m = d[0], d[1]
tents = [tuple(d[i:i + 3]) for i in range(2, len(d), 3)]
covered = 0
total = 0
while covered < m:
    best = None
    for l, r, c in tents:
        if l <= covered + 1 and r > covered:
            rate = c / (r - covered)
            if best is None or rate < best[0]:
                best = (rate, r, c)
    if best is None:
        total = -1
        break
    covered = best[1]
    total += best[2]
print(total)""", lambda r: tents(r, r.randint(5, 9), r.randint(3, 7), 4, 9), lambda r: tents(r, 100000, 100000, 60, 10**6))

    def tree(r, n, top):
        return line(n) + numbers(r, n, 1, top) + "".join(line(r.randint(max(1, i - 8), i - 1), i) for i in range(2, n + 1))

    add("guard_posts", "Guard Posts", """
A museum has N halls joined by N - 1 corridors, and every hall can be reached from every other. A guard in hall i costs w_i
and watches all corridors that touch the hall. Print the least total cost so that every corridor is watched.
Input: N, then N integers w_i, then N - 1 lines with the two halls of a corridor.""", "1 <= N <= 100000, 1 <= w_i <= 10^6", "3\n5 1 5\n1 2\n2 3\n", """
import sys
d = list(map(int, sys.stdin.read().split())); n = d[0]; w = [0] + d[1:n + 1]; g = [[] for _ in range(n + 1)]
for i in range(n + 1, len(d), 2): g[d[i]].append(d[i + 1]); g[d[i + 1]].append(d[i])
par = [0] * (n + 1); order = [1]
for v in order:
    for x in g[v]:
        if x != par[v]: par[x] = v; order.append(x)
off = [0] * (n + 1); on = w[:]
for v in reversed(order[1:]): p = par[v]; off[p] += on[v]; on[p] += min(on[v], off[v])
print(min(on[1], off[1]))""", """
n = int(input()); w = list(map(int, input().split())); e = [tuple(map(int, input().split())) for _ in range(n - 1)]
print(min(sum(w[i] for i in range(n) if s >> i & 1) for s in range(1 << n) if all(s >> a - 1 & 1 or s >> b - 1 & 1 for a, b in e)))""", """
import sys
d = list(map(int, sys.stdin.read().split()))
n = d[0]
w = [0] + d[1:n + 1]
g = [[] for _ in range(n + 1)]
for i in range(n + 1, len(d), 2):
    g[d[i]].append(d[i + 1])
    g[d[i + 1]].append(d[i])
level = [-1] * (n + 1)
level[1] = 0
queue = [1]
cost = [0, 0]
for v in queue:
    cost[level[v] % 2] += w[v]
    for x in g[v]:
        if level[x] < 0:
            level[x] = level[v] + 1
            queue.append(x)
print(min(cost))""", lambda r: tree(r, r.randint(4, 9), 9), lambda r: tree(r, 100000, 10**6))

    def brackets(r, n, share, top):
        s = "".join("?" if r.random() < share else r.choice("()") for _ in range(n))
        return s + "\n" + "".join(line(r.randint(1, top), r.randint(1, top)) for c in s if c == "?")

    add("torn_brackets", "Torn Brackets", """
A bracket sequence of even length has some torn places, written '?'. Restoring the j-th torn place as '(' costs a_j and as ')'
costs b_j. Print the least total cost to get a correct bracket sequence, or -1 if that is impossible.
Input: the string, then one line with a_j and b_j for each '?', from left to right.""", "2 <= length <= 50000, 1 <= a_j, b_j <= 10^6", "??\n1 2\n2 1\n", """
import sys, heapq
d = sys.stdin.read().split(); s = d[0]; k = 1; h = []; bal = cost = 0
for c in s:
    if c == '(': bal += 1
    else:
        bal -= 1
        if c == '?': a, b = int(d[k]), int(d[k + 1]); k += 2; cost += b; heapq.heappush(h, a - b)
        if bal < 0:
            if not h: break
            cost += heapq.heappop(h); bal += 2
print(cost if bal == 0 else -1)""", """
import sys
from itertools import product
d = sys.stdin.read().split(); s = d[0]; q = [i for i, c in enumerate(s) if c == '?']; best = -1
for t in product('()', repeat=len(q)):
    u = list(s); c = 0
    for j, (i, x) in enumerate(zip(q, t)): u[i] = x; c += int(d[1 + 2 * j + (x == ')')])
    b = 0
    for x in u:
        b += 1 if x == '(' else -1
        if b < 0: break
    if b == 0 and (best < 0 or c < best): best = c
print(best)""", """
import sys
d = sys.stdin.read().split()
s = d[0]
k = 1
torn = []
balance = 0
cost = 0
for c in s:
    if c == '(':
        balance += 1
    else:
        balance -= 1
        if c == '?':
            a, b = int(d[k]), int(d[k + 1])
            k += 2
            cost += b
            torn.append(a - b)
        if balance < 0:
            if not torn:
                break
            cost += torn.pop()
            balance += 2
print(cost if balance == 0 else -1)""", lambda r: brackets(r, 2 * r.randint(2, 4), 0.8, 9), lambda r: brackets(r, 50000, 0.95, 10**6))

    def fuel(r, n, end, tank, top):
        return line(n, end, tank) + "".join(line(p, r.randint(1, top)) for p in [0] + sorted(r.sample(range(1, end), n - 1)))

    add("road_fuel", "Road Fuel", """
A road starts at kilometre 0 and ends at kilometre D. Station i is at kilometre x_i and sells fuel at p_i per litre.
The car burns one litre per kilometre, its tank holds at most C litres and it starts empty at the first station.
Print the least cost to reach kilometre D, or -1 if that is impossible.
Input: N, D and C, then N lines with x_i and p_i, with x_1 = 0 and x_i increasing.""", "1 <= N <= 100000, 1 <= C, D <= 10^9, 0 <= x_i < D, 1 <= p_i <= 10^6", "2 10 10\n0 5\n5 3\n", """
import sys
d = list(map(int, sys.stdin.read().split())); n, D, C = d[:3]; x = d[3::2] + [D]; p = d[4::2] + [0]
nxt = [n] * (n + 1); st = [n]
for i in range(n - 1, -1, -1):
    while p[st[-1]] > p[i]: st.pop()
    nxt[i] = st[-1]; st.append(i)
fuel = cost = 0
for i in range(n):
    need = min(C, x[nxt[i]] - x[i])
    if fuel < need: cost += (need - fuel) * p[i]; fuel = need
    fuel -= x[i + 1] - x[i]
    if fuel < 0: cost = -1; break
print(cost)""", """
n, D, C = map(int, input().split()); s = dict(tuple(map(int, input().split())) for _ in range(n)); I = 10**9
f = [0] + [I] * C
for k in range(D):
    if k in s:
        for q in range(1, C + 1): f[q] = min(f[q], f[q - 1] + s[k])
    f = f[1:] + [I]
print(min(f) if min(f) < I else -1)""", """
import sys
d = list(map(int, sys.stdin.read().split()))
n, D, C = d[:3]
x = d[3::2] + [D]
p = d[4::2]
cheapest = p[0]
cost = 0
for i in range(n):
    gap = x[i + 1] - x[i]
    if gap > C:
        cost = -1
        break
    cheapest = min(cheapest, p[i])
    cost += gap * cheapest
print(cost)""", lambda r: (lambda n: fuel(r, n, r.randint(8, 14), r.randint(4, 8), 9))(r.randint(3, 6)), lambda r: fuel(r, 100000, 10**9, 200000, 10**6))

    add("ring_dials", "Row of Dials", """
N dials in a row all show 0. In one move you pick a block of neighbouring dials and turn each of them forward by one step.
After 9 a dial shows 0 again. Print the least number of moves after which dial i shows a_i for every i.
Input: N, then N digits a_i separated by spaces.""", "1 <= N <= 100000, 0 <= a_i <= 9", "3\n1 2 1\n", """
import sys, heapq
d = list(map(int, sys.stdin.read().split())); last = level = cost = 0; h = []
for v in d[1:]:
    s = (v - last) % 10; last = v
    heapq.heappush(h, s); level += s - 10
    if level < 0: cost += heapq.heappop(h); level += 10
print(cost)""", """
n = int(input()); goal = tuple(map(int, input().split())); now = {(0,) * n}; seen = set(now); s = 0
while goal not in now:
    new = set()
    for t in now:
        for l in range(n):
            u = list(t)
            for r in range(l, n): u[r] = (u[r] + 1) % 10; new.add(tuple(u))
    now = new - seen; seen |= now; s += 1
print(s)""", """
n = int(input())
a = list(map(int, input().split()))
moves = 0
before = 0
for v in a:
    if v > before:
        moves += v - before
    before = v
print(moves)""", lambda r: (lambda n: line(n) + numbers(r, n, 0, 9))(r.randint(2, 4)), lambda r: line(100000) + numbers(r, 100000, 0, 9))

    add("twin_masks", "Twin Masks", """
You have N numbers a_i. Pick two of them, at different positions, so that their bitwise AND is as large as possible.
Print that largest value.
Input: N, then N integers a_i.""", "2 <= N <= 100000, 0 <= a_i < 2^30", "3\n1 2 3\n", """
import sys
d = list(map(int, sys.stdin.read().split()))[1:]; m = 0
for b in range(29, -1, -1):
    t = m | 1 << b
    if sum(v & t == t for v in d) >= 2: m = t
print(m)""", """
n = int(input()); a = list(map(int, input().split()))
print(max(a[i] & a[j] for i in range(n) for j in range(i)))""", """
import sys
d = list(map(int, sys.stdin.read().split()))
a = sorted(d[1:])
best = 0
for i in range(1, len(a)):
    best = max(best, a[i] & a[i - 1])
print(best)""", lambda r: (lambda n: line(n) + numbers(r, n, 0, 31))(r.randint(3, 6)), lambda r: line(100000) + numbers(r, 100000, 0, 2**30 - 1))

    add("lift_loads", "Lift Loads", """
N crates wait for a lift that carries at most C kilograms per trip. Crate i weighs w_i kilograms and any number of crates
may go together. Print the least number of trips.
Input: N and C, then N integers w_i.""", "1 <= N <= 16, 1 <= w_i <= C <= 10^9", "3 10\n6 5 4\n", """
n, c = map(int, input().split()); w = list(map(int, input().split())); d = [(1, 0)] + [(99, 0)] * ((1 << n) - 1)
for s in range(1, 1 << n):
    b = (99, 0)
    for i in range(n):
        if s >> i & 1:
            t, l = d[s ^ 1 << i]; v = (t, l + w[i]) if l + w[i] <= c else (t + 1, w[i])
            if v < b: b = v
    d[s] = b
print(d[-1][0])""", """
n, c = map(int, input().split()); w = list(map(int, input().split()))
def f(i, bins):
    if i == n: return len(bins)
    r = f(i + 1, bins + [w[i]])
    for j, b in enumerate(bins):
        if b + w[i] <= c: r = min(r, f(i + 1, bins[:j] + [b + w[i]] + bins[j + 1:]))
    return r
print(f(0, []))""", """
n, c = map(int, input().split())
w = sorted(map(int, input().split()))
left, right = 0, n - 1
trips = 0
while left <= right:
    load = w[right]
    right -= 1
    while left <= right and load + w[left] <= c:
        load += w[left]
        left += 1
    trips += 1
print(trips)""", lambda r: (lambda n: line(n, 10) + numbers(r, n, 1, 8))(r.randint(4, 7)), lambda r: line(16, 10**9) + numbers(r, 16, 10**8, 6 * 10**8))
