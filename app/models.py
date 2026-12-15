from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Section(Base):
    __tablename__ = "sections"

    id: Mapped[int] = mapped_column(primary_key=True)
    river: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    gauge_id: Mapped[str] = mapped_column(String, index=True)  # ARSO gauge, from hydro-service
    difficulty: Mapped[str | None] = mapped_column(String, nullable=True)
    put_in_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    put_in_lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    take_out_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    take_out_lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    min_runnable_cm: Mapped[float] = mapped_column(Float)  # below this: too low
    high_cm: Mapped[float] = mapped_column(Float)          # from here: high
    dangerous_cm: Mapped[float] = mapped_column(Float)     # from here: dangerous


class SectionStatus(Base):
    __tablename__ = "section_status"

    section_id: Mapped[int] = mapped_column(
        ForeignKey("sections.id", ondelete="CASCADE"), primary_key=True
    )
    status: Mapped[str] = mapped_column(String)  # too_low, runnable, high, dangerous
    trend: Mapped[str] = mapped_column(String)   # rising, steady, falling, unknown
    level_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))