"""Render a list of Assessments as a self-contained HTML dashboard."""
from __future__ import annotations
from typing import List
from .predict import Assessment

_COLORS = {"breached": "#f85149", "critical": "#fb8500", "at_risk": "#d29922", "ok": "#3fb950"}


def render_html(assessments: List[Assessment], title: str = "SLA Watch") -> str:
    rows = []
    for a in assessments:
        c = _COLORS.get(a.status, "#888")
        width = min(a.pct_used, 100)
        rem = f"{a.remaining}m" if a.remaining >= 0 else f"-{abs(a.remaining)}m"
        breach = a.breach_at.strftime("%a %H:%M")
        rows.append(f"""<tr>
  <td><b>{a.ticket_id}</b></td><td>P{a.priority}</td>
  <td><div class="bar"><span style="width:{width}%;background:{c}"></span></div>{a.pct_used}%</td>
  <td>{rem}</td>
  <td><span class="pill" style="background:{c}">{a.status.replace('_',' ')}</span></td>
  <td>{breach}</td>
  <td>{a.score}</td></tr>""")
    return f"""<!doctype html><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:system-ui;background:#0d1117;color:#e6edf3;padding:24px}}
table{{border-collapse:collapse;width:100%}}td,th{{padding:8px 10px;text-align:left;border-bottom:1px solid #21262d}}
.bar{{display:inline-block;width:120px;height:8px;background:#21262d;border-radius:4px;overflow:hidden;margin-right:8px;vertical-align:middle}}
.bar span{{display:block;height:100%}}.pill{{padding:2px 8px;border-radius:10px;color:#04130d;font-size:.8rem}}</style>
<h2>{title}</h2><table><tr><th>Ticket</th><th>Prio</th><th>SLA used</th><th>Remaining</th><th>Status</th><th>Breaches</th><th>Score</th></tr>
{''.join(rows)}</table>"""
