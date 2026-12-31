"""Rates, intervals and agreement. Repeats of one case are related, so uncertainty is counted over cases."""
import math
import random

DRAWS = 2000
MIN_CASES = 5


def rate(hits, total):
    return f"{hits}/{total} ({100 * hits / total:.0f}%)" if total else "no data"


def tally(rows, test):
    """{case: [hits, rows]}"""
    counts = {}
    for row in rows:
        pair = counts.setdefault(row["case"], [0, 0])
        pair[0] += bool(test(row))
        pair[1] += 1
    return counts


def interval(counts):
    """95% Wilson interval, in percent, with n shrunk to the number of independent answers the cases are worth."""
    cases = len(counts)
    if cases < MIN_CASES:
        return None
    hits, n = (sum(pair[i] for pair in counts.values()) for i in (0, 1))
    p = hits / n
    if hits in (0, n):
        worth = cases  # all alike: no sign that repeats add anything
    else:
        variance = cases / (cases - 1) * sum((h - p * k) ** 2 for h, k in counts.values()) / n ** 2
        worth = min(n, p * (1 - p) / variance) if variance else n
    free = cases - 1
    z = 1.96 + 2.37 / free + 2.82 / free ** 2  # close to Student's t, because there are few cases
    middle = (p + z * z / (2 * worth)) / (1 + z * z / worth)
    half = z / (1 + z * z / worth) * math.sqrt(p * (1 - p) / worth + z * z / (4 * worth ** 2))
    return 100 * max(0.0, middle - half), 100 * min(1.0, middle + half)


def rate_cell(rows, test):
    """hits/n (percent) [95% interval over cases], or "no data" """
    counts = tally(rows, test)
    limits = interval(counts)
    return rate(sum(hits for hits, _ in counts.values()), len(rows)) + (" [{:.0f}, {:.0f}]".format(*limits) if limits else "")


def difference(first, second):
    """(points, low, high) for two tallies over the cases both have, or None. Cases are resampled in pairs."""
    shared = sorted(set(first) & set(second))
    if not shared:
        return None

    def points(sample):
        rates = [sum(counts[case][0] for case in sample) / sum(counts[case][1] for case in sample) for counts in (first, second)]
        return 100 * (rates[0] - rates[1])
    if len(shared) < MIN_CASES:
        return points(shared), None, None
    rng = random.Random(0)
    values = sorted(points(rng.choices(shared, k=len(shared))) for _ in range(DRAWS))
    return points(shared), values[int(0.025 * DRAWS)], values[int(0.975 * DRAWS) - 1]


def difference_cell(result):
    if result is None:
        return "no data"
    points, low, high = result
    return f"{points:+.0f}" + (f" [{low:+.0f}, {high:+.0f}]" if low is not None else "")


def agreement_cell(pairs):
    """Share of equal answers and Cohen's kappa for a list of (bool, bool)."""
    if not pairs:
        return "no data"
    same = sum(a == b for a, b in pairs) / len(pairs)
    first, second = (sum(pair[i] for pair in pairs) / len(pairs) for i in (0, 1))
    chance = first * second + (1 - first) * (1 - second)
    kappa = f"{(same - chance) / (1 - chance):.2f}" if chance < 1 else "undefined, both always say the same"
    return f"{rate(sum(a == b for a, b in pairs), len(pairs))}, kappa {kappa}"


def repeat_cell(rows, test):
    """How often repeats of the same item disagree, and the spread of the overall rate between repeats."""
    items, samples = {}, {}
    for row in rows:
        items.setdefault((row["case"], row["level"]), []).append(bool(test(row)))
        samples.setdefault(row["sample"], []).append(bool(test(row)))
    repeated = [outcomes for outcomes in items.values() if len(outcomes) > 1]
    if not repeated:
        return "no repeats" if rows else "no data"
    rates = [100 * sum(outcomes) / len(outcomes) for outcomes in samples.values()]
    return f"{rate(sum(len(set(outcomes)) > 1 for outcomes in repeated), len(repeated))}, rate {min(rates):.0f}% to {max(rates):.0f}%"
