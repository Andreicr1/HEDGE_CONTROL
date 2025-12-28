from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import SupplierCreate, SupplierRead
from app.api.deps import require_roles

router = APIRouter(prefix="/suppliers", tags=["suppliers"])


@router.post("", response_model=SupplierRead, status_code=status.HTTP_201_CREATED)
def create_supplier(
    payload: SupplierCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.compras, models.RoleName.financeiro)),
):
    if db.query(models.Supplier).filter(models.Supplier.name == payload.name).first():
        raise HTTPException(status_code=400, detail="Supplier already exists")
    sup = models.Supplier(name=payload.name, country=payload.country, contact=payload.contact)
    db.add(sup)
    db.commit()
    db.refresh(sup)
    return sup


@router.get("", response_model=List[SupplierRead], dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro, models.RoleName.compras, models.RoleName.vendas))])
def list_suppliers(db: Session = Depends(get_db)):
    return db.query(models.Supplier).all()
