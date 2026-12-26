"""Intervals for small samples. No test here is used to claim more than its sample allows."""

import math
import random

Z = 1.959963984540054


def wilson(hits: int, total: int, z: float = Z) -> list[float] | None:
    """The 95% Wilson interval, or None without observations."""
    if not total:
        return None
    share = hits / total
    base = 1 + z * z / total
    middle = (share + z * z / (2 * total)) / base
    half = z * math.sqrt(share * (1 - share) / total + z * z / (4 * total * total)) / base
    low = 0.0 if hits == 0 else max(0.0, middle - half)
    high = 1.0 if hits == total else min(1.0, middle + half)
    return [round(low, 4), round(high, 4)]


def proportion(values) -> dict:
    values = [bool(v) for v in values]
    hits, total = sum(values), len(values)
    return {
        "numerator": hits,
        "denominator": total,
        "value": round(hits / total, 4) if total else None,
        "ci95": wilson(hits, total),
        "method": "Wilson",
    }


def average(values, *, seed: int, draws: int) -> dict:
    """The mean with a bootstrap percentile interval over questions."""
    values = [float(v) for v in values]
    total = len(values)
    if not total:
        return {"sum": 0, "denominator": 0, "value": None, "ci95": None, "method": "bootstrap"}
    chance = random.Random(seed)
    means = sorted(sum(chance.choices(values, k=total)) / total for _ in range(draws))
    return {
        "sum": round(sum(values), 4),
        "denominator": total,
        "value": round(sum(values) / total, 4),
        "ci95": [round(means[int(0.025 * draws)], 4), round(means[int(0.975 * draws) - 1], 4)],
        "method": f"bootstrap, {draws} draws, seed {seed}",
    }


def percentile(values, share: float) -> float | None:
    """Linear interpolation between the closest ranks."""
    values = sorted(values)
    if not values:
        return None
    at = (len(values) - 1) * share
    low = int(at)
    high = min(low + 1, len(values) - 1)
    return round(values[low] + (values[high] - values[low]) * (at - low), 1)


def exact_pairs(only_first: int, only_second: int) -> float:
    """McNemar's exact two-sided p value from the questions on which two systems differ."""
    total = only_first + only_second
    if not total:
        return 1.0
    tail = sum(math.comb(total, n) for n in range(min(only_first, only_second) + 1)) / 2**total
    return round(min(1.0, 2 * tail), 4)


def needed_without_errors(limit: float) -> int:
    """Negatives with no error at all that bring the upper 95% Wilson bound under the limit."""
    return math.floor(Z * Z * (1 - limit) / limit) + 1


def percentile_interval(values, share: float, *, seed: int, draws: int) -> list[float]:
    """The bootstrap 95% interval of a percentile."""
    chance, values = random.Random(seed), list(values)
    found = sorted(percentile(chance.choices(values, k=len(values)), share) for _ in range(draws))
    return [found[int(0.025 * draws)], found[int(0.975 * draws) - 1]]
