import urllib.request, urllib.parse, re
q=urllib.parse.quote('NIO ET9 launch event')
url='https://www.bing.com/images/search?q='+q+'&form=HDRSC3'
req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
for token in ['murl','imgurl','turl','iusc']:
    print(token, html.lower().find(token))
idx=html.lower().find('murl')
print(html[idx-200:idx+400])
