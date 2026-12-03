import urllib.request
import re

pid_options = '<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="P" /></PidOptions>'

req = urllib.request.Request(
    'http://127.0.0.1:11100/rd/capture',
    data=pid_options.encode('utf-8'),
    headers={'Content-Type': 'text/xml'},
    method='CAPTURE'
)

print('[*] Sending CAPTURE command to Mantra MFS110 RD Service...')
print('[*] Scanner sensor LED should light up. Waiting for finger placement...')

try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        print('[+] HTTP Status:', resp.status)
        resp_xml = resp.read().decode('utf-8', errors='ignore')
        print('[+] Response XML length:', len(resp_xml))
        
        # Check error code
        err_match = re.search(r'errCode="([^"]*)"\s+errInfo="([^"]*)"', resp_xml)
        if err_match:
            print(f'[+] errCode: {err_match.group(1)}, errInfo: {err_match.group(2)}')
            
        # Check qScore
        q_match = re.search(r'qScore="([^"]*)"', resp_xml)
        if q_match:
            print(f'[+] Biometric Quality Score (qScore): {q_match.group(1)}')
            
        # Check if Data tag exists
        data_match = re.search(r'<Data[^>]*>([^<]+)</Data>', resp_xml)
        if data_match:
            print(f'[+] Captured Biometric Data Block size: {len(data_match.group(1))} chars')
            
        with open('mantra_capture_test_response.xml', 'w', encoding='utf-8') as f:
            f.write(resp_xml)
        print('[+] Saved raw response to mantra_capture_test_response.xml')
except Exception as e:
    print('[-] Capture error:', e)
