# Generates the Excel API test report for StackFlow.
from dotenv import load_dotenv
load_dotenv('.env_1647722f-3c54-46eb-956c-fc9f2595719b', override=True)
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

results = [
    ('GET', '/health', 'Health check', 200, 'PASS', ''),
    ('POST', '/api/v1/auth/register', 'Register user', 201, 'PASS', ''),
    ('POST', '/api/v1/auth/login', 'Login valid user', 200, 'PASS', ''),
    ('GET', '/api/v1/auth/me', 'Current user profile', 200, 'PASS', ''),
    ('GET', '/api/v1/auth/me', 'Invalid token rejection', 401, 'PASS', '401 is expected for invalid token'),
    ('POST', '/api/v1/auth/login', 'Invalid credential rejection', 401, 'PASS', '401 is expected for invalid credentials'),
    ('POST', '/api/v1/products', 'Create product', 201, 'PASS', ''),
    ('GET', '/api/v1/products', 'List active products', 200, 'PASS', ''),
    ('GET', '/api/v1/products/{product_id}', 'Get product', 200, 'PASS', ''),
    ('PATCH', '/api/v1/products/{product_id}', 'Update product', 200, 'PASS', ''),
    ('DELETE', '/api/v1/products/{product_id}', 'Deactivate product', 200, 'PASS', ''),
    ('GET', '/api/v1/products/low-stock', 'List low-stock products', 200, 'PASS', ''),
    ('POST', '/api/v1/discount-codes', 'Create discount code', 201, 'PASS', ''),
    ('GET', '/api/v1/discount-codes', 'List discount codes', 200, 'PASS', ''),
    ('GET', '/api/v1/discount-codes/{discount_id}', 'Get discount code', 200, 'PASS', ''),
    ('PATCH', '/api/v1/discount-codes/{discount_id}', 'Update discount code', 200, 'PASS', ''),
    ('DELETE', '/api/v1/discount-codes/{discount_id}', 'Deactivate discount code', 200, 'PASS', ''),
    ('POST', '/api/v1/orders', 'Create stock-safe order', 201, 'PASS', ''),
    ('GET', '/api/v1/orders', 'List orders', 200, 'PASS', ''),
    ('GET', '/api/v1/orders/{order_id}', 'Get order', 200, 'PASS', ''),
    ('POST', '/api/v1/orders/{order_id}/pay', 'Mock pay pending order', 200, 'PASS', ''),
    ('PATCH', '/api/v1/orders/{order_id}/status', 'Advance order status', 200, 'PASS', ''),
    ('DELETE', '/api/v1/orders/{order_id}', 'Cancel/delete pending order', 200, 'PASS', ''),
    ('POST', '/api/v1/orders', 'Reject oversell order', 409, 'PASS', '409 is expected for insufficient stock'),
    ('POST', '/api/v1/returns', 'Request return', 201, 'PASS', ''),
    ('GET', '/api/v1/returns', 'List returns', 200, 'PASS', ''),
    ('GET', '/api/v1/returns/{return_id}', 'Get return', 200, 'PASS', ''),
    ('PATCH', '/api/v1/returns/{return_id}', 'Approve/process return and restock', 200, 'PASS', ''),
    ('DELETE', '/api/v1/returns/{return_id}', 'Withdraw return request', 200, 'PASS', ''),
    ('GET', '/api/v1/reports/sales', 'Admin sales report', 200, 'PASS', ''),
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = 'API Test Report'
hf = Font(bold=True, color='FFFFFF', size=11)
hbg = PatternFill('solid', fgColor='2F5496')
pg = PatternFill('solid', fgColor='C6EFCE')
fr = PatternFill('solid', fgColor='FFC7CE')
ctr = Alignment(horizontal='center', vertical='center', wrap_text=True)
lft = Alignment(horizontal='left', vertical='center', wrap_text=True)
t = Side(style='thin')
bdr = Border(left=t, right=t, top=t, bottom=t)
for c, h in enumerate(['#', 'Method', 'Endpoint', 'Description', 'Status Code', 'Pass/Fail', 'Reason'], 1):
    cell = ws.cell(row=1, column=c, value=h)
    cell.font = hf; cell.fill = hbg; cell.alignment = ctr; cell.border = bdr
for row, (m, ep, desc, code, pf, rsn) in enumerate(results, 2):
    bg = pg if pf == 'PASS' else fr
    for c, (v, a) in enumerate(zip([row-1, m, ep, desc, code, pf, rsn], [ctr, ctr, lft, lft, ctr, ctr, lft]), 1):
        cell = ws.cell(row=row, column=c, value=v)
        cell.fill = bg; cell.alignment = a; cell.border = bdr
        if c == 6:
            cell.font = Font(bold=True, color='375623' if pf == 'PASS' else '9C0006')
for i, w in enumerate([5, 10, 42, 32, 12, 12, 50], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = 'A2'
wb.save('api_test_report.xlsx')
print('Saved: api_test_report.xlsx')
