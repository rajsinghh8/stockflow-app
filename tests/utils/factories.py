# Provides valid request payload factories for StackFlow tests.
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)

_counter = 0

def unique(prefix: str) -> str:
    global _counter
    _counter += 1
    return f'{prefix}-{_counter}'

def user_payload(role='customer'):
    email = f'{unique(role)}@example.com'
    return {'email': email, 'full_name': f'{role.title()} User', 'password': 'password123', 'role': role}

def product_payload():
    n = unique('sku')
    return {'name': f'Product {n}', 'sku': n.upper(), 'description': 'Test product', 'price': '10.00', 'quantity_in_stock': 10, 'low_stock_threshold': 3, 'active': True}

def discount_payload():
    return {'code': unique('SAVE').upper(), 'type': 'percentage', 'value': '10.00', 'expiration_date': (datetime.now(timezone.utc)+timedelta(days=7)).isoformat(), 'usage_limit': 5, 'active': True}

def order_payload(product_id, discount_code=None):
    payload = {'shipping_address': '123 Test Street, Test City', 'items': [{'product_id': str(product_id), 'quantity': 2}]}
    if discount_code:
        payload['discount_code'] = discount_code
    return payload

def return_payload(order_id, line_item_id):
    return {'order_id': str(order_id), 'reason': 'No longer needed', 'items': [{'order_line_item_id': str(line_item_id), 'quantity': 1}]}
