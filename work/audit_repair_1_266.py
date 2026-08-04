# -*- coding: utf-8 -*-
"""Audit and repair episodes 1-266 against cached WeChat originals.

The raw files under work/rawl and work/rawl2 are the successful HTTP responses
from the URLs recorded in the workbook.  Each valid response contains the
WeChat article's #js_content, og:title and var ct timestamp.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import re
import shutil
from pathlib import Path

import openpyxl
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "小米汽车答网友问.xlsx"
ARCHIVE = ROOT / "小米汽车答网友问"
REPORT_JSON = ROOT / "work" / "audit_1_266.json"
REPORT_CSV = ROOT / "work" / "audit_1_266.csv"
BACKUP = ROOT / "work" / "小米汽车答网友问.修正前备份.xlsx"

MINIPROGRAM_TAGS = (
    "mp-common-mpcard",
    "mp-miniprogram",
    "mpcards",
    "mp-common-miniprogram",
    "mp-common-profilenode",
)


def raw_path(ep: int) -> Path | None:
    tag = f"{ep:03d}"
    candidates = [ROOT / "work" / "rawl" / f"ep{tag}.html", ROOT / "work" / "rawl2" / f"ep{tag}.html"]
    for path in candidates:
        if path.exists():
            return path
    return None


def normalize(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\u200b", "")
    return re.sub(r"\s+", "", text)


def clean_article_node(node) -> None:
    for name in MINIPROGRAM_TAGS:
        for el in node.find_all(name):
            el.decompose()
    for el in node.find_all(style=re.compile(r"display\s*:\s*none", re.I)):
        el.decompose()
    for el in node.find_all("a", attrs={"data-miniprogram-appid": True}):
        el.decompose()


def readable_text(node) -> str:
    clean_article_node(node)
    lines = []
    for raw in node.get_text("\n").splitlines():
        line = re.sub(r"[ \t\r\f\v\u00a0\u200b]+", " ", raw).strip()
        if line and (not lines or line != lines[-1]):
            lines.append(line)
    return "\n".join(lines)


def parse_raw(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    soup = BeautifulSoup(raw, "lxml")
    js = soup.find(id="js_content")
    title_meta = soup.find("meta", property="og:title")
    title = title_meta.get("content", "").strip() if title_meta else ""
    mct = re.search(r'var\s+ct\s*=\s*["\'](\d{9,})["\']', raw)
    pub = None
    if mct:
        pub = dt.datetime.fromtimestamp(int(mct.group(1)), tz=dt.timezone(dt.timedelta(hours=8))).replace(tzinfo=None)
    return {
        "title": title,
        "pub": pub,
        "body": readable_text(copy.copy(js)) if js else "",
        "has_js_content": js is not None,
        "bytes": path.stat().st_size,
    }


def parse_local(ep: int) -> dict:
    tag = f"{ep:03d}"
    path = ARCHIVE / f"第{tag}集" / f"index{tag}.html"
    pdf = ARCHIVE / f"第{tag}集" / f"index{tag}.pdf"
    if not path.exists():
        return {"exists": False, "body": "", "title": "", "pdf": pdf.exists(), "path": str(path)}
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "lxml")
    js = soup.find(id="js_content")
    title = soup.find("h1", class_="wx-title")
    return {
        "exists": True,
        "body": readable_text(copy.copy(js)) if js else "",
        "title": title.get_text(" ", strip=True) if title else "",
        "pdf": pdf.exists() and pdf.stat().st_size > 1000,
        "path": str(path),
    }


def text_score(a: str, b: str) -> dict:
    na, nb = normalize(a), normalize(b)
    if not na and not nb:
        return {"ratio": 1.0, "a_in_b": True, "b_in_a": True, "a_len": 0, "b_len": 0}
    if na == nb:
        ratio = 1.0
    elif na and na in nb:
        ratio = len(na) / len(nb)
    elif nb and nb in na:
        ratio = len(nb) / len(na)
    elif na and nb:
        # Linear-time similarity signal suitable for hundreds of long articles.
        grams_a = {na[i:i + 3] for i in range(max(1, len(na) - 2))}
        grams_b = {nb[i:i + 3] for i in range(max(1, len(nb) - 2))}
        ratio = len(grams_a & grams_b) / max(1, len(grams_a | grams_b))
    else:
        ratio = 0.0
    return {
        "ratio": round(ratio, 6),
        "a_in_b": bool(na and na in nb),
        "b_in_a": bool(nb and nb in na),
        "a_len": len(na),
        "b_len": len(nb),
    }


def classify_media(js) -> tuple[str, str]:
    imgs = js.find_all("img")
    gifs = sum(1 for im in imgs if (im.get("data-type") or "").lower() == "gif")
    videos = len(js.find_all("iframe", class_=re.compile("video", re.I)))
    videos += len(js.find_all(["mp-common-videosnap", "mpvideo", "mpvoice"]))
    static = max(len(imgs) - gifs, 0)
    parts = []
    if static:
        parts.append(f"静态图片{static}张")
    if gifs:
        parts.append(f"动图(GIF){gifs}张")
    if videos:
        parts.append(f"视频/音频组件{videos}个")
    if parts:
        return "否", "正文含非文字元素：" + "、".join(parts)
    return "是", "正文仅文字（含分条编号排版），无图片、动图、视频等非文字元素"


def workbook_rows(ws) -> dict[int, int]:
    found = {}
    for row in range(2, ws.max_row + 1):
        norm_title = ws.cell(row, 5).value
        m = re.search(r"第\s*0*(\d+)\s*集", str(norm_title or ""))
        if m:
            ep = int(m.group(1))
            if 1 <= ep <= 266:
                if ep in found:
                    raise RuntimeError(f"duplicate episode {ep}: rows {found[ep]} and {row}")
                found[ep] = row
    return found


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repair", action="store_true")
    args = parser.parse_args()

    wb = openpyxl.load_workbook(BOOK)
    ws = wb["Sheet1"]
    rows = workbook_rows(ws)
    missing_rows = [ep for ep in range(1, 267) if ep not in rows]
    if missing_rows:
        raise RuntimeError(f"workbook missing episodes: {missing_rows}")

    records = []
    repaired_cells = 0
    for ep in range(1, 267):
        row = rows[ep]
        rp = raw_path(ep)
        local = parse_local(ep)
        rec = {
            "episode": ep,
            "row": row,
            "url": str(ws.cell(row, 3).value or ""),
            "raw_path": str(rp) if rp else "",
            "raw_ok": False,
            "special": "",
        }
        if not rp:
            if ep == 12:
                rec["special"] = "微信原文链接永久失效；保留说明页"
                rec["local_ok"] = local["exists"] and local["pdf"]
                rec["xlsx_ok"] = not bool(ws.cell(row, 8).value)
                records.append(rec)
                continue
            rec["special"] = "missing raw cache"
            records.append(rec)
            continue

        original = parse_raw(rp)
        rec["raw_ok"] = original["has_js_content"] and bool(original["body"])
        rec["raw_title"] = original["title"]
        rec["raw_pub"] = original["pub"].isoformat(sep=" ") if original["pub"] else ""
        rec["xlsx_title"] = str(ws.cell(row, 2).value or "")
        rec["xlsx_pub"] = str(ws.cell(row, 4).value or "")
        rec["xlsx_body_score"] = text_score(original["body"], str(ws.cell(row, 8).value or ""))
        rec["local_body_score"] = text_score(original["body"], local["body"])
        rec["local_title"] = local["title"]

        title_ok = normalize(original["title"]) == normalize(rec["xlsx_title"])
        pub_cell = ws.cell(row, 4).value
        pub_ok = isinstance(pub_cell, (dt.datetime, dt.date)) and original["pub"] is not None
        if pub_ok:
            if isinstance(pub_cell, dt.date) and not isinstance(pub_cell, dt.datetime):
                pub_cell = dt.datetime.combine(pub_cell, dt.time())
            pub_ok = abs((pub_cell - original["pub"]).total_seconds()) < 61
        body_ok = rec["xlsx_body_score"]["ratio"] >= 0.995
        rec["xlsx_ok"] = bool(title_ok and pub_ok and body_ok)

        local_title_ok = normalize(original["title"]) == normalize(local["title"])
        local_body_ok = rec["local_body_score"]["ratio"] >= 0.985 or rec["local_body_score"]["a_in_b"]
        rec["local_ok"] = bool(local["exists"] and local["pdf"] and local_title_ok and local_body_ok)

        if args.repair and rec["raw_ok"]:
            updates = {
                2: original["title"],
                4: original["pub"],
                8: original["body"][:32767],
            }
            raw_soup = BeautifulSoup(rp.read_text(encoding="utf-8", errors="ignore"), "lxml")
            raw_js = raw_soup.find(id="js_content")
            if raw_js:
                pure, note = classify_media(raw_js)
                updates[6] = pure
                updates[7] = note
            for col, value in updates.items():
                cell = ws.cell(row, col)
                old = cell.value
                if col == 4 and isinstance(value, dt.datetime):
                    same = isinstance(old, dt.datetime) and abs((old - value).total_seconds()) < 1
                else:
                    same = old == value
                if not same:
                    cell.value = value
                    if col == 4:
                        cell.number_format = "yyyy-mm-dd hh:mm:ss"
                    repaired_cells += 1

        records.append(rec)

    REPORT_JSON.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    columns = [
        "episode", "row", "raw_ok", "xlsx_ok", "local_ok", "special", "url",
        "raw_title", "raw_pub", "xlsx_title", "xlsx_pub",
        "xlsx_ratio", "local_ratio", "raw_path",
    ]
    import csv
    with REPORT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for rec in records:
            writer.writerow({
                "episode": rec.get("episode", ""),
                "row": rec.get("row", ""),
                "raw_ok": rec.get("raw_ok", ""),
                "xlsx_ok": rec.get("xlsx_ok", ""),
                "local_ok": rec.get("local_ok", ""),
                "special": rec.get("special", ""),
                "url": rec.get("url", ""),
                "raw_title": rec.get("raw_title", ""),
                "raw_pub": rec.get("raw_pub", ""),
                "xlsx_title": rec.get("xlsx_title", ""),
                "xlsx_pub": rec.get("xlsx_pub", ""),
                "xlsx_ratio": rec.get("xlsx_body_score", {}).get("ratio", ""),
                "local_ratio": rec.get("local_body_score", {}).get("ratio", ""),
                "raw_path": rec.get("raw_path", ""),
            })

    if args.repair:
        if not BACKUP.exists():
            shutil.copy2(BOOK, BACKUP)
        wb.save(BOOK)

    raw_ok = sum(bool(r.get("raw_ok")) for r in records)
    xlsx_ok = sum(bool(r.get("xlsx_ok")) for r in records)
    local_ok = sum(bool(r.get("local_ok")) for r in records)
    print(json.dumps({
        "episodes": len(records),
        "raw_ok": raw_ok,
        "xlsx_ok_before_repair": xlsx_ok,
        "local_ok": local_ok,
        "special": [r["episode"] for r in records if r.get("special")],
        "repaired_cells": repaired_cells,
        "report_json": str(REPORT_JSON),
        "report_csv": str(REPORT_CSV),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
