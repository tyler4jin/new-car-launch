import re, urllib.request

BLACK=['favicon','icon','logo','header','navigation','menu','footer','find-us','power-service','product-desktop-item','product-mobile-item','mynio','cdn-static/luban']
BOOST=['nio-day','launch','event','onvo','firefly']

pages=[
 ('ET9','NIO Day 2024','https://www.nio.com/news/20241221003'),
 ('firefly','NIO Day 2024','https://www.nio.com/news/20241221002'),
 ('L60','乐道品牌发布会','https://www.nio.com/news/20240919001'),
 ('L60','乐道品牌发布','https://www.nio.com/news/20240515001'),
 ('ET9','NIO Day 2023','https://www.nio.com/news/nio-day-2023'),
]

for model,event,url in pages:
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
    html=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
    urls=re.findall(r"https?://[^\"'\s>]+\.(?:jpg|jpeg|png|webp)",html,flags=re.I)
    uniq=[]
    for u in urls:
        if u not in uniq:
            uniq.append(u)
    scored=[]
    model_tokens=[t.lower() for t in re.findall(r'[A-Za-z0-9]+',model)]
    event_tokens=[t.lower() for t in re.findall(r'[A-Za-z0-9]+',event)]
    for u in uniq:
        lu=u.lower()
        s=0
        if 'nio.com' in lu:
            s+=2
        if any(t in lu for t in model_tokens):
            s+=6
        if any(t in lu for t in event_tokens if len(t)>=3):
            s+=3
        if any(t in lu for t in BOOST):
            s+=2
        if any(t in lu for t in BLACK):
            s-=6
        if '/news/' in lu or 'nio-day' in lu or 'onvo' in lu:
            s+=2
        if s>=4:
            scored.append((s,u))
    scored=sorted(scored,key=lambda x:x[0],reverse=True)
    print('\n===',model,url,'===')
    for s,u in scored[:10]:
        print(s,u)
