# -*- coding: utf-8 -*-
import requests, re, time, json

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 MicroMessenger/8.0"
H = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9", "Accept": "text/html,*/*;q=0.8",
     "Referer": "https://mp.weixin.qq.com/"}

# first inspect ep220 page
s = requests.Session(); s.headers.update(H)
r = s.get("https://mp.weixin.qq.com/s/2_2kC-fXw7UjneZSrsC9CVQ", timeout=30)
t = r.text
print("=== ep220 page ===")
print("len", len(t), "url", r.url[:70])
for kw in ['js_content','该内容已被发布者删除','此内容因违规','已被发布者删除','temp_check','环境异常','msg_cdn','activity-name','tips','warn','verify']:
    if kw in t: print(" HAS:", kw)
m = re.search(r"<title>(.*?)</title>", t, re.S)
print("title:", m.group(1).strip()[:60] if m else None)
# any chinese text
txts = re.findall(r'[\u4e00-\u9fa5，。！？]{6,}', t)
print("chinese snippets:", txts[:5])

print("\n=== scan all 76 ===")
eps = json.load(open(r"D:\source\Repos\MiCarQA\work\episodes_191_266.json", encoding="utf-8"))
ok=[]; bad=[]
for e in eps:
    s = requests.Session(); s.headers.update(H)
    try:
        r = s.get(e["url"], timeout=30)
        t = r.text
        if r.status_code==200 and "js_content" in t:
            ct = re.search(r'var ct = "(\d+)"', t)
            ok.append((e["ep"], len(t), ct.group(1) if ct else None))
        else:
            bad.append((e["ep"], r.status_code, len(t), "nwr" in r.url))
    except Exception as ex:
        bad.append((e["ep"], "ERR", str(ex)[:30], False))
    time.sleep(1.0)
print(f"OK: {len(ok)}  BAD: {len(bad)}")
print("BAD list:")
for b in bad: print(" ", b)
print("\nOK sample (first 5):")
for o in ok[:5]: print(" ", o)
json.dump({"ok":[[a,b,c] for a,b,c in ok], "bad":[list(b) for b in bad]},
          open(r"D:\source\Repos\MiCarQA\work\scan_191_266.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved scan_191_266.json")
