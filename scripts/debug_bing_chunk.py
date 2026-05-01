import urllib.request, urllib.parse
q=urllib.parse.quote('NIO ET9 发布会 图片')
url='https://www.bing.com/images/search?q='+q+'&form=HDRSC3'
req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
idx=html.find('murl&quot;:&quot;')
chunk=html[idx-400:idx+1200]
open('data/bing_chunk.txt','w',encoding='utf-8').write(chunk)
print('saved',idx,len(chunk))
