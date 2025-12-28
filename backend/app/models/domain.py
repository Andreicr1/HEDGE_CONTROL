import json
from datetime import datetime, date
from enum import Enum as PyEnum

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column

from app.database import Base


class RoleName(PyEnum):
    admin = "admin"
    compras = "compras"
    vendas = "vendas"
    financeiro = "financeiro"


class OrderStatus(PyEnum):
    draft = "draft"
    submitted = "submitted"
    hedged = "hedged"
    settled = "settled"


class HedgeStatus(PyEnum):
    planned = "planned"
    rfq = "rfq"
    executed = "executed"
    closed = "closed"


class HedgeType(PyEnum):
    purchase = "purchase"
    sale = "sale"


class HedgeSide(PyEnum):
    buy = "buy"
    sell = "sell"


class RfqStatus(PyEnum):
    draft = "draft"
    sent = "sent"
    quoted = "quoted"
    awarded = "awarded"
    expired = "expired"
    failed = "failed"


class RfqType(PyEnum):
    hedge_buy = "hedge_buy"
    hedge_sell = "hedge_sell"


class MarketObjectType(PyEnum):
    hedge = "hedge"
    po = "po"
    so = "so"
    portfolio = "portfolio"


class SendStatus(PyEnum):
    queued = "queued"
    sent = "sent"
    delivered = "delivered"
    read = "read"
    failed = "failed"


class WarehouseLocation(Base):
    __tablename__ = "warehouse_locations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    purchase_orders = relationship("PurchaseOrder", back_populates="location")
    sales_orders = relationship("SalesOrder", back_populates="location")


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[RoleName] = mapped_column(Enum(RoleName), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(255))

    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    role = relationship("Role", back_populates="users")


class Supplier(Base):
    __tablename__ = "suppliers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    country: Mapped[str | None] = mapped_column(String(64))
    contact: Mapped[str | None] = mapped_column(String(255))

    purchase_orders = relationship("PurchaseOrder", back_populates="supplier")


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    country: Mapped[str | None] = mapped_column(String(64))
    contact: Mapped[str | None] = mapped_column(String(255))

    sales_orders = relationship("SalesOrder", back_populates="customer")


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    quantity_tons: Mapped[float] = mapped_column(Float, nullable=False)
    aluminum_type: Mapped[str] = mapped_column(String(120), nullable=False)
    expected_delivery_date: Mapped[datetime | None] = mapped_column(Date)
    expected_payment_date: Mapped[datetime | None] = mapped_column(Date)
    payment_terms: Mapped[str | None] = mapped_column(String(255))
    currency: Mapped[str] = mapped_column(String(8), default="USD")
    notes: Mapped[str | None] = mapped_column(Text)
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus), default=OrderStatus.draft)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    location_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_locations.id"), nullable=True)
    avg_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    arrival_date: Mapped[date | None] = mapped_column(Date)

    supplier = relationship("Supplier", back_populates="purchase_orders")
    hedges = relationship("HedgeTrade", back_populates="purchase_order")
    linked_sales = relationship("SoPoLink", back_populates="purchase_order")
    location = relationship("WarehouseLocation", back_populates="purchase_orders")


class SalesOrder(Base):
    __tablename__ = "sales_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)
    quantity_tons: Mapped[float] = mapped_column(Float, nullable=False)
    aluminum_type: Mapped[str] = mapped_column(String(120), nullable=False)
    expected_delivery_date: Mapped[datetime | None] = mapped_column(Date)
    expected_receipt_date: Mapped[datetime | None] = mapped_column(Date)
    receipt_terms: Mapped[str | None] = mapped_column(String(255))
    currency: Mapped[str] = mapped_column(String(8), default="USD")
    notes: Mapped[str | None] = mapped_column(Text)
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus), default=OrderStatus.draft)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    location_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_locations.id"), nullable=True)

    customer = relationship("Customer", back_populates="sales_orders")
    hedges = relationship("HedgeTrade", back_populates="sales_order")
    linked_purchases = relationship("SoPoLink", back_populates="sales_order")
    location = relationship("WarehouseLocation", back_populates="sales_orders")


