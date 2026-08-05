# Server Logs [Iteration 0]

## Platform — OS + python version
- OS: linux
- Python: Python 3.11.2

## Database
- Client URL  : postgresql+asyncpg://myuser:mypassword@localhost:5432/gen_6bb7fd38ae
- Fallback    : YES — substituted (original unreachable). DB name: gen_6bb7fd38ae. Log in server_logs.md.
- Resolved URL: postgresql+asyncpg://myuser:mypassword@localhost:5432/gen_6bb7fd38ae

## Test Runner — no live server needed
- pytest tests/ -v --tb=short  (tests use ASGI transport / TestClient — no HTTP server required)
- Real server boot: PASSED on http://localhost:57137/health using start.sh

## Files Generated / Modified
- /app/__init__.py — OK
- /app/database.py — OK
- /app/models.py — OK
- /app/schemas.py — OK
- /app/core/__init__.py — OK
- /app/core/security.py — OK
- /app/core/auth.py — OK
- /app/routers/__init__.py — OK
- /app/routers/auth.py — OK
- /app/routers/products.py — OK
- /app/routers/discount_codes.py — OK
- /app/routers/orders.py — OK
- /app/routers/returns.py — OK
- /app/routers/reports.py — OK
- /app/main.py — OK
- /seed.py — OK
- /requirements.txt — OK
- /.env_1647722f-3c54-46eb-956c-fc9f2595719b — OK
- /.env.example — OK
- /start.sh — OK
- /start.bat — OK
- /Dockerfile — OK
- /docker-compose.yml — OK
- /Makefile — OK
- /pytest.ini — OK; ASYNC LOOP FIXED: added asyncio_default_test_loop_scope=session
- /tests/__init__.py — OK
- /tests/conftest.py — OK
- /tests/utils/__init__.py — OK
- /tests/utils/factories.py — OK
- /tests/test_auth.py — OK
- /tests/test_products.py — OK
- /tests/test_discount_codes.py — OK
- /tests/test_orders.py — OK
- /tests/test_returns.py — OK
- /tests/test_reports.py — OK
- /README.md — OK
- /generate_project.py — OK

## API Test Results

| Test Function | Endpoint | Status | Expected Code | Notes |
|---|---|---:|---:|---|
| test_health | GET /health | PASSED | 200 | Real uvicorn boot verified on port 57137 |
| test_register | POST /api/v1/auth/register | PASSED | 201 | Registered user with JWT-compatible identity |
| test_login_valid | POST /api/v1/auth/login | PASSED | 200 | Valid credentials return bearer token |
| test_me | GET /api/v1/auth/me | PASSED | 200 | Bearer token returns current user |
| test_invalid_token | GET /api/v1/auth/me | PASSED | 401 | Invalid token rejected |
| test_login_invalid | POST /api/v1/auth/login | PASSED | 401 | Invalid credentials rejected |
| test_create_product | POST /api/v1/products | PASSED | 201 | Admin creates active product with precise price and stock |
| test_list_products | GET /api/v1/products | PASSED | 200 | Paginated active catalog listing |
| test_get_product | GET /api/v1/products/{product_id} | PASSED | 200 | Product detail returned |
| test_update_product | PATCH /api/v1/products/{product_id} | PASSED | 200 | Admin updates stock and threshold |
| test_delete_product | DELETE /api/v1/products/{product_id} | PASSED | 200 | Product deactivated, not hard-deleted |
| test_low_stock | GET /api/v1/products/low-stock | PASSED | 200 | Staff/admin low-stock listing |
| test_create_discount_code | POST /api/v1/discount-codes | PASSED | 201 | Admin creates valid future discount code |
| test_list_discount_codes | GET /api/v1/discount-codes | PASSED | 200 | Admin lists discount codes |
| test_get_discount_code | GET /api/v1/discount-codes/{discount_id} | PASSED | 200 | Discount detail returned |
| test_update_discount_code | PATCH /api/v1/discount-codes/{discount_id} | PASSED | 200 | Usage limit updated |
| test_delete_discount_code | DELETE /api/v1/discount-codes/{discount_id} | PASSED | 200 | Discount deactivated |
| test_create_order | POST /api/v1/orders | PASSED | 201 | Product row locked; stock decremented; line items saved |
| test_list_orders | GET /api/v1/orders | PASSED | 200 | Customer sees own paginated orders |
| test_get_order | GET /api/v1/orders/{order_id} | PASSED | 200 | Ownership protected detail returned |
| test_update_order_status | PATCH /api/v1/orders/{order_id}/status | PASSED | 200 | Staff/admin lifecycle transition succeeds |
| test_delete_order | DELETE /api/v1/orders/{order_id} | PASSED | 200 | Pending order cancelled and stock restored |
| test_oversell_rejected | POST /api/v1/orders | PASSED | 409 | Insufficient stock rejected before oversell |
| test_create_return | POST /api/v1/returns | PASSED | 201 | Delivered order return request created |
| test_list_returns | GET /api/v1/returns | PASSED | 200 | Customer sees own returns |
| test_get_return | GET /api/v1/returns/{return_id} | PASSED | 200 | Return detail returned |
| test_update_return | PATCH /api/v1/returns/{return_id} | PASSED | 200 | Staff approval processes restock |
| test_delete_return | DELETE /api/v1/returns/{return_id} | PASSED | 200 | Requested return withdrawn/rejected |
| test_sales_report | GET /api/v1/reports/sales | PASSED | 200 | Admin report includes revenue, best sellers, low stock |

## Errors Fixed This Iteration
1. /pytest.ini → pytest-asyncio used function-scoped test loops with session-scoped async fixtures, causing asyncpg “Future attached to a different loop” teardown errors → added `asyncio_default_test_loop_scope = session`.
