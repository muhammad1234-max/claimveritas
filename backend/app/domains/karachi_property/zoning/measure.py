"""Exact unit definitions, shared by the lookup and the validation engine."""

from decimal import Decimal

SQ_M_PER_SQ_YD = Decimal("0.83612736")  # exact: (0.9144 m) squared
SQ_FT_PER_SQ_YD = Decimal(9)
M_PER_FT = Decimal("0.3048")


def plain(value: Decimal) -> str:
    """Decimal text without an exponent or trailing zeros."""
    return format(value.normalize(), "f")
