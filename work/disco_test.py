# -*- coding: utf-8 -*-
import sys, time, re, json
sys.path.insert(0, r'D:\source\Repos\MiCarQA\work')
import bdlib, sogou_lib

def bdq(ep):
    q = '小米汽车答网友问 第%d集' % ep
    try:
        res, page = bdlib.search(q)
    except Exception as e:
        return 'BAIDU_ERR:' + repr(e)[:80], []
    urls = []
    for r in res:
        u = r.get('url') or ''
        if 'mp.weixin.qq.com' in u or 'weibo.com/ttarticle' in u or 'weibo.com' in u:
            urls.append((u[:90], r.get('src', '')))
    return 'ok n=%d' % len(res), urls

def sgq(ep):
    q = '小米汽车答网友问 第%d集' % ep
    try:
        out = sogou_lib.sogou_search(q)
    except Exception as e:
        return 'SG_ERR:' + repr(e)[:80], []
    res = []
    for o in out:
        if o.get('link'):
            res.append((o['link'][:90], o.get('account', '')))
    return 'ok n=%d' % len(out), res

for ep in [191, 200, 220, 245, 265]:
    print("===== EPISODE", ep, "=====")
    try:
        s, sg = sgq(ep)
        print("SOGOU", s)
        for u, a in sg[:4]:
            print("   ", u, a)
    except Exception as e:
        print("SG EXC", repr(e)[:120])
    time.sleep(1.5)
    try:
        b, bd = bdq(ep)
        print("BAIDU", b)
        for u, a in bd[:6]:
            print("   ", u, a)
    except Exception as e:
        print("BD EXC", repr(e)[:120])
    time.sleep(2)
