from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import engine
from app.models import Section

# DEMO VALUES ONLY. TODO: replace them with real thresholds from paddling sources.
SECTIONS = [
    {"river": "Soča", "name": "DEMO Log Čezsoški", "gauge_id": "8060"},
    {"river": "Soča", "name": "DEMO Kobarid", "gauge_id": "8080"},
    {"river": "Sava", "name": "DEMO Radovljica", "gauge_id": "3420"},
    {"river": "Sava", "name": "DEMO Litija", "gauge_id": "3660"},
    {"river": "Savinja", "name": "DEMO Solčava", "gauge_id": "6020"},
    {"river": "Kolpa", "name": "DEMO Petrina", "gauge_id": "4820"},
]
DEMO_THRESHOLDS = {"min_runnable_cm": 50.0, "high_cm": 150.0, "dangerous_cm": 250.0}


def seed() -> int:
    added = 0
    with Session(engine) as session:
        for data in SECTIONS:
            exists = session.scalars(
                select(Section).where(
                    Section.gauge_id == data["gauge_id"], Section.name == data["name"]
                )
            ).first()
            if exists is None:
                session.add(Section(**data, **DEMO_THRESHOLDS))
                added += 1
        session.commit()
    return added


if __name__ == "__main__":
    print(f"{seed()} sections added")