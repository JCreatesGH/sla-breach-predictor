from datetime import datetime
from slawatch import load_tickets, assess, BusinessHours


def test_loads_from_list():
    rows = [{"id": "INC1", "priority": 1, "opened_at": "2026-06-01T09:00:00", "sla_minutes": 120}]
    tickets = load_tickets(rows)
    assert len(tickets) == 1
    t = tickets[0]
    assert t.id == "INC1" and t.priority == 1 and t.sla_minutes == 120
    assert t.opened_at == datetime(2026, 6, 1, 9, 0)
    assert t.state == "open" and t.assigned is True


def test_loads_from_wrapped_object():
    data = {"tickets": [{"id": "REQ2", "opened_at": "2026-06-01T09:00:00",
                         "sla_minutes": 300, "assigned": False, "state": "open"}]}
    tickets = load_tickets(data)
    assert tickets[0].id == "REQ2" and tickets[0].assigned is False
    assert tickets[0].priority == 3   # default


def test_loaded_ticket_feeds_assess():
    tickets = load_tickets([{"id": "INC9", "priority": 1,
                             "opened_at": "2026-06-01T09:00:00", "sla_minutes": 120}])
    a = assess(tickets[0], datetime(2026, 6, 1, 15, 0), BusinessHours())
    assert a.ticket_id == "INC9" and a.breached
