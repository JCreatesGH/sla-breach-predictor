"""slawatch: rank support tickets by SLA breach risk."""
from .model import Ticket, business_minutes_between, BusinessHours
from .predict import risk_score, assess, Assessment, rank
from .dashboard import render_html
__all__ = ["Ticket", "BusinessHours", "business_minutes_between",
           "risk_score", "assess", "Assessment", "rank", "render_html"]
__version__ = "0.1.0"
