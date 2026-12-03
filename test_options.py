import urllib.request

options = [
    '<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="P" /></PidOptions>',
    '<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="PP" /></PidOptions>',
    '<PidOptions ver="1.0"><Opts fCount="1" fType="0" iCount="0" pCount="0" format="0" pidVer="2.0" timeout="10000" env="P" /></PidOptions>',
    '<PidOptions ver="1.0"><Opts fCount="1" fType="2" iCount="0" pCount="0" format="1" pidVer="2.0" timeout="10000" env="P" /></PidOptions>'
]

for idx, opt in enumerate(options):
    print(f'Trying option {idx+1}...')
    req = urllib.request.Request(
        'http://127.0.0.1:11100/rd/capture',
        data=opt.encode('utf-8'),
        headers={'Content-Type': 'text/xml'},
        method='CAPTURE'
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            print(f'Option {idx+1} response:', resp.read().decode()[:150])
    except Exception as e:
        print(f'Option {idx+1} error:', e)
