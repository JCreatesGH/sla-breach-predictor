"""Breach-risk scoring."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import List
from .model import Ticket, BusinessHours, business_minutes_between


@dataclass
class Assessment:
    ticket_id: str
    priority: int
    elapsed: int
    budget: int
    remaining: int           # business minutes left (negative = already breached)
    pct_used: float
    score: float             # 0..100
    status: str              # breached | critical | at_risk | ok

    @property
    def breached(self) -> bool:
        return self.remaining < 0


def risk_score(pct_used: float, priority: int, unassigned: bool) -> float:
    """Higher = more urgent. Driven by % of SLA budget consumed, weighted by
    priority, with a bump for unassigned tickets."""
    base = min(pct_used, 1.5) * 60                 # 0..90
    prio_weight = {1: 1.3, 2: 1.15, 3: 1.0, 4: 0.85}.get(priority, 1.0)
    score = base * prio_weight
    if unassigned:
        score += 10
    return round(min(score, 100.0), 1)


def assess(ticket: Ticket, now: datetime, bh: BusinessHours = BusinessHours()) -> Assessment:
    elapsed = business_minutes_between(ticket.opened_at, now, bh)
    remaining = ticket.sla_minutes - elapsed
    pct = elapsed / ticket.sla_minutes if ticket.sla_minutes else 1.0
    score = risk_score(pct, ticket.priority, not ticket.assigned)
    if remaining < 0:
        status = "breached"
    elif pct >= 0.9:
        status = "critical"
    elif pct >= 0.7:
        status = "at_risk"
    else:
        status = "ok"
    return Assessment(ticket.id, ticket.priority, elapsed, ticket.sla_minutes,
                      remaining, round(pct * 100, 1), score, status)


def rank(tickets: List[Ticket], now: datetime, bh: BusinessHours = BusinessHours()) -> List[Assessment]:
    open_tickets = [t for t in tickets if t.state != "resolved"]
    out = [assess(t, now, bh) for t in open_tickets]
    out.sort(key=lambda a: -a.score)
    return out
