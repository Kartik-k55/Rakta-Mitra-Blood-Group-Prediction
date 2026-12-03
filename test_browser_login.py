import urllib.request
import urllib.parse
import http.cookiejar
import re

cookie_jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))

# 1. GET /login to extract CSRF token
resp = opener.open('http://127.0.0.1:5000/login')
html = resp.read().decode('utf-8')

match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
csrf_token = match.group(1) if match else None
print('CSRF token found on /login:', csrf_token)

# 2. POST /login with admin credentials
data = urllib.parse.urlencode({
    'csrf_token': csrf_token,
    'email': 'admin@raktamitra.org',
    'password': 'Admin@12345'
}).encode('utf-8')

req = urllib.request.Request('http://127.0.0.1:5000/login', data=data)
try:
    resp_post = opener.open(req)
    print('POST status code:', resp_post.status)
    print('Final URL after redirect:', resp_post.url)
    post_html = resp_post.read().decode('utf-8')
    print('Contains welcome:', 'Welcome' in post_html or 'System Administrator' in post_html)
    if 'alert-error' in post_html:
        m_err = re.search(r'alert-error.*?<span>(.*?)</span>', post_html, re.DOTALL)
        print('Alert Error on page:', m_err.group(1) if m_err else 'N/A')
except urllib.error.HTTPError as e:
    print('HTTP Error:', e.code, e.read().decode('utf-8'))
except Exception as e:
    print('Error:', e)
