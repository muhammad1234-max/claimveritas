"""Intervals and paired tests, written again from their formulas."""

import math

import numpy

SEED, DRAWS = 20261226, 10_000
Z = 1.959963984540054


def share(hits: int, total: int) -> dict:
    """Wilson interval. A zero denominator has no value and no interval."""
    if not total:
        return {"numerator": hits, "denominator": 0, "value": None, "ci95": None}
    p, z2 = hits / total, Z * Z
    middle = (p + z2 / (2 * total)) / (1 + z2 / total)
    half = Z / (1 + z2 / total) * math.sqrt(p * (1 - p) / total + z2 / (4 * total * total))
    low = 0.0 if hits == 0 else max(0.0, middle - half)
    high = 1.0 if hits == total else min(1.0, middle + half)
    return {"numerator": hits, "denominator": total, "value": p, "ci95": [low, high]}


def of(flags) -> dict:
    flags = [bool(x) for x in flags]
    return share(sum(flags), len(flags))


def quantile(values: list[float], q: float) -> float:
    """Linear between the two nearest order statistics."""
    values = sorted(values)
    place = (len(values) - 1) * q
    low = math.floor(place)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (place - low)


def mean(values: list[float], *, seed: int = SEED, draws: int = DRAWS) -> dict:
    """Average over questions with a percentile bootstrap that draws whole questions."""
    n = len(values)
    if not n:
        return {"n": 0, "value": None, "ci95": None}
    pick = numpy.random.default_rng(seed).integers(0, n, size=(draws, n))
    means = numpy.asarray(values, dtype=float)[pick].mean(axis=1).tolist()
    return {"n": n, "value": sum(values) / n,
            "ci95": [quantile(means, 0.025), quantile(means, 0.975)]}  # fmt: skip


def mcnemar(won: int, lost: int) -> float:
    """Exact two-sided sign test on the questions where the two systems differ."""
    n = won + lost
    if not n:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(won, lost) + 1)) / 2**n
    return min(1.0, 2 * tail)


def paired(a: list[bool], b: list[bool], *, seed: int = SEED, draws: int = DRAWS) -> dict:
    won = sum(x and not y for x, y in zip(a, b, strict=True))
    lost = sum(y and not x for x, y in zip(a, b, strict=True))
    gap = mean([int(x) - int(y) for x, y in zip(a, b, strict=True)], seed=seed, draws=draws)
    return {"questions": len(a), "first": of(a), "second": of(b), "won": won, "lost": lost,
            "exact_p": mcnemar(won, lost), "difference": gap}  # fmt: skip


def against(point: float | None, interval, target: float, *, below: bool = False) -> str:
    """The rule of the protocol: PASSED needs the whole interval on the good side."""
    if point is None:
        return "NOT_AVAILABLE"
    if (point >= target) if below else (point < target):
        return "FAILED"
    edge = interval[1] < target if below else interval[0] >= target
    return "PASSED" if edge else "INCONCLUSIVE"
