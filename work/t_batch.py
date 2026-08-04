from sogou_lib import *
import time,random
for n in [191,192,193,265]:
    q='小米汽车答网友问(第%03d集)'%n
    try:
        rs=sogou_search(q)
        print('=== ',q, len(rs))
        for r in rs[:3]:
            print('   ',r['account'],'|',r['title'][:50])
    except Exception as e:
        print('ERR',q,e)
    time.sleep(random.uniform(2,4))
