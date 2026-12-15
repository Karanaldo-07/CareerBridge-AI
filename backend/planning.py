from dataclasses import dataclass


@dataclass(frozen=True)
class Gap:
    skill: str
    mandatory: bool
    gain: float
    hours: int


@dataclass(frozen=True)
class Block:
    week: int
    skill: str
    hours: int


def order_gaps(gaps: list[Gap]) -> list[Gap]:
    for gap in gaps:
        if gap.hours <= 0:
            raise ValueError("Study hours must be positive.")

    return sorted(
        gaps,
        key=lambda gap: (
            not gap.mandatory,
            -(gap.gain / gap.hours),
            gap.skill
        )
    )


def schedule_weeks(
    ordered: list[Gap],
    weekly_hours: int
) -> list[Block]:
    """Weeks start at one."""

    if weekly_hours <= 0:
        raise ValueError("Weekly study hours must be positive.")

    for gap in ordered:
        if gap.hours <= 0:
            raise ValueError("Study hours must be positive.")

    blocks = []

    week = 1
    remaining_week_hours = weekly_hours

    for gap in ordered:

        remaining_task_hours = gap.hours

        while remaining_task_hours > 0:

            if remaining_week_hours == 0:
                week += 1
                remaining_week_hours = weekly_hours

            allocated_hours = min(
                remaining_task_hours,
                remaining_week_hours
            )

            blocks.append(
                Block(
                    week=week,
                    skill=gap.skill,
                    hours=allocated_hours
                )
            )

            remaining_task_hours -= allocated_hours
            remaining_week_hours -= allocated_hours

    return blocks