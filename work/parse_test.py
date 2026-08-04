# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import re

with open(r"D:\source\Repos\MiCarQA\work\test_ep002.html", encoding="utf-8") as f:
    html = f.read()
soup = BeautifulSoup(html, "lxml")

js = soup.find(id="js_content")
print("js_content found:", js is not None)
# override visibility
if js:
    if js.get("style"):
        js["style"] = re.sub(r'visibility\s*:\s*hidden|opacity\s*:\s*0', '', js["style"])
    print("js_content children tags:", len(js.find_all(recursive=False)))

# Real images with data-src on mmbiz
imgs = js.find_all("img", attrs={"data-src": re.compile(r'mmbiz')})
print("\nReal mmbiz images:", len(imgs))
for i, im in enumerate(imgs[:6]):
    print(f"  [{i}] data-src={im.get('data-src')[:80]}")
    print(f"       data-type={im.get('data-type')} data-w={im.get('data-w')} class={im.get('class')}")

# iframes
ifrs = js.find_all("iframe")
print("\nIframes in content:", len(ifrs))
for i, fr in enumerate(ifrs[:8]):
    print(f"  [{i}] class={fr.get('class')} data-src={fr.get('data-src','')[:90]}")

# mp-common / custom elements
for tag in ["mp-common-videosnap","mp-common-mpcard","mp-miniprogram","mpvoice","mp-common-contenturl","mp-common-tabsnap"]:
    n = len(js.find_all(tag.replace("mp-","mp-")))
    els = js.find_all(tag)
    print(f"\n<{tag}> count: {len(els)}")
    for e in els[:2]:
        print("   attrs:", {k:(v[:60] if isinstance(v,str) else v) for k,v in e.attrs.items()})

# miniprogram anchors
mpa = js.find_all("a", attrs={"data-miniprogram-appid": True})
print("\nminiprogram anchors in content:", len(mpa))
for a in mpa[:3]:
    print("   appid:", a.get("data-miniprogram-appid"), "path:", a.get("data-miniprogram-path"), "text:", a.get_text(strip=True)[:30])

# style blocks
styles = soup.find_all("style")
print("\nStyle blocks:", len(styles))
for s in styles:
    print("  len:", len(s.get_text()))

# title & account
print("\nog:title:", (soup.find("meta", property="og:title") or {}).get("content") if soup.find("meta", property="og:title") else None)
m = re.search(r'var ct = "(\d+)"', html)
print("ct timestamp:", m.group(1) if m else None)
import datetime
if m:
    print("  ->", datetime.datetime.fromtimestamp(int(m.group(1))))
