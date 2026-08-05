# Tests return request CRUD and staff processing with restocking.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import order_payload, product_payload, return_payload, user_payload

async def make_token(client, role):
    payload = user_payload(role)
    await client.post('/api/v1/auth/register', json=payload)
    res = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    return res.json()['access_token']

async def delivered_order(client):
    admin = await make_token(client, 'admin')
    customer = await make_token(client, 'customer')
    product_payload_data = product_payload()
    product = (await client.post('/api/v1/products', json=product_payload_data, headers={'Authorization': f'Bearer {admin}'})).json()
    order = (await client.post('/api/v1/orders', json=order_payload(product['id']), headers={'Authorization': f'Bearer {customer}'})).json()
    await client.post(f"/api/v1/orders/{order['id']}/pay", headers={'Authorization': f'Bearer {customer}'})
    for status in ['fulfilled', 'shipped', 'delivered']:
        res = await client.patch(f"/api/v1/orders/{order['id']}/status", json={'status': status}, headers={'Authorization': f'Bearer {admin}'})
        assert res.status_code == 200
    order = (await client.get(f"/api/v1/orders/{order['id']}", headers={'Authorization': f'Bearer {customer}'})).json()
    return order, customer, admin

async def create_return(client):
    order, customer, admin = await delivered_order(client)
    res = await client.post('/api/v1/returns', json=return_payload(order['id'], order['line_items'][0]['id']), headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 201
    return res.json(), customer, admin

async def test_create_return(client):
    data, _, _ = await create_return(client)
    assert data['status'] == 'requested'

async def test_list_returns(client):
    _, customer, _ = await create_return(client)
    res = await client.get('/api/v1/returns', headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200

async def test_get_return(client):
    data, customer, _ = await create_return(client)
    res = await client.get(f"/api/v1/returns/{data['id']}", headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200

async def test_update_return(client):
    data, _, admin = await create_return(client)
    res = await client.patch(f"/api/v1/returns/{data['id']}", json={'status': 'approved'}, headers={'Authorization': f'Bearer {admin}'})
    assert res.status_code == 200
    assert res.json()['restocked'] is True

async def test_delete_return(client):
    data, customer, _ = await create_return(client)
    res = await client.delete(f"/api/v1/returns/{data['id']}", headers={'Authorization': f'Bearer {customer}'})
    assert res.status_code == 200
    assert res.json()['status'] == 'rejected'
