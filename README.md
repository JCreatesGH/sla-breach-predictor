# slawatch — SLA breach predictor

[![CI](https://github.com/JCreatesGH/sla-breach-predictor/actions/workflows/ci.yml/badge.svg)](https://github.com/JCreatesGH/sla-breach-predictor/actions)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Stop finding out about SLA breaches *after* they happen. `slawatch` ranks your open tickets by breach risk using **true business-hours elapsed time** (skipping nights and weekends — the calculation most tools get wrong), weighted by priority and assignment state, and tells you the **exact wall-clock time each ticket will breach**. Works with ServiceNow, Jira, or any queue.

![screenshot](assets/screenshot.png)

## Install

```bash
pip install slawatch
```

## CLI

```bash
slawatch tickets.json                 # ranked human report with predicted breach times
slawatch tickets.json --json          # machine-readable JSON
slawatch tickets.json --html board.html   # self-contained HTML dashboard
slawatch tickets.json --now 2026-06-01T15:00:00   # evaluate as of a past/future time
slawatch tickets.json --start-hour 8 --end-hour 18   # custom business hours
# [BREACH] INC1       P1  score 100.0   300.0% used  240m over   breach 2026-06-01 11:00
# [  RISK] REQ2       P4  score  42.5    80.0% used   120m left  breach 2026-06-01 17:30
```

Exit code is **1** if any ticket has already breached (a ready-made CI / monitoring gate), **0** if all clear, **2** on a read/parse error. `tickets.json` is a list — or `{"tickets": [...]}` — of `{id, priority, opened_at, sla_minutes, state?, assigned?}` objects with ISO 8601 `opened_at`.

## What makes it accurate

- **`business_minutes_between()`** — elapsed time honoring a configurable work week (default 9–17, Mon–Fri). A ticket opened Friday at 4pm has used *one* business hour by Monday at 9am, not 65.
- **`add_business_minutes()`** — the exact inverse: given an open time and an SLA budget, it walks forward through business hours to the **predicted breach time**. Round-trips perfectly with `business_minutes_between()` (property-tested).
- **Risk score (0–100)** — driven by the share of the SLA budget consumed, weighted by priority, with a bump for **unassigned** tickets so nothing falls through the cracks.
- **Status bands** — `ok` → `at_risk` (≥70%) → `critical` (≥90%) → `breached`.
- **HTML dashboard** — `render_html()` emits a self-contained at-risk board with a predicted-breach column.
- **`load_tickets()`** — parse a JSON list (or `{"tickets": [...]}`) straight into `Ticket` objects.

## Use it as a library

```python
from datetime import datetime
from slawatch import Ticket, rank, render_html

tickets = [
    Ticket("INC0481", priority=1, opened_at=datetime(2026,6,1,9,0), sla_minutes=120),
    Ticket("REQ1190", priority=2, opened_at=datetime(2026,6,1,9,0), sla_minutes=300, assigned=False),
]

for a in rank(tickets, now=datetime(2026,6,1,15,0)):
    print(a.ticket_id, a.status, f"{a.pct_used}% used", "breach", a.breach_at)

open("dashboard.html", "w").write(render_html(rank(tickets, datetime(2026,6,1,15,0))))
```

## Development

```bash
pip install -e .[dev]
python -m pytest -q   # 26 tests
```

## License

MIT
