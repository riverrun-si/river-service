import logging
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import TREND_TOLERANCE_CM
from app.db import engine
from app.events import publish_event
from app.models import Section, SectionStatus
from app.runnability import compute_status, compute_trend

log = logging.getLogger("uvicorn.error")


def handle_water_level(event: dict) -> int:
    """Process one waterlevel.updated event. Returns the number of status changes."""
    level = event.get("level_cm")
    if level is None:
        return 0  # no measurement, keep the last known state

    measured_at = datetime.fromisoformat(event["measured_at"])
    trend = compute_trend(level, event.get("previous_level_cm"), TREND_TOLERANCE_CM)
    changes = []

    with Session(engine) as session:
        sections = session.scalars(
            select(Section).where(Section.gauge_id == event["gauge_id"])
        ).all()
        for s in sections:
            status = compute_status(level, s.min_runnable_cm, s.high_cm, s.dangerous_cm)
            current = session.get(SectionStatus, s.id)
            if current is None:
                session.add(SectionStatus(
                    section_id=s.id, status=status, trend=trend,
                    level_cm=level, measured_at=measured_at,
                ))
                continue
            if measured_at <= current.measured_at:
                continue  # old or duplicate event
            old_status = current.status
            current.status = status
            current.trend = trend
            current.level_cm = level
            current.measured_at = measured_at
            if status != old_status:
                changes.append({
                    "section_id": s.id,
                    "river": s.river,
                    "name": s.name,
                    "old_status": old_status,
                    "new_status": status,
                    "trend": trend,
                    "level_cm": level,
                    "measured_at": event["measured_at"],
                })
        session.commit()

    for change in changes:
        try:
            publish_event("runnability.changed", change)
        except Exception:
            log.exception("Could not publish runnability.changed for section %s", change["section_id"])
    return len(changes)