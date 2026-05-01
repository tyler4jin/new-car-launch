import urllib.request, urllib.parse, re
q=urllib.parse.quote('NIO ET9 launch event')
url='https://www.bing.com/images/search?q='+q+'&form=HDRSC3'
req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
print('len',len(html))
urls=re.findall(r'"murl":"(https:[^\"]+)"',html)
print('murl',len(urls))
for u in urls[:10]:
    print(u.replace('\\/','/'))
