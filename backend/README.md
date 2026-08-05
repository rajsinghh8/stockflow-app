# StackFlow-Backend (StockFlow)

FastAPI backend for a small-retailer inventory and order-management system. It supports JWT authentication, role-aware authorization, products, discount codes, stock-safe ordering, order lifecycle transitions, returns/restocking, low-stock visibility, and admin sales reports.

## Setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python3 seed.py
chmod +x ./start.sh && PORT=57137 bash ./start.sh
```

The service runs on port `57137`.

## Environment

Use `.env_1647722f-3c54-46eb-956c-fc9f2595719b` (not `.env`). Key variables:

- `DATABASE_URL=postgresql+asyncpg://myuser:mypassword@localhost:5432/gen_6bb7fd38ae`
- `SECRET_KEY`
- `JWT_ALGORITHM=HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES=30`
- `PORT=57137`

## Endpoints

- `GET /health`
- `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`
- `POST/GET/PATCH/DELETE /api/v1/products`, `GET /api/v1/products/low-stock`
- `POST/GET/PATCH/DELETE /api/v1/discount-codes`
- `POST/GET /api/v1/orders`, `GET /api/v1/orders/{id}`, `POST /api/v1/orders/{id}/pay`, `PATCH /api/v1/orders/{id}/status`, `POST/DELETE /api/v1/orders/{id}/cancel`
- `POST/GET/PATCH/DELETE /api/v1/returns`
- `GET /api/v1/reports/sales`

## Business Rules

- Prices use `Decimal`/PostgreSQL `NUMERIC(12,2)` to avoid floating-point drift.
- Order creation locks product rows with `SELECT ... FOR UPDATE` and decrements stock in the same transaction to prevent overselling.
- Deactivated products are hidden from the active catalog but preserved for historical order line items.
- Customers can only see/action their own orders and returns.
- Staff/admins manage fulfillment and returns; admins manage catalog, discounts, and reports.

## Tests

```bash
pytest tests/ -v --tb=short
```

Tests use `httpx.AsyncClient` with ASGI transport and a real PostgreSQL test database named by appending `_test` to the configured database.

## Docker

```bash
docker compose up --build
```

## Tree

```text
app/
  core/
  routers/
  database.py
  models.py
  schemas.py
  main.py
tests/
seed.py
requirements.txt
start.sh
start.bat
Dockerfile
docker-compose.yml
Makefile
```
