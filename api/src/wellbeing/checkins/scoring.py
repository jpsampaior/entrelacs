from decimal import ROUND_HALF_UP, Decimal

ONE_DECIMAL = Decimal("0.1")


def round_half_up(value: Decimal) -> Decimal:
    return value.quantize(ONE_DECIMAL, rounding=ROUND_HALF_UP)


def compute_score(connected: int, supported: int, workload: int) -> Decimal:
    return round_half_up(Decimal((connected + supported + workload) * 10) / 3)
