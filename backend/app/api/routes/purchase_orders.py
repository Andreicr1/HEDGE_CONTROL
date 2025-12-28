from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import PurchaseOrderCreate, PurchaseOrderRead, PurchaseOrderStatusUpdate
from app.api.deps import require_roles
from app.services.audit import audit_event

router = APIRouter(prefix="/purchase-orders", tags=["purchase_orders"])

ALLOWED_PO_TRANSITIONS = {
    models.OrderStatus.draft: {models.OrderStatus.submitted},
    models.OrderStatus.submitted: {models.OrderStatus.hedged, models.OrderStatus.settled},
    models.OrderStatus.hedged: {models.OrderStatus.settled},
    models.OrderStatus.settled: set(),
}

@router.post(
    "",
    response_model=PurchaseOrderRead,
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_order(
    payload: PurchaseOrderCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.compras, models.RoleName.financeiro)),
):
    supplier = db.get(models.Supplier, payload.supplier_id)
    if not supplier:
        raise HTTPException(status_code=400, detail="Supplier not found")

    po = models.PurchaseOrder(
        code=payload.code,
        supplier_id=payload.supplier_id,
        quantity_tons=payload.quantity_tons,
        aluminum_type=payload.aluminum_type,
        expected_delivery_date=payload.expected_delivery_date,
        expected_payment_date=payload.expected_payment_date,
        payment_terms=payload.payment_terms,
        currency=payload.currency,
        notes=payload.notes,
        location_id=payload.location_id,
        avg_cost=payload.avg_cost,
        arrival_date=payload.arrival_date,
        created_by=current_user.id,
        status=models.OrderStatus.submitted,
    )
    db.add(po)
    db.commit()
    db.refresh(po)
    audit_event("purchase_order.created", current_user.id, {"po_id": po.id, "code": po.code})
    return po


@router.get(
    "",
    response_model=List[PurchaseOrderRead],
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.compras, models.RoleName.financeiro))],
)
def list_purchase_orders(db: Session = Depends(get_db)):
    return db.query(models.PurchaseOrder).order_by(models.PurchaseOrder.created_at.desc()).all()


@router.get(
    "/{po_id}",
    response_model=PurchaseOrderRead,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.compras, models.RoleName.financeiro))],
)
def get_purchase_order(po_id: int, db: Session = Depends(get_db)):
    po = db.get(models.PurchaseOrder, po_id)
    if not po:
        raise HTTPException(status_code=404, detail="Purchase Order not found")
    return po


@router.post(
    "/{po_id}/status",
    response_model=PurchaseOrderRead,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.compras, models.RoleName.financeiro))],
)
def update_purchase_order_status(
    po_id: int,
    payload: PurchaseOrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.compras, models.RoleName.financeiro)),
):
    po = db.get(models.PurchaseOrder, po_id)
    if not po:
        raise HTTPException(status_code=404, detail="Purchase Order not found")

    allowed = ALLOWED_PO_TRANSITIONS.get(po.status, set())
    if payload.status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Status change from {po.status.value} to {payload.status.value} is not allowed",
        )

    po.status = payload.status
    db.add(po)
    db.commit()
    db.refresh(po)
    audit_event("purchase_order.status_changed", current_user.id, {"po_id": po.id, "status": po.status.value})
    return po
