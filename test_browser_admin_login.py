import urllib.request
import urllib.parse
import http.cookiejar
import re

cookie_jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))

# 1. GET /admin/login to extract CSRF token
resp = opener.open('http://127.0.0.1:5000/admin/login')
html = resp.read().decode('utf-8')
match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
csrf_token = match.group(1)
print('[1] GET /admin/login CSRF token:', csrf_token)

# 2. POST /admin/login with admin credentials
data = urllib.parse.urlencode({
    'csrf_token': csrf_token,
    'email': 'admin@raktamitra.org',
    'password': 'Admin@12345'
}).encode('utf-8')

req = urllib.request.Request('http://127.0.0.1:5000/admin/login', data=data)
resp_post = opener.open(req)
print('[2] POST /admin/login status:', resp_post.status)
print('[3] Redirect URL:', resp_post.url)
post_html = resp_post.read().decode('utf-8')
print('[4] Contains Admin Dashboard:', 'Admin System Dashboard' in post_html)
assert 'Admin System Dashboard' in post_html, 'Admin Dashboard not found'
print('--> Admin login test completely SUCCESSFUL!')
