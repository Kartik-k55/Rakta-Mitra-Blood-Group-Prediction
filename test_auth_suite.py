import time
import app
import database

client = app.app.test_client()

# 1. Test home page does not have dataset section
res = client.get('/')
html = res.data.decode('utf-8')
assert 'id="dataset-tab"' not in html, 'dataset-tab found in HTML'
assert 'Dataset & Research Methodology' not in html, 'Dataset section found in HTML'
assert 'dataset_distribution_chart' not in html, 'dataset_distribution_chart found in HTML'
print('Test 1 Passed: Dataset section and graphs completely removed from HTML')

# 2. Test user registration
test_email = f'tester_{int(time.time())}@gmail.com'
with client.session_transaction() as sess:
    sess['_csrf_token'] = 'test-token'

res_reg = client.post('/register', data={
    'csrf_token': 'test-token',
    'full_name': 'Test User',
    'email': test_email,
    'password': 'password123',
    'confirm_password': 'password123'
}, follow_redirects=True)
assert res_reg.status_code == 200
assert 'Welcome' in res_reg.data.decode('utf-8')
print('Test 2 Passed: User registration & auto-login succeeded')

# 3. Test logout
res_out = client.get('/logout', follow_redirects=True)
assert res_out.status_code == 200
print('Test 3 Passed: User logout succeeded')

# 4. Test login with registered credentials
with client.session_transaction() as sess:
    sess['_csrf_token'] = 'test-token'
res_login = client.post('/login', data={
    'csrf_token': 'test-token',
    'email': test_email,
    'password': 'password123'
}, follow_redirects=True)
assert res_login.status_code == 200
assert 'Test User' in res_login.data.decode('utf-8')
print('Test 4 Passed: User login succeeded and user dashboard shows user name')

# 5. Test ordinary user cannot access /admin/dashboard
res_admin_denied = client.get('/admin/dashboard', follow_redirects=True)
assert ('Access denied' in res_admin_denied.data.decode('utf-8') or 
        'Administrator' in res_admin_denied.data.decode('utf-8'))
print('Test 5 Passed: Ordinary user blocked from admin dashboard')

# 6. Test Admin login
client.get('/logout', follow_redirects=True)
with client.session_transaction() as sess:
    sess['_csrf_token'] = 'test-token'
res_admin_login = client.post('/admin/login', data={
    'csrf_token': 'test-token',
    'email': 'admin@raktamitra.org',
    'password': 'Admin@12345'
}, follow_redirects=True)
assert res_admin_login.status_code == 200
assert 'Admin System Dashboard' in res_admin_login.data.decode('utf-8')
print('Test 6 Passed: Admin login succeeded and admin dashboard displayed')
