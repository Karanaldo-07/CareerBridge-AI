import pytest

from backend.planning import Block, Gap, order_gaps, schedule_weeks


a = Gap("Git", False, 6, 3)
b = Gap("SQL", True, 1, 4)
c = Gap("Docker", False, 4, 2)
d = Gap("Python", False, 5, 1)


def test_priority_mandatory_efficiency_and_tie():
    original = [a, b, c, d]
    assert order_gaps(original) == [b, d, c, a]
    assert original == [a, b, c, d]


def test_priority_same_tier_and_zero_gain():
    slow = Gap("Java", True, 0, 1)
    assert order_gaps([d, slow, b]) == [b, slow, d]


def test_priority_empty():
    assert order_gaps([]) == []


@pytest.mark.parametrize("hours", [0, -2])
def test_priority_invalid_effort(hours):
    with pytest.raises(ValueError):
        order_gaps([Gap("Git", False, 1, hours)])


def test_schedule_split_and_share():
    original = [b, d, c, a]
    assert schedule_weeks(original, 3) == [
        Block(1, "SQL", 3), Block(2, "SQL", 1), Block(2, "Python", 1),
        Block(2, "Docker", 1), Block(3, "Docker", 1), Block(3, "Git", 2),
        Block(4, "Git", 1)]
    assert original == [b, d, c, a]


def test_schedule_exact_fit():
    assert schedule_weeks([a, d], 3) == [Block(1, "Git", 3), Block(2, "Python", 1)]


def test_schedule_long_task():
    assert schedule_weeks([a], 1) == [Block(i, "Git", 1) for i in (1, 2, 3)]


def test_schedule_empty():
    assert schedule_weeks([], 2) == []


@pytest.mark.parametrize("budget", [0, -1])
def test_schedule_invalid_budget(budget):
    with pytest.raises(ValueError):
        schedule_weeks([], budget)


@pytest.mark.parametrize("hours", [0, -1])
def test_schedule_invalid_effort(hours):
    with pytest.raises(ValueError):
        schedule_weeks([Gap("Git", False, 1, hours)], 2)

