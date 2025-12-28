from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app import models
from app.schemas import (
    RfqCreate,
    RfqRead,
    RfqDetail,
    RfqQuoteCreate,
    RfqQuoteRead,
    RfqPreviewRequest,
    RfqPreviewResponse,
    RfqStatusUpdate,
)
from app.models.domain import RfqType, RfqStatus
from app.api.deps import require_roles
from app.services.audit import audit_event
from app.services import rfq_engine

router = APIRouter(prefix="/rfqs", tags=["rfqs"])

ALLOWED_RFQ_TRANSITIONS = {
    RfqStatus.draft: {RfqStatus.sent, RfqStatus.failed},
    RfqStatus.sent: {RfqStatus.quoted, RfqStatus.awarded, RfqStatus.expired, RfqStatus.failed},
    RfqStatus.quoted: {RfqStatus.awarded, RfqStatus.expired, RfqStatus.failed},
    RfqStatus.awarded: set(),
    RfqStatus.expired: set(),
    RfqStatus.failed: set(),
}


def _validate_rfq_refs(payload: RfqCreate, db: Session):
    if payload.rfq_type == RfqType.hedge_buy and not payload.reference_po_id:
        raise HTTPException(status_code=400, detail="reference_po_id is required for hedge_buy")
    if payload.rfq_type == RfqType.hedge_sell and not payload.reference_so_id:
        raise HTTPException(status_code=400, detail="reference_so_id is required for hedge_sell")

    if payload.reference_po_id:
        if not db.get(models.PurchaseOrder, payload.reference_po_id):
            raise HTTPException(status_code=400, detail="Purchase Order not found")
    if payload.reference_so_id:
        if not db.get(models.SalesOrder, payload.reference_so_id):
            raise HTTPException(status_code=400, detail="Sales Order not found")


@router.post("", response_model=RfqRead, status_code=status.HTTP_201_CREATED)
def create_rfq(
    payload: RfqCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro)),
):
    _validate_rfq_refs(payload, db)

    rfq = models.Rfq(
        rfq_type=payload.rfq_type,
        reference_po_id=payload.reference_po_id,
        reference_so_id=payload.reference_so_id,
        tenor_month=payload.tenor_month,
        quantity_tons=payload.quantity_tons,
        channel=payload.channel,
        status=RfqStatus.draft,
        created_by=current_user.id,
    )
    if payload.generate_message and payload.preview_payload:
        cal = rfq_engine.HolidayCalendar(payload.preview_payload.holidays or [])
        trade = rfq_engine.RfqTrade(
            trade_type=payload.preview_payload.trade_type,
            leg1=rfq_engine.Leg(**payload.preview_payload.leg1.dict()),
            leg2=rfq_engine.Leg(**payload.preview_payload.leg2.dict()) if payload.preview_payload.leg2 else None,
            sync_ppt=payload.preview_payload.sync_ppt,
        )
        rfq.message_text = rfq_engine.generate_rfq_text(
            trade=trade,
            cal=cal,
            company_header=payload.preview_payload.company_header,
            company_label_for_payoff=payload.preview_payload.company_label_for_payoff,
        )
    db.add(rfq)
    db.commit()
    db.refresh(rfq)
    audit_event("rfq.created", current_user.id, {"rfq_id": rfq.id, "type": rfq.rfq_type.value})
    return rfq


@router.get(
    "",
    response_model=List[RfqRead],
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro))],
)
def list_rfqs(db: Session = Depends(get_db)):
    return (
        db.query(models.Rfq)
        .options(
            selectinload(models.Rfq.send_attempts),
            selectinload(models.Rfq.quotes),
        )
        .order_by(models.Rfq.created_at.desc())
        .all()
    )


@router.get(
    "/{rfq_id}",
    response_model=RfqDetail,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro))],
)
def get_rfq(rfq_id: int, db: Session = Depends(get_db)):
    rfq = (
        db.query(models.Rfq)
        .options(
            selectinload(models.Rfq.send_attempts),
            selectinload(models.Rfq.quotes),
        )
        .filter(models.Rfq.id == rfq_id)
        .first()
    )
    if not rfq:
        raise HTTPException(status_code=404, detail="RFQ not found")
    return rfq


@router.post(
    "/{rfq_id}/quotes",
    response_model=RfqQuoteRead,
    status_code=status.HTTP_201_CREATED,
)
def add_rfq_quote(
    rfq_id: int,
    payload: RfqQuoteCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro)),
):
    rfq = db.get(models.Rfq, rfq_id)
    if not rfq:
        raise HTTPException(status_code=404, detail="RFQ not found")

    if payload.rfq_id != rfq_id:
        raise HTTPException(status_code=400, detail="rfq_id mismatch")

    quote = models.RfqQuote(
        rfq_id=rfq_id,
        provider=payload.provider,
        price=payload.price,
        fee_bps=payload.fee_bps,
        currency=payload.currency,
        valid_until=payload.valid_until,
        ranking_score=payload.ranking_score,
        selected=payload.selected,
    )
    db.add(quote)
    db.commit()
    db.refresh(quote)
    audit_event("rfq.quote_added", current_user.id, {"rfq_id": rfq_id, "quote_id": quote.id})
    return quote


@router.get(
    "/{rfq_id}/quotes",
    response_model=List[RfqQuoteRead],
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro))],
)
def list_rfq_quotes(rfq_id: int, db: Session = Depends(get_db)):
    rfq = db.get(models.Rfq, rfq_id)
    if not rfq:
        raise HTTPException(status_code=404, detail="RFQ not found")
    return (
        db.query(models.RfqQuote)
        .filter(models.RfqQuote.rfq_id == rfq_id)
        .order_by(models.RfqQuote.price.asc())
        .all()
    )


@router.post(
    "/{rfq_id}/status",
    response_model=RfqRead,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro))],
)
def update_rfq_status(
    rfq_id: int,
    payload: RfqStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro)),
):
    rfq = db.get(models.Rfq, rfq_id)
    if not rfq:
        raise HTTPException(status_code=404, detail="RFQ not found")

    allowed = ALLOWED_RFQ_TRANSITIONS.get(rfq.status, set())
    if payload.status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Status change from {rfq.status.value} to {payload.status.value} is not allowed",
        )

    rfq.status = payload.status
    db.add(rfq)
    db.commit()
    db.refresh(rfq)
    audit_event("rfq.status_changed", current_user.id, {"rfq_id": rfq.id, "status": rfq.status.value})
    return rfq


@router.post(
    "/preview",
    response_model=RfqPreviewResponse,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro))],
)
def preview_rfq_text(payload: RfqPreviewRequest):
    cal = rfq_engine.HolidayCalendar(payload.holidays or [])
    trade = rfq_engine.RfqTrade(
        trade_type=payload.trade_type,
        leg1=rfq_engine.Leg(**payload.leg1.dict()),
        leg2=rfq_engine.Leg(**payload.leg2.dict()) if payload.leg2 else None,
        sync_ppt=payload.sync_ppt,
    )
    text = rfq_engine.generate_rfq_text(
        trade=trade,
        cal=cal,
        company_header=payload.company_header,
        company_label_for_payoff=payload.company_label_for_payoff,
    )
    return RfqPreviewResponse(text=text)