class SoPoLink(Base):
    __tablename__ = "so_po_links"
    __table_args__ = (
        UniqueConstraint("sales_order_id", "purchase_order_id", name="uq_so_po"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sales_order_id: Mapped[int] = mapped_column(ForeignKey("sales_orders.id"), nullable=False)
    purchase_order_id: Mapped[int] = mapped_column(ForeignKey("purchase_orders.id"), nullable=False)
    link_ratio: Mapped[float | None] = mapped_column(Float)

    sales_order = relationship("SalesOrder", back_populates="linked_purchases")
    purchase_order = relationship("PurchaseOrder", back_populates="linked_sales")


class HedgeTrade(Base):
    __tablename__ = "hedge_trades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hedge_type: Mapped[HedgeType] = mapped_column(Enum(HedgeType), nullable=False)
    side: Mapped[HedgeSide] = mapped_column(Enum(HedgeSide), nullable=False)
    lme_contract: Mapped[str] = mapped_column(String(32), nullable=False)
    contract_month: Mapped[str] = mapped_column(String(16), nullable=False)
    expiry_date: Mapped[datetime | None] = mapped_column(Date)
    lots: Mapped[int] = mapped_column(Integer, nullable=False)
    lot_size_tons: Mapped[float] = mapped_column(Float, default=25.0)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD")
    notional_tons: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[HedgeStatus] = mapped_column(Enum(HedgeStatus), default=HedgeStatus.planned)
    purchase_order_id: Mapped[int | None] = mapped_column(ForeignKey("purchase_orders.id"))
    sales_order_id: Mapped[int | None] = mapped_column(ForeignKey("sales_orders.id"))
    rfq_id: Mapped[int | None] = mapped_column(ForeignKey("rfqs.id"))
    executed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    purchase_order = relationship("PurchaseOrder", back_populates="hedges")
    sales_order = relationship("SalesOrder", back_populates="hedges")
    rfq = relationship("Rfq", back_populates="hedges")


class Rfq(Base):
    __tablename__ = "rfqs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rfq_type: Mapped[RfqType] = mapped_column(Enum(RfqType), nullable=False)
    reference_po_id: Mapped[int | None] = mapped_column(ForeignKey("purchase_orders.id"))
    reference_so_id: Mapped[int | None] = mapped_column(ForeignKey("sales_orders.id"))
    tenor_month: Mapped[str | None] = mapped_column(String(16))
    quantity_tons: Mapped[float] = mapped_column(Float, nullable=False)
    channel: Mapped[str] = mapped_column(String(32), default="api")
    status: Mapped[RfqStatus] = mapped_column(Enum(RfqStatus), default=RfqStatus.draft)
    message_text: Mapped[str | None] = mapped_column(Text)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    awarded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    hedges = relationship("HedgeTrade", back_populates="rfq")
    quotes = relationship("RfqQuote", back_populates="rfq")
    send_attempts = relationship("RfqSendAttempt", back_populates="rfq")
    audit_logs = relationship("AuditLog", back_populates="rfq")


class RfqQuote(Base):
    __tablename__ = "rfq_quotes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rfq_id: Mapped[int] = mapped_column(ForeignKey("rfqs.id"), nullable=False)
    provider: Mapped[str] = mapped_column(String(255), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    fee_bps: Mapped[float | None] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(8), default="USD")
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ranking_score: Mapped[float | None] = mapped_column(Float)
    selected: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    rfq = relationship("Rfq", back_populates="quotes")


class RfqSendAttempt(Base):
    __tablename__ = "rfq_send_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rfq_id: Mapped[int] = mapped_column(ForeignKey("rfqs.id"), nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[SendStatus] = mapped_column(Enum(SendStatus), default=SendStatus.queued, nullable=False)
    provider_message_id: Mapped[str | None] = mapped_column(String(128))
    error: Mapped[str | None] = mapped_column(Text)
    metadata_json: Mapped[str | None] = mapped_column(Text)
    idempotency_key: Mapped[str | None] = mapped_column(String(128))
    retry_of_attempt_id: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    rfq = relationship("Rfq", back_populates="send_attempts")

    @property
    def metadata_dict(self) -> dict:
        try:
            return json.loads(self.metadata_json or "{}")
        except json.JSONDecodeError:
            return {}


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    action: Mapped[str] = mapped_column(String(128), nullable=False)
    user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rfq_id: Mapped[int | None] = mapped_column(ForeignKey("rfqs.id"))
    payload_json: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    rfq = relationship("Rfq", back_populates="audit_logs")


class Counterparty(Base):
    __tablename__ = "counterparties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    contact_email: Mapped[str | None] = mapped_column(String(255))
    contact_phone: Mapped[str | None] = mapped_column(String(64))
    preferred_channel: Mapped[str] = mapped_column(String(32), default="api")
    api_endpoint: Mapped[str | None] = mapped_column(String(512))
    api_headers_json: Mapped[str | None] = mapped_column(Text)
    credit_limit: Mapped[float | None] = mapped_column(Float)
    credit_limit_currency: Mapped[str | None] = mapped_column(String(8))
    credit_expiry: Mapped[datetime | None] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(Text)
    send_instructions: Mapped[str | None] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    @property
    def api_headers(self) -> dict:
        try:
            return json.loads(self.api_headers_json or "{}")
        except json.JSONDecodeError:
            return {}


class MarketPrice(Base):
    __tablename__ = "market_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    symbol: Mapped[str] = mapped_column(String(64), nullable=False)
    contract_month: Mapped[str | None] = mapped_column(String(16))
    price: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD")
    as_of: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    fx: Mapped[bool] = mapped_column(Boolean, default=False)

    __table_args__ = (
        UniqueConstraint("source", "symbol", "contract_month", "as_of", name="uq_market_price"),
    )


class MtmRecord(Base):
    __tablename__ = "mtm_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    as_of_date: Mapped[datetime] = mapped_column(Date, nullable=False)
    object_type: Mapped[MarketObjectType] = mapped_column(Enum(MarketObjectType), nullable=False)
    object_id: Mapped[int | None] = mapped_column(Integer)
    forward_price: Mapped[float | None] = mapped_column(Float)
    fx_rate: Mapped[float | None] = mapped_column(Float)
    mtm_value: Mapped[float] = mapped_column(Float, nullable=False)
    methodology: Mapped[str | None] = mapped_column(String(255))
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
