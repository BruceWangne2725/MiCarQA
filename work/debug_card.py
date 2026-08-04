# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import re

html = open(r"D:\source\Repos\MiCarQA\work\test_ep002.html", encoding="utf-8").read()
soup = BeautifulSoup(html, "lxml")
js = soup.find(id="js_content")

anchors = js.find_all("a", attrs={"data-miniprogram-appid": True})
print("anchors:", len(anchors))
# For each anchor, find the smallest enclosing section and inspect
for i, a in enumerate(anchors):
    print(f"\n=== anchor {i} appid={a.get('data-miniprogram-appid')} path={a.get('data-miniprogram-path','')[:40]}")
    # climb printing each level
    node = a
    lvl = 0
    while node is not None and node.name != "div":
        node = node.parent
        if node is None or node.name == "div":
            break
        lvl += 1
        imgs = node.find_all("img")
        txt = node.get_text(" ", strip=True)
        print(f"  L{lvl} <{node.name}> class={node.get('class')} imgs={len(imgs)} text='{txt[:60]}'")
        for im in imgs:
            print(f"        img: {im.get('data-src','')[:70]}")

# Now show the structure of the bottom: last few direct children of js_content
print("\n=== last 4 direct children of js_content ===")
kids = js.find_all(recursive=False)
for k in kids[-4:]:
    imgs = k.find_all("img")
    anc = k.find_all("a", attrs={"data-miniprogram-appid": True})
    txt = k.get_text(" ", strip=True)
    print(f"<{k.name}> class={k.get('class')} imgs={len(imgs)} mp_anchors={len(anc)} text='{txt[:80]}'")
