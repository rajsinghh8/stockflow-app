# Tests product CRUD, catalog visibility, and low-stock endpoints.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import product_payload, user_payload

async def token(client, role):
    payload = user_payload(role)
    await client.post('/api/v1/auth/register', json=payload)
    res = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    return res.json()['access_token']

async def create_product(client):
    admin = await token(client, 'admin')
    res = await client.post('/api/v1/products', json=product_payload(), headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 201
    return res.json(), admin

async def test_create_product(client):
    data, _ = await create_product(client)
    assert data['sku']

async def test_list_products(client):
    await create_product(client)
    res = await client.get('/api/v1/products')
    assert res.status_code == 200
    assert isinstance(res.json(), list)

async def test_get_product(client):
    data, _ = await create_product(client)
    res = await client.get(f"/api/v1/products/{data['id']}")
    assert res.status_code == 200

async def test_update_product(client):
    data, admin = await create_product(client)
    res = await client.patch(f"/api/v1/products/{data['id']}", json={'quantity_in_stock': 2, 'low_stock_threshold': 5}, headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
    assert res.json()['quantity_in_stock'] == 2

async def test_delete_product(client):
    data, admin = await create_product(client)
    res = await client.delete(f"/api/v1/products/{data['id']}", headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
    assert res.json()['active'] is False

async def test_low_stock(client):
    data, admin = await create_product(client)
    await client.patch(f"/api/v1/products/{data['id']}", json={'quantity_in_stock': 1, 'low_stock_threshold': 5}, headers={'Authorization': f'Bearer {admin}'})
    res = await client.get('/api/v1/products/low-stock', headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
