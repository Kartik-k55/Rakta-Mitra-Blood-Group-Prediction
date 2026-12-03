import urllib.request

pid_xml = '<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="3000" env="P" /></PidOptions>'
req = urllib.request.Request(
    'http://127.0.0.1:11100/rd/capture',
    data=pid_xml.encode('utf-8'),
    headers={'Content-Type': 'text/xml'},
    method='CAPTURE'
)

try:
    print("Calling CAPTURE (3s)...")
    with urllib.request.urlopen(req, timeout=5) as resp:
        content = resp.read().decode('utf-8', errors='ignore')
        print("Captured XML response:")
        print(content)
except Exception as e:
    print("Error:", e)
