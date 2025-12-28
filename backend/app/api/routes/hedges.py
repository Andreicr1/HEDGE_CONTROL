from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app import models
from app.schemas import HedgeTradeCreate, HedgeTradeRead, HedgeStatusUpdate
from app.models.domain import HedgeType, HedgeSide, HedgeStatus
from app.api.deps import require_roles
from app.services.audit import audit_event

router = APIRouter(prefix="/hedges", tags=["hedges"])

ALLOWED_HEDGE_TRANSITIONS = {
    HedgeStatus.planned: {HedgeStatus.rfq, HedgeStatus.executed},
    HedgeStatus.rfq: {HedgeStatus.executed, HedgeStatus.closed},
    HedgeStatus.executed: {HedgeStatus.closed},
    HedgeStatus.closed: set(),
}


def _validate_order_link(payload: HedgeTradeCreate, db: Session):
    if payload.hedge_type == HedgeType.purchase:
        if not payload.purchase_order_id:
            raise HTTPException(status_code=400, detail="purchase_order_id is required")
        po = db.get(models.PurchaseOrder, payload.purchase_order_id)
        if not po:
            raise HTTPException(status_code=400, detail="Purchase Order not found")
        if payload.side != HedgeSide.buy:
            raise HTTPException(status_code=400, detail="Purchase hedge must be a buy")
        if po.status == models.OrderStatus.settled:
            raise HTTPException(status_code=400, detail="Cannot hedge a settled PO")
        if payload.notional_tons > po.quantity_tons * 1.1:
            raise HTTPException(status_code=400, detail="Notional tons exceeds PO quantity tolerance")
        existing_notional = (
            db.query(models.HedgeTrade)
            .filter(models.HedgeTrade.purchase_order_id == po.id)
            .with_entities(func.coalesce(func.sum(models.HedgeTrade.notional_tons), 0))
            .scalar()
        )
        if existing_notional + payload.notional_tons > po.quantity_tons * 1.1:
            raise HTTPException(
                status_code=400,
                detail="Aggregate hedge notional exceeds PO quantity tolerance",
            )
    if payload.hedge_type == HedgeType.sale:
        if not payload.sales_order_id:
            raise HTTPException(status_code=400, detail="sales_order_id is required")
        so = db.get(models.SalesOrder, payload.sales_order_id)
        if not so:
            raise HTTPException(status_code=400, detail="Sales Order not found")
        if payload.side != HedgeSide.sell:
            raise HTTPException(status_code=400, detail="Sale hedge must be a sell")
        if so.status == models.OrderStatus.settled:
            raise HTTPException(status_code=400, detail="Cannot hedge a settled SO")
        if payload.notional_tons > so.quantity_tons * 1.1:
            raise HTTPException(status_code=400, detail="Notional tons exceeds SO quantity tolerance")
        existing_notional = (
            db.query(models.HedgeTrade)
            .filter(models.HedgeTrade.sales_order_id == so.id)
            .with_entities(func.coalesce(func.sum(models.HedgeTrade.notional_tons), 0))
            .scalar()
        )
        if existing_notional + payload.notional_tons > so.quantity_tons * 1.1:
            raise HTTPException(
                status_code=400,
                detail="Aggregate hedge notional exceeds SO quantity tolerance",
            )


@router.post("", response_model=HedgeTradeRead, status_code=status.HTTP_201_CREATED)
def create_hedge_trade(
    payload: HedgeTradeCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro)),
):
    _validate_order_link(payload, db)

    hedge = models.HedgeTrade(
        hedge_type=payload.hedge_type,
        side=payload.side,
        lme_contract=payload.lme_contract,
        contract_month=payload.contract_month,
        expiry_date=payload.expiry_date,
        lots=payload.lots,
        lot_size_tons=payload.lot_size_tons,
        price=payload.price,
        currency=payload.currency,
        notional_tons=payload.notional_tons,
        purchase_order_id=payload.purchase_order_id,
        sales_order_id=payload.sales_order_id,
        rfq_id=payload.rfq_id,
        status=HedgeStatus.planned,
    )
    db.add(hedge)
    db.commit()
    db.refresh(hedge)
    audit_event("hedge.created", current_user.id, {"hedge_id": hedge.id, "type": hedge.hedge_type.value})
    return hedge


@router.get(
    "",
    response_model=List[HedgeTradeRead],
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro))],
)
def list_hedge_trades(db: Session = Depends(get_db)):
    return db.query(models.HedgeTrade).order_by(models.HedgeTrade.created_at.desc()).all()


@router.get(
    "/{hedge_id}",
    response_model=HedgeTradeRead,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro))],
)
def get_hedge_trade(hedge_id: int, db: Session = Depends(get_db)):
    hedge = db.get(models.HedgeTrade, hedge_id)
    if not hedge:
        raise HTTPException(status_code=404, detail="Hedge trade not found")
    return hedge


@router.post(
    "/{hedge_id}/status",
    response_model=HedgeTradeRead,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro))],
)
def update_hedge_status(
    hedge_id: int,
    payload: HedgeStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro)),
):
    hedge = db.get(models.HedgeTrade, hedge_id)
    if not hedge:
        raise HTTPException(status_code=404, detail="Hedge trade not found")

    allowed = ALLOWED_HEDGE_TRANSITIONS.get(hedge.status, set())
    if payload.status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Status change from {hedge.status.value} to {payload.status.value} is not allowed",
        )

    hedge.status = payload.status
    db.add(hedge)
    db.commit()
    db.refresh(hedge)
    audit_event("hedge.status_changed", current_user.id, {"hedge_id": hedge.id, "status": hedge.status.value})
    return hedge
