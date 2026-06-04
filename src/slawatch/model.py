"""Ticket model + business-hours elapsed time (the part everyone gets wrong)."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional


@dataclass(frozen=True)
class BusinessHours:
    start_hour: int = 9
    end_hour: int = 17
    workdays: tuple = (0, 1, 2, 3, 4)   # Mon-Fri

    def minutes_per_day(self) -> int:
        return (self.end_hour - self.start_hour) * 60


def business_minutes_between(start: datetime, end: datetime, bh: BusinessHours = BusinessHours()) -> int:
    """Elapsed *business* minutes between two datetimes, skipping nights/weekends."""
    if end <= start:
        return 0
    total = 0
    cursor = start
    while cursor < end:
        day_start = cursor.replace(hour=bh.start_hour, minute=0, second=0, microsecond=0)
        day_end = cursor.replace(hour=bh.end_hour, minute=0, second=0, microsecond=0)
        if cursor.weekday() in bh.workdays:
            window_start = max(cursor, day_start)
            window_end = min(end, day_end)
            if window_end > window_start:
                total += int((window_end - window_start).total_seconds() // 60)
        # advance to next day's start
        next_day = (cursor + timedelta(days=1)).replace(
            hour=bh.start_hour, minute=0, second=0, microsecond=0)
        cursor = next_day
    return total


@dataclass
class Ticket:
    id: str
    priority: int                 # 1 (highest) .. 4
    opened_at: datetime
    sla_minutes: int              # business-minute budget to resolve
    state: str = "open"           # open | resolved
    assigned: bool = True
