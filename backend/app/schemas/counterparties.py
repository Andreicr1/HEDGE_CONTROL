from datetime import date
from typing import Optional, Dict, Any

from pydantic import BaseModel, EmailStr


class CounterpartyCreate(BaseModel):
    name: str
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    preferred_channel: str = "api"
    api_endpoint: Optional[str] = None
    api_headers: Optional[Dict[str, Any]] = None
    credit_limit: Optional[float] = None
    credit_limit_currency: Optional[str] = None
    credit_expiry: Optional[date] = None
    notes: Optional[str] = None
    send_instructions: Optional[str] = None
    active: bool = True


class CounterpartyRead(BaseModel):
    id: int
    name: str
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    preferred_channel: str
    api_endpoint: Optional[str] = None
    api_headers: Optional[Dict[str, Any]] = None
    credit_limit: Optional[float] = None
    credit_limit_currency: Optional[str] = None
    credit_expiry: Optional[date] = None
    notes: Optional[str] = None
    send_instructions: Optional[str] = None
    active: bool

    class Config:
        orm_mode = True
