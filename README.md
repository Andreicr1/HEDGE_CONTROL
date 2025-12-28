Hedge Control Platform
======================

Industrial aluminum trading and hedge management platform covering physical flows (PO/SO) and LME futures, with RFQ automation, MTM, and auditability.

Target Architecture
-------------------
- Frontend: Next.js or Vite React SPA for operator dashboards (Purchases, Sales, Finance), role-gated navigation, API-driven UI, minimal client-side math.
- Backend: Python FastAPI service layer with modular routers (RFQ, Hedge, Market Data, MTM, Orders), background tasks for RFQs/MTM, typed Pydantic contracts, OpenAPI docs by default.
- Data: PostgreSQL (Supabase-compatible) as the system-of-record, SQLAlchemy for ORM, alembic for migrations. Redis (future) for caching RFQ state/market snapshots.
- Integrations: Outbound connectors for LME/market-data vendors, banks/brokers (API/email/WhatsApp Business), and inbound webhooks for quotes or trade confirmations.
- Security/Governance: Role-based access (Admin/Compras/Vendas/Financeiro), audit tables and change history, API tokens/OAuth in front of FastAPI, structured logging.

Core Data Model (ERD excerpt)
-----------------------------
- users(id, email, name, password_hash, role_id, created_at, active)
- roles(id, name, description) — seeded with Admin, Compras, Vendas, Financeiro
- suppliers(id, name, country, contact)
- customers(id, name, country, contact)
- purchase_orders(id, code, supplier_id, quantity_tons, aluminum_type, expected_delivery_date, expected_payment_date, payment_terms, currency, notes, status, created_by)
- sales_orders(id, code, customer_id, quantity_tons, aluminum_type, expected_delivery_date, expected_receipt_date, receipt_terms, currency, notes, status, created_by)
- so_po_links(id, sales_order_id, purchase_order_id, link_ratio) — maps SOs to one or more POs
- hedge_trades(id, side[b|s], hedge_type[purchase|sale], lme_contract, contract_month, expiry_date, lots, lot_size_tons, price, currency, notional_tons, purchase_order_id?, sales_order_id?, status, executed_at, rfq_id?)
- rfqs(id, rfq_type[hedge_buy|hedge_sell], reference_po_id?, reference_so_id?, tenor_month, quantity_tons, status, channel[email|api|whatsapp], created_by)
- rfq_quotes(id, rfq_id, provider, price, fee_bps, currency, valid_until, ranking_score, selected)
- market_prices(id, source, symbol, contract_month, price, currency, as_of)
- mtm_records(id, as_of_date, object_type[hedge|po|so|portfolio], object_id, forward_price, fx_rate, mtm_value, methodology, computed_at)

Relationships
- PO ↔ Hedge: purchase_orders 1:N hedge_trades (hedge_type=purchase, side=buy).
- SO ↔ Hedge: sales_orders 1:N hedge_trades (hedge_type=sale, side=sell).
- SO ↔ PO: M:N via so_po_links.
- RFQ ↔ Hedge: rfqs 1:N rfq_quotes; rfq may feed hedge_trades once confirmed.
- MTM references any hedge/PO/SO via object_type/object_id for auditability.

Service Responsibilities
- Orders Service: manages POs/SOs, linkage, workflow, and validations.
- Hedge Service: creates hedge intents, links to POs/SOs, stores executions, and lifecycle.
- RFQ Service: generates RFQs from hedge intents, dispatches through connectors, ranks quotes, issues deal confirmations.
- Market Data Service: ingests vendor/LME prices, normalizes symbols, stores history.
- MTM Service: batch/adhoc MTM by hedge/PO/SO/portfolio; accounting exports.

Development Roadmap (v0 → v1)
1) Foundations: repo scaffolding, FastAPI app, auth/roles, DB migrations, core models (PO/SO/Hedge/RFQ).
2) Orders/Hedge basics: CRUD for PO/SO, link rules, hedge intents tied to orders, status workflow.
3) RFQ automation: RFQ creation from hedge intents, provider connectors (API/email/WhatsApp placeholders), quote ranking and confirmation.
4) Market data + MTM: ingestion endpoints, storage, MTM engine (backend), reporting endpoints.
5) Frontend dashboards: role-based navigation, PO/SO entry, hedge views, RFQ board, MTM panels.
6) Hardening: audit logs, notifications, performance tuning, infra-as-code, CI/CD, monitoring.

How to run (backend skeleton)
-----------------------------
- Prereqs: Python 3.11+, PostgreSQL (or Supabase). Create virtualenv.
- Install: `pip install -r backend/requirements.txt`
- Run migrations: `cd backend && alembic upgrade head`
- Start API: `uvicorn app.main:app --reload --app-dir backend`
- Env: set `DATABASE_URL` for PostgreSQL; defaults to local fallback in `config.py`.
- Docker compose (API + Postgres): `docker-compose up --build` (uses `.env.example` values by default).
- Dev dependencies/tests: `pip install -r backend/requirements-dev.txt` then `cd backend && pytest`.
- Tip: para isolar testes, defina `DATABASE_URL=sqlite:///./test.db` no shell antes de rodar `pytest` (ou ajuste para seu Postgres de teste).
- python-multipart adicionado para suprimir warning de upload/form parsing.
- Lint/format: `ruff .` e `black .` (config em `backend/pyproject.toml`).
- Webhook auth: defina `WEBHOOK_SECRET` para validar HMAC SHA256 em `/api/rfqs/webhook` (`X-Signature` + `X-Request-Timestamp`); `x-api-key` é mantido como fallback.

