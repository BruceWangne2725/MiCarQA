# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re, ssl, json, sys
import html as H
sys.path.insert(0, '.')
from wxfetch import parse, get as wxget

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def get(url, enc='utf-8'):
    hd = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'}
    return urllib.request.urlopen(urllib.request.Request(url, headers=hd), timeout=35, context=CTX).read().decode(enc, 'ignore')


q = '小米汽车答网友问（第191集）'
d = get('https://www.sogou.com/web?query=' + urllib.parse.quote(q))
open('sgweb191.html', 'w', encoding='utf-8').write(d)
# result blocks
blocks = re.findall(r'<div class="vrwrap".*?(?=<div class="vrwrap"|<div id="pagebar_container")', d, re.S)
print('blocks', len(blocks))
for b in blocks[:8]:
    t = re.search(r'<h3[^>]*>(.*?)</h3>', b, re.S)
    title = H.unescape(re.sub(r'<[^>]+>', '', t.group(1))).strip() if t else ''
    links = re.findall(r'href="(https?://mp\.weixin\.qq\.com/s\?[^"]+)"', b)
    links = [H.unescape(x) for x in links]
    print('T:', title[:70], '| wx:', len(links))
    for l in links[:1]:
        print('   ', l[:120])
        try:
            page = wxget(l)
            info = parse(page)
            print('    -> perm', info['perm_link'], 'acct', info['account'], 'time', info['create_time'],
                  'title', info['title'], 'imgs', info['img_count'], 'len', info['text_len'])
        except Exception as e:
            print('    -> ERR', repr(e)[:100])
