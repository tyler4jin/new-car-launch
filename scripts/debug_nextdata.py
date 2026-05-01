import re, json, urllib.request
url='https://www.nio.com/news/20241221003'
req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
m=re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',html,re.S)
print('next',bool(m))
if m:
    data=json.loads(m.group(1))
    print('keys',data.keys())
    # print top-level props path existence
    cur=data
    for k in ['props','pageProps']:
        print(k, k in cur)
        cur=cur.get(k,{})
    print('pageProps keys', list(cur.keys())[:30])
    s=json.dumps(cur,ensure_ascii=False)
    imgs=re.findall(r'https?://[^\"\s]+\.(?:jpg|jpeg|png|webp)',s,re.I)
    print('img in pageProps',len(set(imgs)))
    for u in list(dict.fromkeys(imgs))[:40]:
        print(u)
