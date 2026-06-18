"""Command-line interface for slawatch.

Read a tickets JSON file, rank the open tickets by SLA-breach risk, and print a
human report (default), machine-readable JSON (``--json``), or a self-contained
HTML dashboard (``--html FILE``). Each row includes the *predicted breach time*
— the wall-clock moment the SLA runs out, computed in business hours.

Exit codes: 0 = nothing breached, 1 = at least one ticket already breached
(useful as a CI / monitoring gate), 2 = could not read or parse the input.
"""
from __future__ import annotations
import argparse
import json
import sys
from datetime import datetime

from .model import BusinessHours, load_tickets
from .predict import rank
from .dashboard import render_html

_STATUS_TAG = {"breached": "BREACH", "critical": "CRIT", "at_risk": "RISK", "ok": "ok"}


def _parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="slawatch",
        description="Rank support tickets by SLA-breach risk and predict breach times.",
    )
    p.add_argument("tickets", help="path to a tickets JSON file (list, or {\"tickets\": [...]})")
    p.add_argument("--now", metavar="ISO", help="evaluate as of this ISO 8601 time (default: now)")
    p.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    p.add_argument("--html", metavar="FILE", help="write a self-contained HTML dashboard to FILE")
    p.add_argument("--start-hour", type=int, default=9, help="business day start hour (default 9)")
    p.add_argument("--end-hour", type=int, default=17, help="business day end hour (default 17)")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = _parse_args(argv)
    try:
        with open(args.tickets, encoding="utf-8") as fh:
            data = json.load(fh)
        tickets = load_tickets(data)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"slawatch: cannot read {args.tickets}: {exc}", file=sys.stderr)
        return 2

    now = datetime.fromisoformat(args.now) if args.now else datetime.now()
    bh = BusinessHours(start_hour=args.start_hour, end_hour=args.end_hour)
    assessments = rank(tickets, now, bh)

    if args.html:
        try:
            with open(args.html, "w", encoding="utf-8") as fh:
                fh.write(render_html(assessments))
        except OSError as exc:
            print(f"slawatch: cannot write {args.html}: {exc}", file=sys.stderr)
            return 2

    if args.json:
        print(json.dumps([a.to_dict() for a in assessments], indent=2))
    else:
        if not assessments:
            print("No open tickets.")
        for a in assessments:
            tag = _STATUS_TAG.get(a.status, a.status)
            rem = f"{a.remaining}m left" if a.remaining >= 0 else f"{abs(a.remaining)}m over"
            breach = a.breach_at.strftime("%Y-%m-%d %H:%M")
            print(f"[{tag:>6}] {a.ticket_id:<10} P{a.priority}  "
                  f"score {a.score:>5}  {a.pct_used:>5}% used  {rem:<12} breach {breach}")
        breached = sum(1 for a in assessments if a.breached)
        if not args.html:
            print(f"\n{len(assessments)} open · {breached} breached", file=sys.stderr)

    return 1 if any(a.breached for a in assessments) else 0


if __name__ == "__main__":
    raise SystemExit(main())
