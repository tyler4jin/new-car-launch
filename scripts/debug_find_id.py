import urllib.request,re
url='https://www.nio.com/news/20241221003'
req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
for m in re.finditer('20241221003',html):
    i=m.start()
    print('---')
    print(html[max(0,i-250):i+250])
print('count',len(re.findall('20241221003',html)))
