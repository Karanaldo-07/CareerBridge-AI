# Stages 7 and 8 · Planning contracts and review

The participant implemented both functions in [backend/planning.py](../backend/planning.py). Review on 2026-12-15 found no defects against the contracts below. The application runs ordering before allocation.

The app supplies confirmed gaps only. It keeps unknown skills in a verification list and handles education and experience separately. Each alternative group contributes at most one skill. The learner chooses it and supplies the study estimate and practice goal.

## Stage 7 · order_gaps(gaps: list[Gap]) -> list[Gap]

Each frozen Gap has a canonical skill name, a mandatory flag, potential hybrid points (gain) and a whole-hour estimate (hours). Gain already equals 70 × group weight / total target weight. Do not recompute scores or change actual eligibility.

**7A · Validate.** Raise ValueError for zero or negative hours, including on a single record. An empty list gives an empty list.

**7B · Prioritize.** Return a new list of the original records. Every mandatory item precedes every optional item. Within each tier favor higher gain divided by hours, then ascending skill ID using exact Python string order. Keep full precision and include zero gains. Do not change the input.

Pseudocode

    Check every effort estimate before doing division
    For each item, identify the priority tier and points per hour
    Sort a copy by tier, decreasing efficiency and increasing skill name
    Return the copy

Hint · Python sorted accepts a key function returning a tuple. Python compares the first elements first and uses later elements to break ties. A negative number reverses the order of just that numeric field.

Example · SQL is mandatory with 1 point over 4 hours. Optional Python earns 5 in 1 hour, Git 6 in 3 and Docker 4 in 2. Expected order is SQL, Python, Docker, Git. SQL wins by tier. Docker and Git both earn 2 per hour.

## Stage 8 · schedule_weeks(ordered: list[Gap], weekly_hours: int) -> list[Block]

**8A · Validate.** Reject a nonpositive weekly budget with ValueError even when there are no tasks. Reject nonpositive task hours too. With a valid budget and empty input return an empty list.

**8B · Allocate.** Keep the supplied order. Use whole-hour blocks starting in week 1. A task can span weeks. Multiple skills can share a week. Every block is a Block(week, skill, hours). Never emit a zero-hour block or modify the Gap.

Pseudocode

    Validate budget and estimates
    Begin in week one with the full budget
    Visit each task in the given order
        Track the task's remaining hours locally
        While the task still needs time
            When this week is full, move to the next and replenish its budget
            Allocate only what fits and is still needed
            Record that block and reduce both remaining amounts
    Return the blocks

Hint · min selects the smaller of two amounts. Ensure every loop makes progress. A task ending exactly on the boundary needs no extra block.

For the previous example with 3 hours per week the expected blocks are

| Week | Work in order | Total hours |
|---|---|---|
| 1 | SQL 3 | 3 |
| 2 | SQL 1, Python 1, Docker 1 | 3 |
| 3 | Docker 1, Git 2 | 3 |
| 4 | Git 1 | 1 |

## Verify both in PowerShell

From the project root run

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_planning.py -q -rs
.\.venv\Scripts\python.exe -m pytest -q
```

At the original review, all [13 contract tests](../tests/test_planning.py) and all 195 tests in the full suite passed with zero skips. The tests now call both functions directly. Check that allocated hours per skill sum to its estimate and every week stays within budget.

Restart the server after saving. Try the sample, confirm SQL missing, include a vacancy saying “Develop websites. SQL required.” Detect skills, mark SQL mandatory and copy “SQL required.” Compare, then open Roadmap and enter five study hours, a query as the goal and three weekly hours. Expect SQL in weeks one and two for three and two hours. The simulator should never change actual eligibility.

The [browser walkthrough](screenshots/roadmap.png) verified this split. Human labeling for evaluation is a separate responsibility.

