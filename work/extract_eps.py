# -*- coding: utf-8 -*-
import openpyxl, json, re

wb = openpyxl.load_workbook(r"D:\source\Repos\MiCarQA\小米汽车答网友问.xlsx", data_only=True)
ws = wb[wb.sheetnames[0]]

episodes = []
for r in range(2, ws.max_row + 1):
    xuhao = ws.cell(row=r, column=1).value
    title = ws.cell(row=r, column=2).value
    url = ws.cell(row=r, column=3).value
    pub = ws.cell(row=r, column=4).value
    norm = ws.cell(row=r, column=5).value
    if norm is None:
        continue
    m = re.search(r'第(\d+)集', str(norm))
    if not m:
        continue
    ep = int(m.group(1))
    episodes.append({
        "row": r, "xuhao": xuhao, "ep": ep,
        "title": title, "url": url,
        "pub": pub.strftime("%Y-%m-%d %H:%M") if pub else None,
        "norm": norm
    })

episodes.sort(key=lambda x: x["ep"])
# keep 1..190
target = [e for e in episodes if 1 <= e["ep"] <= 190]
print("Total episodes parsed:", len(episodes))
print("Episodes in 1..190:", len(target))
print("First 3:")
for e in target[:3]:
    print(" ", e["ep"], e["pub"], e["url"])
print("Last 3:")
for e in target[-3:]:
    print(" ", e["ep"], e["pub"], e["url"])
# check continuity
nums = [e["ep"] for e in target]
missing = [n for n in range(1,191) if n not in nums]
print("Missing episode numbers in 1..190:", missing)
with open(r"D:\source\Repos\MiCarQA\work\episodes_1_190.json", "w", encoding="utf-8") as f:
    json.dump(target, f, ensure_ascii=False, indent=1)
print("Saved episodes_1_190.json")
