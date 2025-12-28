from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import SalesOrderCreate, SalesOrderRead, SalesOrderStatusUpdate
from app.api.deps import require_roles
from app.services.audit import audit_event

router = APIRouter(prefix="/sales-orders", tags=["sales_orders"])

ALLOWED_SO_TRANSITIONS = {
    models.OrderStatus.draft: {models.OrderStatus.submitted},
    models.OrderStatus.submitted: {models.OrderStatus.hedged, models.OrderStatus.settled},
    models.OrderStatus.hedged: {models.OrderStatus.settled},
    models.OrderStatus.settled: set(),
}


@router.post("", response_model=SalesOrderRead, status_code=status.HTTP_201_CREATED)
def create_sales_order(
    payload: SalesOrderCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.vendas, models.RoleName.financeiro)),
):
    customer = db.get(models.Customer, payload.customer_id)
    if not customer:
        raise HTTPException(status_code=400, detail="Customer not found")

    so = models.SalesOrder(
        code=payload.code,
        customer_id=payload.customer_id,
        quantity_tons=payload.quantity_tons,
        aluminum_type=payload.aluminum_type,
        expected_delivery_date=payload.expected_delivery_date,
        expected_receipt_date=payload.expected_receipt_date,
        receipt_terms=payload.receipt_terms,
        currency=payload.currency,
        notes=payload.notes,
        location_id=payload.location_id,
        created_by=current_user.id,
        status=models.OrderStatus.submitted,
    )
    db.add(so)
    db.flush()  # get so.id for link table

    if payload.linked_purchase_order_ids:
        # prevent duplicate ids
        if len(set(payload.linked_purchase_order_ids)) != len(payload.linked_purchase_order_ids):
            raise HTTPException(status_code=400, detail="Duplicate PO ids in linked_purchase_order_ids")

        pos = (
            db.query(models.PurchaseOrder)
            .filter(models.PurchaseOrder.id.in_(payload.linked_purchase_order_ids))
            .all()
        )
        found_po_ids = {po.id for po in pos}
        missing = set(payload.linked_purchase_order_ids) - found_po_ids
        if missing:
            raise HTTPException(status_code=400, detail=f"POs not found: {sorted(missing)}")

        # disallow linking to settled POs
        settled = [po.id for po in pos if po.status == models.OrderStatus.settled]
        if settled:
            raise HTTPException(status_code=400, detail=f"Cannot link to settled POs: {sorted(settled)}")

        for po_id in payload.linked_purchase_order_ids:
            link = models.SoPoLink(sales_order_id=so.id, purchase_order_id=po_id, link_ratio=None)
            db.add(link)

    db.commit()
    db.refresh(so)
    audit_event("sales_order.created", current_user.id, {"so_id": so.id, "code": so.code})
    return so


@router.get(
    "",
    response_model=List[SalesOrderRead],
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.vendas, models.RoleName.financeiro))],
)
def list_sales_orders(db: Session = Depends(get_db)):
    return db.query(models.SalesOrder).order_by(models.SalesOrder.created_at.desc()).all()


@router.get(
    "/{so_id}",
    response_model=SalesOrderRead,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.vendas, models.RoleName.financeiro))],
)
def get_sales_order(so_id: int, db: Session = Depends(get_db)):
    so = db.get(models.SalesOrder, so_id)
    if not so:
        raise HTTPException(status_code=404, detail="Sales Order not found")
    return so


@router.post(
    "/{so_id}/status",
    response_model=SalesOrderRead,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.vendas, models.RoleName.financeiro))],
)
def update_sales_order_status(
    so_id: int,
    payload: SalesOrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.vendas, models.RoleName.financeiro)),
):
    so = db.get(models.SalesOrder, so_id)
    if not so:
        raise HTTPException(status_code=404, detail="Sales Order not found")

    allowed = ALLOWED_SO_TRANSITIONS.get(so.status, set())
    if payload.status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Status change from {so.status.value} to {payload.status.value} is not allowed",
        )

    so.status = payload.status
    db.add(so)
    db.commit()
    db.refresh(so)
    audit_event("sales_order.status_changed", current_user.id, {"so_id": so.id, "status": so.status.value})
    return so
