from fastapi import APIRouter

from app.api.routes import (
    health,
    purchase_orders,
    sales_orders,
    hedges,
    rfqs,
    auth,
    users,
    market_data,
    mtm,
    rfq_send,
    rfq_webhook,
    suppliers,
    customers,
    inventory,
    counterparties,
    reports,
    inbox,
    locations,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(purchase_orders.router)
api_router.include_router(sales_orders.router)
api_router.include_router(hedges.router)
api_router.include_router(rfqs.router)
api_router.include_router(users.router)
api_router.include_router(auth.router)
api_router.include_router(market_data.router)
api_router.include_router(mtm.router)
api_router.include_router(rfq_send.router)
api_router.include_router(rfq_webhook.router)
api_router.include_router(suppliers.router)
api_router.include_router(customers.router)
api_router.include_router(inventory.router)
api_router.include_router(counterparties.router)
api_router.include_router(reports.router)
api_router.include_router(inbox.router)
api_router.include_router(locations.router)
