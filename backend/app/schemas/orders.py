from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from app.models.domain import (
    OrderStatus,
    HedgeStatus,
    HedgeType,
    HedgeSide,
    RfqStatus,
    RfqType,
)
from app.schemas.rfq_preview import RfqPreviewRequest
from app.schemas.rfq_attempt import RfqSendAttemptRead


class SupplierCreate(BaseModel):
    name: str
    country: Optional[str] = None
    contact: Optional[str] = None


class SupplierRead(BaseModel):
    id: int
    name: str
    country: Optional[str] = None
    contact: Optional[str] = None

    class Config:
        orm_mode = True


class CustomerCreate(BaseModel):
    name: str
    country: Optional[str] = None
    contact: Optional[str] = None


class CustomerRead(BaseModel):
    id: int
    name: str
    country: Optional[str] = None
    contact: Optional[str] = None

    class Config:
        orm_mode = True


class PurchaseOrderBase(BaseModel):
    code: str = Field(..., description="Internal PO code")
    supplier_id: int
    quantity_tons: float
    aluminum_type: str
    expected_delivery_date: Optional[date]
    expected_payment_date: Optional[date]
    payment_terms: Optional[str]
    currency: str = "USD"
    notes: Optional[str]
    location_id: Optional[int] = None
    avg_cost: Optional[float] = None
    arrival_date: Optional[date] = None


class PurchaseOrderCreate(PurchaseOrderBase):
    pass


class PurchaseOrderStatusUpdate(BaseModel):
    status: OrderStatus


class PurchaseOrderRead(PurchaseOrderBase):
    id: int
    status: OrderStatus
    created_by: Optional[int]
    created_at: datetime

    class Config:
        orm_mode = True


class SalesOrderBase(BaseModel):
    code: str = Field(..., description="Internal SO code")
    customer_id: int
    quantity_tons: float
    aluminum_type: str
    expected_delivery_date: Optional[date]
    expected_receipt_date: Optional[date]
    receipt_terms: Optional[str]
    currency: str = "USD"
    notes: Optional[str]
    location_id: Optional[int] = None


class SalesOrderCreate(SalesOrderBase):
    linked_purchase_order_ids: Optional[List[int]] = Field(
        default=None, description="List of PO ids to link (optional)"
    )


class SalesOrderStatusUpdate(BaseModel):
    status: OrderStatus


class SalesOrderRead(SalesOrderBase):
    id: int
    status: OrderStatus
    created_by: Optional[int]
    created_at: datetime

    class Config:
        orm_mode = True


class HedgeTradeBase(BaseModel):
    hedge_type: HedgeType
    side: HedgeSide
    lme_contract: str
    contract_month: str
    expiry_date: Optional[date]
    lots: int
    lot_size_tons: float = 25.0
    price: float
    currency: str = "USD"
    notional_tons: float
    purchase_order_id: Optional[int]
    sales_order_id: Optional[int]
    rfq_id: Optional[int]


class HedgeTradeCreate(HedgeTradeBase):
    pass


class HedgeTradeRead(HedgeTradeBase):
    id: int
    status: HedgeStatus
    executed_at: Optional[datetime]
    created_at: datetime

    class Config:
        orm_mode = True


class HedgeStatusUpdate(BaseModel):
    status: HedgeStatus


class RfqBase(BaseModel):
    rfq_type: RfqType
    reference_po_id: Optional[int]
    reference_so_id: Optional[int]
    tenor_month: Optional[str]
    quantity_tons: float
    channel: str = "api"
    message_text: Optional[str] = Field(None, description="Optional RFQ message text")


class RfqCreate(RfqBase):
    generate_message: bool = Field(
        default=False, description="If true, generate RFQ text server-side using provided legs"
    )
    preview_payload: Optional[RfqPreviewRequest] = Field(
        default=None,
        description="Optional payload used to build message_text when generate_message=True",
    )


class RfqRead(RfqBase):
    id: int
    status: RfqStatus
    sent_at: Optional[datetime]
    awarded_at: Optional[datetime]
    created_by: Optional[int]
    created_at: datetime
    send_attempts: list[RfqSendAttemptRead] = []

    class Config:
        orm_mode = True


class RfqStatusUpdate(BaseModel):
    status: RfqStatus


class RfqQuoteBase(BaseModel):
    provider: str
    price: float
    fee_bps: Optional[float]
    currency: str = "USD"
    valid_until: Optional[datetime]
    ranking_score: Optional[float]
    selected: bool = False


class RfqQuoteCreate(RfqQuoteBase):
    rfq_id: int


class RfqQuoteRead(RfqQuoteBase):
    id: int
    rfq_id: int
    created_at: datetime

    class Config:
        orm_mode = True


class RfqDetail(RfqRead):
    quotes: list["RfqQuoteRead"] = []


class RfqQuoteSelect(BaseModel):
    quote_id: int
