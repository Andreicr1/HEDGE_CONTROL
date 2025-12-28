from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.api.deps import require_roles
from app.database import get_db
from app.schemas import WarehouseLocationCreate, WarehouseLocationRead

router = APIRouter(prefix="/locations", tags=["locations"])


@router.post(
    "",
    response_model=WarehouseLocationRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro, models.RoleName.compras))],
)
def create_location(payload: WarehouseLocationCreate, db: Session = Depends(get_db)):
    existing = db.query(models.WarehouseLocation).filter(models.WarehouseLocation.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Location already exists")
    loc = models.WarehouseLocation(name=payload.name, active=payload.active)
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return loc


@router.get(
    "",
    response_model=List[WarehouseLocationRead],
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro, models.RoleName.compras, models.RoleName.vendas))],
)
def list_locations(db: Session = Depends(get_db)):
    return db.query(models.WarehouseLocation).order_by(models.WarehouseLocation.name.asc()).all()
