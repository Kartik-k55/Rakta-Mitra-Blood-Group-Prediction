import urllib.request
import re

opt = '<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="P" /></PidOptions>'

req = urllib.request.Request(
    'http://127.0.0.1:11100/rd/capture',
    data=opt.encode('utf-8'),
    headers={'Content-Type': 'text/xml'},
    method='CAPTURE'
)

print('[*] Calling Mantra CAPTURE (10s timeout)...')
print('>>> SENSOR SENSITIVITY TEST: If the scanner light turns ON, place your finger on it NOW! <<<')

try:
    with urllib.request.urlopen(req, timeout=12) as resp:
        content = resp.read().decode('utf-8', errors='ignore')
        print(f'[+] Response ({resp.status}):')
        print(content[:500])
        if len(content) > 500:
            print(f'... and {len(content)-500} more chars.')
        with open('captured_pid_data.xml', 'w', encoding='utf-8') as f:
            f.write(content)
        print('[+] Successfully written to captured_pid_data.xml')
except Exception as e:
    print('[-] Error:', e)
