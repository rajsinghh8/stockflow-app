# Tests admin sales reporting endpoint.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
from tests.utils.factories import user_payload

async def test_sales_report(client):
    payload = user_payload('admin')
    await client.post('/api/v1/auth/register', json=payload)
    login = await client.post('/api/v1/auth/login', json={'email': payload['email'], 'password': payload['password']})
    token = login.json()['access_token']
    res = await client.get('/api/v1/reports/sales', headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200
    assert 'total_revenue' in res.json()
