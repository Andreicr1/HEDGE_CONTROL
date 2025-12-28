from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import CounterpartyCreate, CounterpartyRead
from app.api.deps import require_roles
from app.services.audit import audit_event
import json

router = APIRouter(prefix="/counterparties", tags=["counterparties"])


@router.post("", response_model=CounterpartyRead, status_code=status.HTTP_201_CREATED)
def create_counterparty(
    payload: CounterpartyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro)),
):
    if db.query(models.Counterparty).filter(models.Counterparty.name == payload.name).first():
        raise HTTPException(status_code=400, detail="Counterparty already exists")
    cp = models.Counterparty(
        name=payload.name,
        contact_email=payload.contact_email,
        contact_phone=payload.contact_phone,
        preferred_channel=payload.preferred_channel,
        api_endpoint=payload.api_endpoint,
        api_headers_json=json.dumps(payload.api_headers or {}),
        credit_limit=payload.credit_limit,
        credit_limit_currency=payload.credit_limit_currency,
        credit_expiry=payload.credit_expiry,
        notes=payload.notes,
        send_instructions=payload.send_instructions,
        active=payload.active,
    )
    db.add(cp)
    db.commit()
    db.refresh(cp)
    audit_event("counterparty.created", current_user.id, {"counterparty_id": cp.id, "name": cp.name})
    return cp


@router.get(
    "",
    response_model=List[CounterpartyRead],
    dependencies=[Depends(require_roles(models.RoleName.admin, models.RoleName.financeiro))],
)
def list_counterparties(db: Session = Depends(get_db)):
    return db.query(models.Counterparty).order_by(models.Counterparty.name.asc()).all()
