import re, urllib.request
url='https://www.nio.com/news/20241221003'
req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
urls=re.findall(r"https?://[^\"'\s>]+\.(?:jpg|jpeg|png|webp)",html,flags=re.I)
uniq=[]
for u in urls:
    if u not in uniq:
        uniq.append(u)
patterns=['news','2024','et9','nio-day','launch','firefly','l60']
for u in uniq:
    lu=u.lower()
    if any(p in lu for p in patterns):
        print(u)
