# -*- coding: utf-8 -*-
import openpyxl
import json

wb = openpyxl.load_workbook(r"D:\source\Repos\MiCarQA\小米汽车答网友问.xlsx", data_only=True)
print("Sheet names:", wb.sheetnames)
ws = wb[wb.sheetnames[0]]
print("Dims:", ws.dimensions, "max_row:", ws.max_row, "max_col:", ws.max_column)
print("=" * 60)
# print first 6 rows
for r in range(1, 7):
    row_vals = []
    for c in range(1, ws.max_column + 1):
        v = ws.cell(row=r, column=c).value
        row_vals.append(repr(v))
    print(f"R{r}:", " | ".join(row_vals))
print("=" * 60)
# Dump all rows to a json for inspection
all_rows = []
for r in range(1, ws.max_row + 1):
    row_vals = [ws.cell(row=r, column=c).value for c in range(1, ws.max_column + 1)]
    all_rows.append(row_vals)
with open(r"D:\source\Repos\MiCarQA\work\_xlsx_dump.json", "w", encoding="utf-8") as f:
    json.dump(all_rows, f, ensure_ascii=False, indent=1)
print("Total rows dumped:", len(all_rows))
