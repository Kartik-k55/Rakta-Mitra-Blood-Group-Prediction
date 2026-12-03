import urllib.request
import time

req = urllib.request.Request(
    'http://127.0.0.1:11100/rd/capture',
    data=b'<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="3000" env="P" /></PidOptions>',
    headers={'Content-Type': 'text/xml'},
    method='CAPTURE'
)

print('Sending 3s timeout CAPTURE, waiting up to 15s...')
t0 = time.time()
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        elapsed = time.time() - t0
        print(f'Received response in {elapsed:.2f}s, HTTP status {resp.status}:')
        print(resp.read().decode('utf-8'))
except Exception as e:
    elapsed = time.time() - t0
    print(f'Exception after {elapsed:.2f}s:', e)
