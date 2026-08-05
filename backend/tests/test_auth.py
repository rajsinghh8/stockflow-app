# Tests authentication registration, login, current user, and invalid token flows.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import user_payload

async def test_register(client):
    response = await client.post('/api/v1/auth/register', json=user_payload())
    assert response.status_code == 201
    assert response.json()['email'].endswith('@example.com')

async def test_login_valid(client):
    payload = user_payload()
    await client.post('/api/v1/auth/register', json=payload)
    response = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    assert response.status_code == 200
    assert response.json()['access_token']

async def test_me(client):
    payload = user_payload()
    await client.post('/api/v1/auth/register', json=payload)
    login = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    token = login.json()['access_token']
    response = await client.get('/api/v1/auth/me', headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 200
    assert response.json()['email'] == payload['email']

async def test_invalid_token(client):
    response = await client.get('/api/v1/auth/me', headers={'Authorization': 'Bearer invalid'})
    assert response.status_code == 401

async def test_login_invalid(client):
    response = await client.post('/api/v1/auth/login', json={'email': 'missing@example.com', 'password': 'badpass123'})
    assert response.status_code == 401
