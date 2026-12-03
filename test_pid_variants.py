import urllib.request
import re

opt_variants = [
    # 1. Standard UIDAI L1 capture for finger (fType=2 means FMR / ISO, fType=0 is raw/FMR depending on RD service)
    ('<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="P" posh="UNKNOWN" /></PidOptions>', 'Standard fType 2'),
    ('<PidOptions ver="1.0"><Opts fCount="1" fType="0" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="P" posh="UNKNOWN" /></PidOptions>', 'fType 0'),
    ('<PidOptions ver="1.0"><Opts fCount="1" fType="1" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="P" posh="UNKNOWN" /></PidOptions>', 'fType 1'),
    ('<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="P" /></PidOptions>', 'No posh'),
    ('<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="P" wadh="" /></PidOptions>', 'Empty wadh'),
]

for xml_str, label in opt_variants:
    print(f'\n[*] Testing Option: {label}')
    req = urllib.request.Request(
        'http://127.0.0.1:11100/rd/capture',
        data=xml_str.encode('utf-8'),
        headers={'Content-Type': 'text/xml'},
        method='CAPTURE'
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = resp.read().decode('utf-8', errors='ignore')
            err_m = re.search(r'errCode="([^"]*)"\s+errInfo="([^"]*)"', data)
            if err_m:
                print(f'   -> errCode: {err_m.group(1)} | errInfo: {err_m.group(2)}')
            else:
                print('   -> Response:', data[:150])
    except Exception as e:
        print('   -> Error:', e)
