import re, json, urllib.request
url='https://www.nio.com/news/20241221003'
req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
m=re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',html,re.S)
data=json.loads(m.group(1))
page_data=data.get('props',{}).get('pageProps',{}).get('pageData',{})
print(type(page_data), list(page_data.keys())[:80])
# recursively find keys with 'news' 'detail' 'article' 'content'

def walk(obj,path='root'):
    if isinstance(obj,dict):
        for k,v in obj.items():
            p=f'{path}.{k}'
            lk=k.lower()
            if any(x in lk for x in ['news','detail','article','content','post']):
                if isinstance(v,(dict,list)):
                    print('KEY',p,type(v).__name__)
                else:
                    s=str(v)
                    print('VAL',p,s[:120])
            walk(v,p)
    elif isinstance(obj,list):
        for i,v in enumerate(obj[:50]):
            walk(v,f'{path}[{i}]')

walk(page_data)
