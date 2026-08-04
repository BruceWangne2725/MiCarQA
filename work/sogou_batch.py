# -*- coding: utf-8 -*-
"""Batch search sogou WeChat for episodes 191-265, collect best match redirect link."""
import re, json, time, sys
import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
HEADERS = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9", "Referer": "https://weixin.sogou.com/"}

def search(sess, ep):
    q = "小米汽车答网友问 第%d集" % ep
    r = sess.get("https://weixin.sogou.com/weixin", params={"type": "2", "query": q, "ie": "utf8"}, headers=HEADERS, timeout=20)
    r.encoding = "utf-8"
    if "antispider" in r.url or "用户您好" in r.text:
        return {"ep": ep, "blocked": True}
    soup = BeautifulSoup(r.text, "lxml")
    results = []
    for box in soup.select("div.txt-box"):
        a = box.select_one("h3 a")
        if not a:
            continue
        link = a.get("href", "")
        if link.startswith("/"):
            link = "https://weixin.sogou.com" + link
        link = link.replace(" ", "%20")
        title = a.get_text(strip=True)
        acc = ""
        at = box.select_one("div.s-p a")
        if at:
            acc = at.get_text(strip=True)
        results.append({"title": title, "account": acc, "link": link})
    # pick best: title contains 第{ep}集
    best = None
    for it in results:
        if ("第%d集" % ep) in it["title"] and "答网友问" in it["title"]:
            best = it
            break
    return {"ep": ep, "n": len(results), "best": best}

def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 191
    end = int(sys.argv[2]) if len(sys.argv) > 2 else 265
    out = []
    for ep in range(start, end + 1):
        sess = requests.Session()
        try:
            o = search(sess, ep)
        except Exception as e:
            o = {"ep": ep, "err": str(e)}
        out.append(o)
        b = o.get("best")
        tag = ("HIT " + b["title"][:30]) if b else ("miss n=%d" % o.get("n", 0))
        if o.get("blocked"):
            tag = "BLOCKED"
        print("ep%d: %s" % (ep, tag), flush=True)
        time.sleep(1.2)
    json.dump(out, open("work/sogou_search_%d_%d.json" % (start, end), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hits = [o for o in out if o.get("best")]
    print("TOTAL hits: %d / %d" % (len(hits), len(out)))

if __name__ == "__main__":
    main()
