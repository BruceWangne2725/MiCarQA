# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import re

html = open(r"D:\source\Repos\MiCarQA\work\test_ep002.html", encoding="utf-8").read()
soup = BeautifulSoup(html, "lxml")
js = soup.find(id="js_content")
print("imgs before:", len(js.find_all("img", attrs={"data-src": re.compile(r'mmbiz')})))

# replicate miniprogram removal
for sel in ["mp-common-mpcard","mp-miniprogram"]:
    for el in js.find_all(sel):
        el.decompose()
removed = 0
for a in js.find_all("a", attrs={"data-miniprogram-appid": True}):
    node = a
    for _ in range(5):
        par = node.parent
        if par is None or (par.name == "div" and par.get("id") == "js_content"):
            break
        node = par
        if node.name in ("section","p","mp-common-mpcard","li","figure"):
            break
    print("  decompose:", node.name, "class=", node.get("class"))
    # count imgs inside
    print("   imgs inside:", len(node.find_all("img")))
    node.decompose()
    removed += 1
print("miniprogram anchors removed:", removed)
print("imgs after card removal:", len(js.find_all("img", attrs={"data-src": re.compile(r'mmbiz')})))
print("all imgs after:", len(js.find_all("img")))

# now set src
for im in js.find_all("img"):
    dsrc = im.get("data-src") or ""
    src = im.get("src") or ""
    real = dsrc if dsrc.startswith("http") else (src if src.startswith("http") else "")
    if real:
        im["src"] = real
    for k in list(im.attrs.keys()):
        if k.startswith("data-") and k != "data-type":
            del im[k]
ch = str(js)
allu = set(re.findall(r'https?://mmbiz\.qpic\.cn/[^\s"\'()<>]+', ch))
print("unique mmbiz in content_html after:", len(allu))
for u in allu: print(" ", u[:80])
