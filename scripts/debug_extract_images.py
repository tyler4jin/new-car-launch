import re
import urllib.request
req = urllib.request.Request('https://www.nio.com/news/20241221003', headers={'User-Agent':'Mozilla/5.0'})
html = urllib.request.urlopen(req, timeout=20).read().decode('utf-8','ignore')
urls = re.findall(r"https?://[^\"'\s>]+\.(?:jpg|jpeg|png|webp)", html, flags=re.I)
print('count', len(urls))
for u in urls[:30]:
    print(u)
