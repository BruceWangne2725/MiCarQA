# -*- coding: utf-8 -*-
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
recs = {}
for f in sorted(glob.glob(os.path.join(HERE, 'new_eps_*.json'))):
    try:
        data = json.load(open(f, encoding='utf-8'))
    except Exception as e:
        print('BAD', f, e); continue
    if isinstance(data, dict):
        data = [data]
    for r in data:
        try:
            ep = int(r.get('ep'))
        except Exception:
            continue
        recs[ep] = r
out = os.path.join(HERE, 'new_eps.jsonl')
with open(out, 'w', encoding='utf-8') as fo:
    for ep in sorted(recs):
        fo.write(json.dumps(recs[ep], ensure_ascii=False) + '\n')
print('merged episodes:', len(recs))
missing_body = [ep for ep, r in sorted(recs.items()) if not (r.get('text') or '').strip()]
empty_rec = [ep for ep, r in sorted(recs.items()) if not (r.get('url') or '').strip() and not (r.get('text') or '').strip()]
print('missing/empty body:', missing_body)
print('fully empty (no url/text):', empty_rec)
print('ep range:', min(recs), '-', max(recs))
# sanity: show pub_date for a few
for ep in [191, 196, 200, 220, 244, 245, 265]:
    r = recs.get(ep)
    if r:
        print(ep, '|', r.get('pub_date'), '|', (r.get('url') or '')[:40], '|', 'pure=', r.get('pure'), '|', 'len', len(r.get('text') or ''))
