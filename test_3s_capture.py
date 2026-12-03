import urllib.request

req = urllib.request.Request(
    'http://127.0.0.1:11100/rd/capture',
    data=b'<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="3000" env="P" /></PidOptions>',
    headers={'Content-Type': 'text/xml'},
    method='CAPTURE'
)

print('Sending 3s timeout capture...')
try:
    with urllib.request.urlopen(req, timeout=8) as resp:
        print('HTTP status:', resp.status)
        print('Response body:')
        print(resp.read().decode('utf-8'))
except Exception as e:
    print('Exception:', e)
