import urllib.request
import re

pid_options = '<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="15000" env="P" wadh="" /></PidOptions>'

print('[*] Calling Mantra CAPTURE (15s timeout)... PLEASE TOUCH THE SENSOR WITH YOUR FINGER NOW!')

req = urllib.request.Request(
    'http://127.0.0.1:11100/rd/capture',
    data=pid_options.encode('utf-8'),
    headers={'Content-Type': 'text/xml'},
    method='CAPTURE'
)

try:
    with urllib.request.urlopen(req, timeout=18) as resp:
        xml = resp.read().decode('utf-8', errors='ignore')
        print('[+] Capture Response received! Length:', len(xml))
        
        err_m = re.search(r'errCode="([^"]*)"\s+errInfo="([^"]*)"', xml)
        if err_m:
            print(f'errCode: {err_m.group(1)}, errInfo: {err_m.group(2)}')
            
        q_m = re.search(r'qScore="([^"]*)"', xml)
        if q_m:
            print(f'Quality Score: {q_m.group(1)}')
            
        with open('live_mantra_capture.xml', 'w', encoding='utf-8') as f:
            f.write(xml)
        print('Saved to live_mantra_capture.xml')
except Exception as e:
    print('[-] Error:', e)
