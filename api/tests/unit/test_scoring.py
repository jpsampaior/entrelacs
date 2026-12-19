from decimal import Decimal

import pytest

from wellbeing.checkins.scoring import compute_score, round_half_up


@pytest.mark.parametrize(
    ("answers", "expected"),
    [
        ((0, 0, 0), Decimal("0.0")),
        ((10, 10, 10), Decimal("100.0")),
        ((7, 8, 8), Decimal("76.7")),
        ((1, 0, 0), Decimal("3.3")),
        ((2, 0, 0), Decimal("6.7")),
        ((5, 5, 6), Decimal("53.3")),
    ],
)
def test_score_is_mean_times_ten_rounded_to_one_decimal(
    answers: tuple[int, int, int], expected: Decimal
) -> None:
    assert compute_score(*answers) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (Decimal("62.25"), Decimal("62.3")),
        (Decimal("62.35"), Decimal("62.4")),
        (Decimal("62.249"), Decimal("62.2")),
    ],
)
def test_round_half_up_never_rounds_half_to_even(
    value: Decimal, expected: Decimal
) -> None:
    assert round_half_up(value) == expected
