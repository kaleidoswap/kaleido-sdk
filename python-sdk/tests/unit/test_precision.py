"""
Tests for precision utilities.
"""

from decimal import Decimal

import pytest

from rln_sdk import (
    ValidationError,
    parse_raw_amount,
    to_display_amount,
)


class TestStandaloneFunctions:
    """Tests for standalone precision functions."""

    def test_parse_raw_amount(self) -> None:
        """Test converting display to raw amount."""
        # BTC precision 8
        assert parse_raw_amount(1.0, 8) == 100_000_000
        assert parse_raw_amount(0.5, 8) == 50_000_000
        assert parse_raw_amount(0.00000001, 8) == 1

        # USDT precision 6
        assert parse_raw_amount(1.0, 6) == 1_000_000
        assert parse_raw_amount(100.5, 6) == 100_500_000

    def test_to_display_amount(self) -> None:
        """Test converting raw to display amount."""
        # BTC precision 8
        assert to_display_amount(100_000_000, 8) == 1.0
        assert to_display_amount(50_000_000, 8) == 0.5
        assert to_display_amount(1, 8) == 0.00000001

        # USDT precision 6
        assert to_display_amount(1_000_000, 6) == 1.0
        assert to_display_amount(100_500_000, 6) == 100.5

    def test_parse_raw_amount_rejects_too_many_decimal_places(self) -> None:
        """Amounts beyond asset precision must be rejected, not truncated."""
        with pytest.raises(ValidationError, match="more than 8 decimal places"):
            parse_raw_amount(0.000000001, 8)

    def test_parse_raw_amount_rejects_non_finite_values(self) -> None:
        """NaN and infinity are invalid display amounts."""
        with pytest.raises(ValidationError, match="must be finite"):
            parse_raw_amount(float("nan"), 8)

        with pytest.raises(ValidationError, match="must be finite"):
            parse_raw_amount(float("inf"), 8)

    def test_parse_raw_amount_from_string(self) -> None:
        """Exact string inputs should convert without float round-tripping."""
        assert parse_raw_amount("1.0", 8) == 100_000_000
        assert parse_raw_amount("0.00000001", 8) == 1
        assert parse_raw_amount("100.5", 6) == 100_500_000

    def test_parse_raw_amount_from_decimal_and_int(self) -> None:
        """Decimal and integer inputs should be supported by the exact helper."""
        assert parse_raw_amount(Decimal("1.5"), 8) == 150_000_000
        assert parse_raw_amount(2, 8) == 200_000_000

    def test_parse_raw_amount_rejects_extra_precision(self) -> None:
        """Parse helper must reject amounts beyond asset precision."""
        with pytest.raises(ValidationError, match="more than 8 decimal places"):
            parse_raw_amount("0.000000001", 8)

    def test_parse_raw_amount_exported_from_package_root(self) -> None:
        """Package root should export the parse-oriented name."""
        assert parse_raw_amount("2", 8) == 200_000_000
