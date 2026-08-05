# Tests discount-code create, list, get, update, and deactivate endpoints.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import discount_payload, user_payload

async def admin_token(client):
    payload = user_payload('admin')
    await client.post('/api/v1/auth/register', json=payload)
    res = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    return res.json()['access_token']

async def create_discount(client):
    token = await admin_token(client)
    res = await client.post('/api/v1/discount-codes', json=discount_payload(), headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 201
    return res.json(), token

async def test_create_discount_code(client):
    data, _ = await create_discount(client)
    assert data['code']

async def test_list_discount_codes(client):
    _, token = await create_discount(client)
    res = await client.get('/api/v1/discount-codes', headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200

async def test_get_discount_code(client):
    data, token = await create_discount(client)
    res = await client.get(f"/api/v1/discount-codes/{data['id']}", headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200

async def test_update_discount_code(client):
    data, token = await create_discount(client)
    res = await client.patch(f"/api/v1/discount-codes/{data['id']}", json={'usage_limit': 10}, headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200
    assert res.json()['usage_limit'] == 10

async def test_delete_discount_code(client):
    data, token = await create_discount(client)
    res = await client.delete(f"/api/v1/discount-codes/{data['id']}", headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200
    assert res.json()['active'] is False
