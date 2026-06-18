"""slawatch: rank support tickets by SLA breach risk."""
from .model import (
    Ticket, BusinessHours, business_minutes_between, add_business_minutes, load_tickets,
)
from .predict import risk_score, assess, Assessment, rank
from .dashboard import render_html
__all__ = ["Ticket", "BusinessHours", "business_minutes_between", "add_business_minutes",
           "load_tickets", "risk_score", "assess", "Assessment", "rank", "render_html"]
__version__ = "0.2.0"
