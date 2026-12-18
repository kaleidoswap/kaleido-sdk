"""
Precision Handling Utilities

Converts between display amounts (human-readable) and raw amounts (atomic units).
For example: 1.5 BTC (display) <-> 150000000 satoshis (raw, precision=8)
"""

from __future__ import annotations

from decimal import ROUND_DOWN, Decimal, InvalidOperation

from ..errors import ValidationError


def _normalize_display_amount(display_amount: float | Decimal | str, precision: int) -> Decimal:
    if precision < 0:
        raise ValidationError(f"Precision must be non-negative, got {precision}")

    try:
        amount = Decimal(str(display_amount))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"Invalid amount: {display_amount!r}") from exc

    if not amount.is_finite():
        raise ValidationError(f"Amount must be finite, got {display_amount!r}")

    quantum = Decimal(1).scaleb(-precision)
    normalized = amount.quantize(quantum, rounding=ROUND_DOWN)
    if normalized != amount:
        raise ValidationError(f"Amount {display_amount!r} has more than {precision} decimal places")

    return normalized


def parse_raw_amount(display_amount: str | Decimal | int | float, precision: int) -> int:
    """
    Convert an exact decimal input to raw amount without relying on float parsing.

    Args:
        display_amount: Human-readable amount as a string, Decimal, integer, or float
        precision: Number of decimal places

    Returns:
        Raw amount in atomic units
    """
    normalized = _normalize_display_amount(display_amount, precision)
    return int(normalized.scaleb(precision))


def to_display_amount(raw_amount: int, precision: int) -> float:
    """
    Standalone function to convert raw amount to display amount.

    Args:
        raw_amount: Amount in atomic units
        precision: Number of decimal places

    Returns:
        Human-readable amount
    """
    if precision < 0:
        raise ValidationError(f"Precision must be non-negative, got {precision}")

    return float(Decimal(raw_amount).scaleb(-precision))
