# -*- coding: utf-8 -*-
import openpyxl, re, json

wb = openpyxl.load_workbook(r"D:\source\Repos\MiCarQA\小米汽车答网友问.xlsx", data_only=True)
ws = wb[wb.sheetnames[0]]
print("max_row:", ws.max_row, "sheets:", wb.sheetnames)
print("=" * 60)
episodes = []
for r in range(2, ws.max_row + 1):
    xuhao = ws.cell(row=r, column=1).value
    title = ws.cell(row=r, column=2).value
    url = ws.cell(row=r, column=3).value
    pub = ws.cell(row=r, column=4).value
    norm = ws.cell(row=r, column=5).value
    pure = ws.cell(row=r, column=6).value
    note = ws.cell(row=r, column=7).value
    body = ws.cell(row=r, column=8).value or ""
    if norm is None:
        # check if 未编号
        if title:
            episodes.append({"row":r, "xuhao":xuhao, "ep":None, "title":title, "url":url,
                             "pub":pub.strftime("%Y-%m-%d %H:%M") if pub else None,
                             "norm":norm, "pure":pure, "note":note, "body_len":len(str(body))})
        continue
    m = re.search(r'第(\d+)集', str(norm))
    if not m:
        continue
    ep = int(m.group(1))
    episodes.append({"row":r, "xuhao":xuhao, "ep":ep, "title":title, "url":url,
                     "pub":pub.strftime("%Y-%m-%d %H:%M") if pub else None,
                     "norm":norm, "pure":pure, "note":note, "body_len":len(str(body))})

# target 191..266
target = [e for e in episodes if e["ep"] and 191 <= e["ep"] <= 266]
print("Episodes 191..266:", len(target))
nums = sorted(e["ep"] for e in target)
print("range:", nums[0], "..", nums[-1], "missing:", [n for n in range(191,267) if n not in nums])
print("\n--- URL type breakdown ---")
from collections import Counter
def urltype(u):
    u = str(u or "")
    if "mp.weixin.qq.com" in u: return "wechat"
    if "weibo.com" in u or "card.weibo" in u or "m.weibo" in u: return "weibo"
    if "toutiao" in u: return "toutiao"
    if "xiaohongshu" in u or "xhslink" in u: return "xhs"
    if "bilibili" in u: return "bilibili"
    if u.startswith("http"): return "other:"+u[:40]
    return "none/"+repr(u)[:30]
c = Counter(urltype(e["url"]) for e in target)
for k,v in c.most_common(): print(f"  {v:3d}  {k}")
print("\n--- first 6 ---")
for e in target[:6]:
    print(f" ep{e['ep']} pub={e['pub']} pure={e['pure']} note={str(e['note'])[:30]} body={e['body_len']} url={urltype(e['url'])}")
    print(f"     {e['url']}")
print("\n--- last 4 ---")
for e in target[-4:]:
    print(f" ep{e['ep']} pub={e['pub']} body={e['body_len']} url={urltype(e['url'])}")
    print(f"     {e['url']}")
# also check 未编号 rows in range
unnum = [e for e in episodes if e["ep"] is None]
print("\n未编号 rows:", len(unnum))
for e in unnum[:6]: print(" ", e["xuhao"], e["title"][:30] if e["title"] else None, e["url"])
# save
with open(r"D:\source\Repos\MiCarQA\work\episodes_191_266.json", "w", encoding="utf-8") as f:
    json.dump(target, f, ensure_ascii=False, indent=1)
print("\nSaved episodes_191_266.json")
