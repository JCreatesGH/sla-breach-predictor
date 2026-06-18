from datetime import datetime
from slawatch import Ticket, assess, rank, risk_score, BusinessHours

BH = BusinessHours()
NOW = datetime(2026, 6, 1, 15, 0)   # Monday 15:00


def t(id, prio, opened_hour, sla, assigned=True, state="open"):
    return Ticket(id, prio, datetime(2026, 6, 1, opened_hour, 0), sla, state, assigned)


def test_breached_detected():
    a = assess(t("INC1", 1, 9, 120), NOW, BH)   # 6h elapsed vs 2h budget
    assert a.breached and a.status == "breached" and a.remaining < 0


def test_status_bands():
    assert assess(t("a", 3, 14, 120), NOW, BH).status == "ok"        # 1h/2h = 50%
    assert assess(t("b", 3, 11, 270), NOW, BH).status == "at_risk"   # 4h/4.5h ~ 89%? -> check
    crit = assess(t("c", 3, 9, 360), NOW, BH)                        # 6h/6h = 100%
    assert crit.status in ("critical", "breached")


def test_unassigned_raises_score():
    assigned = assess(t("x", 2, 11, 300, assigned=True), NOW, BH).score
    unassigned = assess(t("y", 2, 11, 300, assigned=False), NOW, BH).score
    assert unassigned > assigned


def test_priority_weights_score():
    assert risk_score(0.8, 1, False) > risk_score(0.8, 4, False)


def test_rank_orders_by_score_and_skips_resolved():
    tickets = [t("low", 4, 14, 600), t("hot", 1, 9, 120), t("done", 1, 9, 60, state="resolved")]
    ranked = rank(tickets, NOW, BH)
    assert [a.ticket_id for a in ranked][0] == "hot"
    assert all(a.ticket_id != "done" for a in ranked)


def test_breach_at_predicted():
    # Opened Mon 9:00 with a 120-min SLA -> breach at Mon 11:00.
    a = assess(t("INC1", 1, 9, 120), NOW, BH)
    assert a.breach_at == datetime(2026, 6, 1, 11, 0)
    assert a.to_dict()["breach_at"] == "2026-06-01T11:00:00"


def test_dashboard_html_renders():
    from slawatch.dashboard import render_html
    ranked = rank([t("hot", 1, 9, 120), t("calm", 4, 14, 600)], NOW, BH)
    html = render_html(ranked)
    assert "<table" in html and "hot" in html and "breached" in html
