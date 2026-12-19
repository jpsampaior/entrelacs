from datetime import UTC, datetime
from decimal import Decimal

import pytest

from wellbeing.reports.aggregation import MIN_RESPONDENTS, aggregate, month_window


def scores(*values: str) -> list[Decimal]:
    return [Decimal(value) for value in values]


def test_threshold_is_five() -> None:
    assert MIN_RESPONDENTS == 5


def test_average_is_withheld_below_five_respondents() -> None:
    result = aggregate(8, scores("90.0", "80.0", "70.0", "60.0"))

    assert result.respondents == 4
    assert result.average_score is None
    assert result.average_withheld is True
    assert result.participation_percent == Decimal("50.0")


def test_average_is_shown_at_exactly_five_respondents() -> None:
    result = aggregate(5, scores("50.0", "60.0", "70.0", "80.0", "90.0"))

    assert result.average_score == Decimal("70.0")
    assert result.average_withheld is False
    assert result.participation_percent == Decimal("100.0")


def test_average_rounds_half_up() -> None:
    # Mean 66.65 → 66.7 (banker's rounding would give 66.6).
    result = aggregate(6, scores("66.6", "66.7", "66.6", "66.7", "66.6", "66.7"))

    assert result.average_score == Decimal("66.7")


def test_participation_rounds_half_up_to_one_decimal() -> None:
    # 5 / 8 = 62.5 %, 5 / 6 = 83.333… %, 5 / 7 = 71.428… %.
    assert aggregate(8, scores(*["1"] * 5)).participation_percent == Decimal("62.5")
    assert aggregate(6, scores(*["1"] * 5)).participation_percent == Decimal("83.3")
    assert aggregate(7, scores(*["1"] * 5)).participation_percent == Decimal("71.4")


def test_no_eligible_employees_has_no_participation() -> None:
    result = aggregate(0, [])

    assert result.participation_percent is None
    assert result.average_withheld is True


def test_zero_respondents_is_zero_percent() -> None:
    assert aggregate(4, []).participation_percent == Decimal("0.0")


@pytest.mark.parametrize(
    ("month", "start", "end"),
    [
        (
            "2026-12",
            datetime(2026, 12, 1, tzinfo=UTC),
            datetime(2027, 1, 1, tzinfo=UTC),
        ),
        ("2026-02", datetime(2026, 2, 1, tzinfo=UTC), datetime(2026, 3, 1, tzinfo=UTC)),
    ],
)
def test_month_window_is_utc_and_end_exclusive(
    month: str, start: datetime, end: datetime
) -> None:
    assert month_window(month) == (start, end)
