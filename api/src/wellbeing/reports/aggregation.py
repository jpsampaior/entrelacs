from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from wellbeing.checkins.scoring import round_half_up

MIN_RESPONDENTS = 5


@dataclass(frozen=True)
class Aggregate:
    eligible_employees: int
    respondents: int
    participation_percent: Decimal | None
    average_score: Decimal | None
    average_withheld: bool


def month_window(reporting_month: str) -> tuple[datetime, datetime]:
    """UTC [start, end) of a "YYYY-MM" month; end is the next month's first day."""
    year, month = (int(part) for part in reporting_month.split("-"))
    start = datetime(year, month, 1, tzinfo=UTC)
    end = datetime(year + month // 12, month % 12 + 1, 1, tzinfo=UTC)
    return start, end


def aggregate(eligible_employees: int, scores: Sequence[Decimal]) -> Aggregate:
    respondents = len(scores)
    participation = (
        round_half_up(Decimal(respondents * 100) / eligible_employees)
        if eligible_employees
        else None
    )
    withheld = respondents < MIN_RESPONDENTS
    average = None if withheld else round_half_up(sum(scores, Decimal(0)) / respondents)
    return Aggregate(
        eligible_employees=eligible_employees,
        respondents=respondents,
        participation_percent=participation,
        average_score=average,
        average_withheld=withheld,
    )
