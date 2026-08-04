from sogou_lib import *
import re, urllib.parse, html as H
u='https://weixin.sogou.com/weixin?type=1&query='+urllib.parse.quote('小米汽车')
d=get(u)
open('sg_acct.html','w',encoding='utf-8').write(d)
print('len',len(d), 'antispider','antispider' in d)
blocks=re.findall(r'<li>.*?</li>', d, re.S)
print('li blocks', len(blocks))
for m in re.finditer(r'href="(/link\?url=[^"]+)"[^>]*>(.*?)</a>', d, re.S):
    t=re.sub(r'<[^>]+>','',m.group(2)).strip()
    if t and len(t)<30:
        print('CAND:', t, '|', m.group(1)[:60])
