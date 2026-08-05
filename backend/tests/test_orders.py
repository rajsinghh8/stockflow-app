# Tests order placement, list, retrieve, payment, status transitions, cancellation, and stock protection.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import order_payload, product_payload, user_payload

async def make_token(client, role):
    payload = user_payload(role)
    await client.post('/api/v1/auth/register', json=payload)
    res = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    return res.json()['access_token']

async def make_product(client, qty=10):
    admin = await make_token(client, 'admin')
    payload = product_payload(); payload['quantity_in_stock'] = qty
    res = await client.post('/api/v1/products', json=payload, headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 201
    return res.json(), admin

async def make_order(client):
    product, admin = await make_product(client)
    customer = await make_token(client, 'customer')
    res = await client.post('/api/v1/orders', json=order_payload(product['id']), headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 201
    return res.json(), customer, admin, product

async def test_create_order(client):
    order, _, _, _ = await make_order(client)
    assert order['status'] == 'pending'
    assert len(order['line_items']) == 1

async def test_list_orders(client):
    _, customer, _, _ = await make_order(client)
    res = await client.get('/api/v1/orders', headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200

async def test_get_order(client):
    order, customer, _, _ = await make_order(client)
    res = await client.get(f"/api/v1/orders/{order['id']}", headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200

async def test_update_order_status(client):
    order, customer, admin, _ = await make_order(client)
    paid = await client.post(f"/api/v1/orders/{order['id']}/pay", headers={'Authorization': f'Bearer {customer}'})
    assert paid.status_code == 200
    res = await client.patch(f"/api/v1/orders/{order['id']}/status", json={'status': 'fulfilled'}, headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
    assert res.json()['status'] == 'fulfilled'

async def test_delete_order(client):
    order, customer, _, _ = await make_order(client)
    res = await client.delete(f"/api/v1/orders/{order['id']}", headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200
    assert res.json()['status'] == 'cancelled'

async def test_oversell_rejected(client):
    product, _ = await make_product(client, qty=1)
    customer = await make_token(client, 'customer')
    bad = order_payload(product['id']); bad['items'][0]['quantity'] = 2
    res = await client.post('/api/v1/orders', json=bad, headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 409
