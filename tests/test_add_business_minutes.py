from datetime import datetime
from slawatch import add_business_minutes, business_minutes_between, BusinessHours

BH = BusinessHours()  # 9-17 Mon-Fri


def test_same_day():
    # Mon 10:00 + 150 business min = 12:30
    assert add_business_minutes(datetime(2026, 6, 1, 10, 0), 150, BH) == datetime(2026, 6, 1, 12, 30)


def test_spans_overnight():
    # Mon 16:00 + 120 min = 1h Mon (16-17) + 1h Tue (9-10) = Tue 10:00
    assert add_business_minutes(datetime(2026, 6, 1, 16, 0), 120, BH) == datetime(2026, 6, 2, 10, 0)


def test_spans_weekend():
    # Fri 16:00 + 120 min = 1h Fri + 1h Mon = Mon 10:00 (Sat/Sun skipped)
    assert add_business_minutes(datetime(2026, 6, 5, 16, 0), 120, BH) == datetime(2026, 6, 8, 10, 0)


def test_before_hours_clamped_to_open():
    # Opened 7:00 (before hours) + 60 min starts the clock at 9:00 -> 10:00
    assert add_business_minutes(datetime(2026, 6, 1, 7, 0), 60, BH) == datetime(2026, 6, 1, 10, 0)


def test_zero_and_negative_return_start():
    s = datetime(2026, 6, 1, 10, 0)
    assert add_business_minutes(s, 0, BH) == s
    assert add_business_minutes(s, -30, BH) == s


def test_is_inverse_of_business_minutes_between():
    # The defining property: adding N business minutes then measuring them back gives N.
    for opened, sla in [
        (datetime(2026, 6, 1, 10, 0), 150),
        (datetime(2026, 6, 1, 16, 0), 120),
        (datetime(2026, 6, 5, 16, 0), 600),
        (datetime(2026, 6, 1, 9, 0), 2400),
    ]:
        breach = add_business_minutes(opened, sla, BH)
        assert business_minutes_between(opened, breach, BH) == sla
