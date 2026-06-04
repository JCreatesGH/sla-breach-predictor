from datetime import datetime
from slawatch import business_minutes_between, BusinessHours

BH = BusinessHours()  # 9-17 Mon-Fri


def test_same_day():
    # 10:00 -> 12:30 = 150 min
    s = datetime(2026, 6, 1, 10, 0)   # Monday
    e = datetime(2026, 6, 1, 12, 30)
    assert business_minutes_between(s, e, BH) == 150


def test_skips_overnight():
    # Mon 16:00 -> Tue 10:00 = 1h Mon (16-17) + 1h Tue (9-10) = 120
    s = datetime(2026, 6, 1, 16, 0)
    e = datetime(2026, 6, 2, 10, 0)
    assert business_minutes_between(s, e, BH) == 120


def test_skips_weekend():
    # Fri 16:00 -> Mon 10:00 = 1h Fri + 1h Mon = 120 (Sat/Sun ignored)
    s = datetime(2026, 6, 5, 16, 0)   # Friday
    e = datetime(2026, 6, 8, 10, 0)   # Monday
    assert business_minutes_between(s, e, BH) == 120


def test_outside_hours_start():
    # opened 7:00 (before hours) -> 10:00 counts only 9-10 = 60
    s = datetime(2026, 6, 1, 7, 0)
    e = datetime(2026, 6, 1, 10, 0)
    assert business_minutes_between(s, e, BH) == 60


def test_negative_window():
    assert business_minutes_between(datetime(2026, 6, 1, 12, 0),
                                    datetime(2026, 6, 1, 10, 0), BH) == 0
