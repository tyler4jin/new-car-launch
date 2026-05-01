import urllib.request, urllib.parse, re
q=urllib.parse.quote('NIO ET9 launch event')
url='https://www.bing.com/images/search?q='+q+'&form=HDRSC3'
req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
patterns=[r'murl\\\":\\\"(https:[^\\]+)\\\"',r'murl&quot;:&quot;(https:[^&]+)&quot;',r'imgurl:&quot;(https:[^&]+)&quot;']
for p in patterns:
    vals=re.findall(p,html)
    print(p,len(vals))
    if vals:
        for v in vals[:5]:
            print(v)
