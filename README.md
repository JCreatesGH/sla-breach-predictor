# slawatch — SLA breach predictor

[![CI](https://github.com/JCreatesGH/sla-breach-predictor/actions/workflows/ci.yml/badge.svg)](https://github.com/JCreatesGH/sla-breach-predictor/actions)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Stop finding out about SLA breaches *after* they happen. `slawatch` ranks your open tickets by breach risk using **true business-hours elapsed time** (skipping nights and weekends — the calculation most tools get wrong), weighted by priority and assignment state. Works with ServiceNow, Jira, or any queue.

![screenshot](assets/screenshot.png)

## Install

```bash
pip install slawatch
```

## Use it

```python
from datetime import datetime
from slawatch import Ticket, rank, render_html

tickets = [
    Ticket("INC0481", priority=1, opened_at=datetime(2026,6,1,9,0), sla_minutes=120),
    Ticket("REQ1190", priority=2, opened_at=datetime(2026,6,1,9,0), sla_minutes=300, assigned=False),
]

for a in rank(tickets, now=datetime(2026,6,1,15,0)):
    print(a.ticket_id, a.status, f"{a.pct_used}% used", "score", a.score)

open("dashboard.html", "w").write(render_html(rank(tickets, datetime(2026,6,1,15,0))))
```

## What makes it accurate

- **`business_minutes_between()`** — elapsed time honoring a configurable work week (default 9–17, Mon–Fri). A ticket opened Friday at 4pm has used *one* business hour by Monday at 9am, not 65.
- **Risk score (0–100)** — driven by the share of the SLA budget consumed, weighted by priority, with a bump for **unassigned** tickets so nothing falls through the cracks.
- **Status bands** — `ok` → `at_risk` (≥70%) → `critical` (≥90%) → `breached`.
- **HTML dashboard** — `render_html()` emits a self-contained at-risk board.

## Development

```bash
python -m pytest -q   # 11 tests
```

## License

MIT
