from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import CustomerCreate, CustomerRead
from app.api.deps import require_roles
from app.services.audit import audit_event

router = APIRouter(prefix="/customers", tags=["customers"])


@router.post("", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(
        require_roles(models.RoleName.admin, models.RoleName.vendas, models.RoleName.financeiro)
    ),
):
    if db.query(models.Customer).filter(models.Customer.name == payload.name).first():
        raise HTTPException(status_code=400, detail="Customer already exists")
    cust = models.Customer(name=payload.name, country=payload.country, contact=payload.contact)
    db.add(cust)
    db.commit()
    db.refresh(cust)
    audit_event("customer.created", current_user.id, {"customer_id": cust.id, "name": cust.name})
    return cust


@router.get(
    "",
    response_model=List[CustomerRead],
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.vendas, models.RoleName.financeiro, models.RoleName.compras))],
)
def list_customers(db: Session = Depends(get_db)):
    return db.query(models.Customer).all()
