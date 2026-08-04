from sogou_lib import *
import time, random, re, urllib.parse
found={}
for page in range(1,11):
    u='https://weixin.sogou.com/weixin?type=2&query='+urllib.parse.quote('小米汽车答网友问')+'&page=%d'%page
    try:
        d=get(u)
    except Exception as e:
        print('page',page,'ERR',e); break
    if 'antispider' in d:
        print('page',page,'ANTISPIDER'); break
    blocks=re.findall(r'<li id="sogou_vr_11002601_box_\d+".*?</li>', d, re.S)
    cnt=0
    for b in blocks:
        mt=re.search(r'<h3>(.*?)</h3>', b, re.S)
        if not mt: continue
        import html as H
        title=H.unescape(re.sub(r'<[^>]+>','',mt.group(1))).strip()
        acct=re.findall(r'class="all-time-y2">(.*?)<', b, re.S)
        acct=H.unescape(re.sub(r'<[^>]+>','',acct[0])).strip() if acct else ''
        m=re.search(r'第\s*(\d+)\s*集', title)
        if m and acct in ('小米汽车','小米澎程'):
            found[int(m.group(1))]=acct
            cnt+=1
    print('page',page,'blocks',len(blocks),'hits',cnt)
    time.sleep(random.uniform(1.5,3))
print('episodes found:', sorted(found))
