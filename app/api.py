from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import engine
from app.models import Section, SectionStatus
from app.schemas import SectionOut, Status, StatusOut

router = APIRouter(prefix="/api", tags=["sections"])


def get_session():
    with Session(engine) as session:
        yield session


def _to_out(section: Section, status: SectionStatus | None) -> SectionOut:
    out = SectionOut.model_validate(section)
    out.current = StatusOut.model_validate(status) if status else None
    return out


def _query():
    return select(Section, SectionStatus).outerjoin(
        SectionStatus, SectionStatus.section_id == Section.id
    )


@router.get(
    "/sections",
    response_model=list[SectionOut],
    summary="List sections with their current status",
)
def list_sections(
    river: str | None = Query(None, description="Filter by river name"),
    status: Status | None = Query(None, description="Filter by current status"),
    session: Session = Depends(get_session),
):
    stmt = _query()
    if river:
        stmt = stmt.where(Section.river == river)
    if status:
        stmt = stmt.where(SectionStatus.status == status)
    stmt = stmt.order_by(Section.river, Section.name)
    return [_to_out(s, st) for s, st in session.execute(stmt).all()]


@router.get(
    "/sections/{section_id}",
    response_model=SectionOut,
    summary="One section with thresholds and current status",
    responses={404: {"description": "Section not found"}},
)
def get_section(section_id: int, session: Session = Depends(get_session)):
    row = session.execute(_query().where(Section.id == section_id)).first()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Section {section_id} not found")
    return _to_out(*row)


@router.get(
    "/sections/{section_id}/status",
    response_model=StatusOut,
    summary="Current status and trend of a section",
    responses={404: {"description": "Section not found, or no status computed yet"}},
)
def get_section_status(section_id: int, session: Session = Depends(get_session)):
    if session.get(Section, section_id) is None:
        raise HTTPException(status_code=404, detail=f"Section {section_id} not found")
    status = session.get(SectionStatus, section_id)
    if status is None:
        raise HTTPException(status_code=404, detail="No status computed for this section yet")
    return status