# -*- coding: utf-8 -*-
import openpyxl, re, json
wb = openpyxl.load_workbook(r"D:\source\Repos\MiCarQA\小米汽车答网友问.xlsx", data_only=True)
ws = wb[wb.sheetnames[0]]
res = {"video":[], "gif":[], "none_text":[]}
for r in range(2, ws.max_row+1):
    norm = ws.cell(row=r, column=5).value
    note = ws.cell(row=r, column=7).value or ""
    pure = ws.cell(row=r, column=6).value or ""
    if not norm: continue
    m = re.search(r'第(\d+)集', str(norm))
    if not m: continue
    ep = int(m.group(1))
    if not (1<=ep<=190): continue
    if "视频" in str(note): res["video"].append((ep, note))
    if "GIF" in str(note) or "动图" in str(note): res["gif"].append((ep, note))
print("episodes with video (1-190):", len(res["video"]))
for ep,n in res["video"][:8]: print("  ep",ep,n)
print("\nepisodes with gif (1-190):", len(res["gif"]))
for ep,n in res["gif"][:8]: print("  ep",ep,n)