Auth/bootstrap
--------------
- Roles are seeded via migration (admin, compras, vendas, financeiro).
- Create the first admin: `POST /api/users` (open if no users exist; afterwards admin-only). Payload: `{"email": "...", "name": "...", "password": "...", "role_id": 1}`.
- Get token: `POST /api/auth/token` with form fields `username` (email) and `password`. Use returned bearer token for protected endpoints (RBAC hooks provided).
- RBAC guardrails: Compras/Financeiro/Admin for POs; Vendas/Financeiro/Admin for SOs; Financeiro/Admin for Hedges, RFQs, Market Data, and MTM; Admin-only for user listing and subsequent user creation.

New API surfaces
----------------
- Market data ingestion/list: `POST/GET /api/market-data`
- MTM storage/list: `POST/GET /api/mtm`
- MTM compute: `POST /api/mtm/compute` supports hedge/po/so/portfolio; optional `fx_symbol`, `pricing_source`, plus `haircut_pct`/`price_shift` for cenários.
- Market data Yahoo ingest: `POST /api/market-data/yahoo?symbols=LMEALI=LX&symbols=USDBRL=X` (marks `fx=True` para símbolos `=X`; `fx_only` força rejeição de símbolos non-FX).
- FX ingest dedicado: `POST /api/market-data/fx?symbols=USDBRL=X&pricing_source=yahoo` (marca `fx=True` sempre e permite rotular pricing_source).
- PowerShell exemplo (use `-Method`): `curl -Method POST "http://localhost:8000/api/market-data/yahoo?symbols=LMEALI=LX&symbols=USDBRL=X"`
- Audit hook placeholder logs to stdout; replace with DB sink in production.
- RFQ text engine: pure-Python generator matching legacy RFQ-Generator wording at `backend/app/services/rfq_engine.py` (deterministic, backend-friendly). You can wrap it with preview/create/send endpoints later.
- RFQ preview: `POST /api/rfqs/preview` accepts leg definitions and returns generated text. RFQ records now have optional `message_text` for storing the generated RFQ body.
- RFQ create can auto-generate text: send `generate_message=true` with `preview_payload` to `/api/rfqs`; message is stored in `message_text`.
- RFQ send/confirm stubs: `POST /api/rfqs/{id}/send` (status=sent, sent_at, idempotency_key support, retry_of_attempt_id) and `POST /api/rfqs/{id}/confirm` (selects quote, status=awarded, awarded_at, audit). Replace with real connectors (email/API/WhatsApp).
- RFQ send attempts: `POST /api/rfqs/{id}/send` creates an attempt row with status (queued/sent/failed/delivered/read), provider id/error, idempotency_key, retry linkage. List attempts via `GET /api/rfqs/{id}/send-attempts` or in RFQ detail/list. Update attempt status via `POST /api/rfqs/{id}/send-attempts/{attempt_id}/status`.
- RFQ detail now returns quotes and send attempts for a full view (`GET /api/rfqs/{id}`).
- RFQ send uses a stub connector that returns a provider_message_id; replace with real channel-specific implementations under `app/services/rfq_sender.py`.
- Webhook-style status update: `POST /api/rfqs/webhook` accepts `provider_message_id` + status to update attempts/RFQ status (deliver/read/failed) with HMAC validation.
- Hedge MTM stub: `POST /api/mtm/compute` currently supports hedge MTM only, using latest market price for the hedge's `lme_contract`.
- PO/SO validation tightened: created as submitted; hedges require linked order not settled and notional within 10% tolerance of order quantity.
- Status workflows: endpoints to change status with allowed transitions:
  - POs: `/api/purchase-orders/{id}/status` (draft→submitted→hedged→settled)
  - SOs: `/api/sales-orders/{id}/status` (draft→submitted→hedged→settled)
  - Hedges: `/api/hedges/{id}/status` (planned→rfq→executed→closed)
  - RFQs: `/api/rfqs/{id}/status` (draft→sent/failed→quoted/awarded/expired/failed)
  Transitions inválidas retornam 400; estados finais bloqueiam avanços.
- SO link rules: não permite IDs duplicados e não permite vincular a POs settled.
- Estoque: `/api/locations` para cadastrar/consultar depósitos; `/api/inventory` agora aceita filtros `product`, `location`, `arrival_start/end`, `min_available_tons` e export CSV (mesmos parâmetros + `export=csv`).
- Inbox/alertas: `/api/inbox/counts` retorna contadores de POs/SOs pendentes e RFQs draft/sent (para badges no header/inbox).
- RFQs: `/api/reports/rfq-export` consolida RFQs/tentativas/quotes por contraparte/período/status (JSON ou CSV via `format=csv`); `/api/rfqs/{id}/confirm` seleciona e marca a quote vencedora.

Workflow e regras de negócio (resumo)
-------------------------------------
- POs/SOs: criam com status `submitted`; transições válidas conforme acima; edições em estados finais devem ser evitadas.
- Hedges: exigem PO (side=buy) ou SO (side=sell); não permitem pedidos settled; tolerância de notional: 110% da quantidade; checagem de somatório de hedges já existentes.
- RFQs: referenciam PO/SO conforme tipo; status controlado via endpoint dedicado; tentativas de envio/confirmação mudam status conforme regras.
- RFQ send attempts: registros de envio com status (queued/sent/delivered/read/failed) e webhook para atualizar por provider_message_id.
- Auditoria: mutações principais registram eventos; auditoria persistida em tabela `audit_logs`.
- Audit logs: persisted in DB (`audit_logs` table) for all audit_event calls. Replace/extend with external log sinks as needed.

Next suggested flows
--------------------
- When creating an RFQ, generate text via `/api/rfqs/preview` and persist it in `message_text`.
- Extend with “send” connectors (email/API/WhatsApp) that dispatch `message_text` and record status/confirmation.
#   A l c a s t - H e d g e - C o n t r o l  
 