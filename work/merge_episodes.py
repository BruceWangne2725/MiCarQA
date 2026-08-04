#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
merge_episodes.py — 小米汽车答网友问 HTML 合订本生成器

功能：
  1. 自动扫描源目录下所有"第XXX集"文件夹，按集数顺序合并 HTML
  2. 保留各集原有样式、结构和内容
  3. 生成带封面、可导航目录、合理分页的合订本 HTML
  4. 调用 Edge headless 生成 PDF
  5. 调用 pypdf 添加 PDF 书签（大纲导航）

可扩展性设计：
  - 自动发现"第XXX集"文件夹，无需硬编码集数范围
  - 新增集数只需将文件夹放入源目录，重新运行即可自动识别
  - 支持 --start / --end 可选过滤

用法：
  python merge_episodes.py [--src DIR] [--start N] [--end N]
                           [--out-html PATH] [--out-pdf PATH]
                           [--skip-pdf] [--skip-bookmarks] [--test N]

依赖：
  - venv Python (bs4, lxml): HTML 解析与合并
  - 系统 Python 3.14 (pypdf): PDF 书签
  - Edge headless: PDF 渲染
"""

import os
import re
import sys
import json
import argparse
import subprocess
from pathlib import Path
from bs4 import BeautifulSoup

# ============================================================
# 配置常量
# ============================================================

PROJECT_ROOT = Path(r"D:\source\Repos\MiCarQA")
DEFAULT_SRC = PROJECT_ROOT / "小米汽车答网友问"
DEFAULT_OUT_HTML = PROJECT_ROOT / "小米汽车答网友问_合订本_第001-190集.html"
DEFAULT_OUT_PDF = PROJECT_ROOT / "小米汽车答网友问_合订本_第001-190集.pdf"

# 系统 Python 3.14（有 pypdf）
SYS_PYTHON = r"C:\Python314\python.exe"
# Edge 浏览器
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# 书签标记前缀（在 PDF 文本中搜索此标记定位每集起始页）
MARKER_PREFIX = "EPBM"  # Episode Bookmark Marker


# ============================================================
# 第一步：自动发现集数
# ============================================================

def discover_episodes(src_dir):
    """
    扫描源目录，发现所有"第XXX集"文件夹。
    返回按集数排序的列表: [(ep_num, folder_name, html_path), ...]
    """
    episodes = []
    if not os.path.isdir(src_dir):
        print(f"错误：源目录不存在: {src_dir}")
        sys.exit(1)

    for entry in os.listdir(src_dir):
        m = re.match(r'^第(\d+)集$', entry)
        if not m:
            continue
        ep_num = int(m.group(1))
        ep_str = m.group(1)
        folder = entry
        # HTML 文件名格式: index{NNN}.html
        html_path = os.path.join(src_dir, folder, f"index{ep_str}.html")
        if os.path.isfile(html_path):
            episodes.append((ep_num, folder, html_path))
        else:
            print(f"警告：{folder} 中未找到 index{ep_str}.html，跳过")

    episodes.sort(key=lambda x: x[0])
    return episodes


def filter_episodes(episodes, start=None, end=None):
    """按集数范围过滤"""
    result = []
    for ep in episodes:
        if start is not None and ep[0] < start:
            continue
        if end is not None and ep[0] > end:
            continue
        result.append(ep)
    return result


# ============================================================
# 第二步：解析每集 HTML
# ============================================================

def parse_episode(html_path, ep_num, folder, src_dir_name):
    """
    解析单集 HTML，提取标题和正文内容。
    重写图片路径: assets/... → {src_dir_name}/{folder}/assets/...
    返回: (title, body_inner_html)
    """
    with open(html_path, encoding="utf-8") as f:
        soup = BeautifulSoup(f, "lxml")

    # 提取标题
    title_tag = soup.find("h1", class_="wx-title")
    title = title_tag.get_text(strip=True) if title_tag else f"第{ep_num:03d}集"

    # 提取 page-wrap 内容
    page_wrap = soup.find("div", class_="page-wrap")
    if page_wrap is None:
        # 退而求其次：取整个 body
        body = soup.find("body")
        page_wrap = body if body else soup

    # 重写图片路径（assets/ → 完整相对路径）
    for img in page_wrap.find_all("img"):
        src = img.get("src", "")
        if src.startswith("assets/"):
            img["src"] = f"{src_dir_name}/{folder}/{src}"

    # 同时处理 data-src（以防万一）
    for img in page_wrap.find_all("img"):
        ds = img.get("data-src", "")
        if ds.startswith("assets/"):
            img["data-src"] = f"{src_dir_name}/{folder}/{ds}"

    return title, str(page_wrap)


def extract_common_style(first_html_path):
    """从第一个集数提取公共样式块（所有集数样式一致）"""
    with open(first_html_path, encoding="utf-8") as f:
        soup = BeautifulSoup(f, "lxml")
    style_tag = soup.find("style")
    return style_tag.get_text() if style_tag else ""


def extract_publish_time(html_path):
    """从 HTML 中提取发布时间"""
    with open(html_path, encoding="utf-8") as f:
        content = f.read()
    m = re.search(r'发布时间[：:]\s*([\d\-: ]+)', content)
    return m.group(1).strip() if m else ""


# ============================================================
# 第三步：构建合订本 HTML
# ============================================================

# 合订本附加样式
MERGE_STYLE = """
/* ===== 合订本专属样式 ===== */
*{box-sizing:border-box;}
html,body{margin:0;padding:0;background:#f5f5f5;}
body{font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue","PingFang SC","Hiragino Sans GB","Microsoft YaHei UI","Microsoft YaHei",Arial,sans-serif;}

/* 封面 */
.merge-cover{
    page-break-after:always;
    min-height:90vh;
    display:flex;
    flex-direction:column;
    justify-content:center;
    align-items:center;
    text-align:center;
    background:linear-gradient(135deg,#ff6900 0%,#ff8c00 50%,#ffa500 100%);
    color:#fff;
    padding:60px 40px;
}
.merge-cover .cover-logo{font-size:28px;margin-bottom:20px;opacity:0.9;}
.merge-cover h1{font-size:42px;margin:0 0 16px;letter-spacing:4px;text-shadow:0 2px 8px rgba(0,0,0,0.15);}
.merge-cover .cover-sub{font-size:20px;margin:8px 0;opacity:0.95;}
.merge-cover .cover-range{font-size:16px;margin:24px 0 8px;opacity:0.85;}
.merge-cover .cover-date{font-size:14px;margin:4px 0;opacity:0.75;}
.merge-cover .cover-count{font-size:14px;margin:4px 0;opacity:0.75;}

/* 目录 */
.merge-toc{
    page-break-after:always;
    padding:40px 30px;
    background:#fff;
}
.merge-toc h1{
    font-size:28px;
    color:#333;
    text-align:center;
    margin:0 0 30px;
    padding-bottom:16px;
    border-bottom:2px solid #ff6900;
}
.toc-list{
    list-style:none;
    padding:0;
    margin:0;
    columns:2;
    column-gap:30px;
}
.toc-list li{
    margin:0 0 6px;
    break-inside:avoid;
    font-size:13px;
    line-height:1.6;
}
.toc-list a{
    color:#333;
    text-decoration:none;
    display:flex;
    align-items:baseline;
}
.toc-list a:hover{color:#ff6900;}
.toc-num{
    color:#ff6900;
    font-weight:bold;
    white-space:nowrap;
    margin-right:8px;
    min-width:70px;
}
.toc-title{
    overflow:hidden;
    text-overflow:ellipsis;
    white-space:nowrap;
}

/* 集数分隔 */
.episode{
    page-break-before:always;
}
.episode-banner{
    background:#ff6900;
    color:#fff;
    padding:12px 22px;
    margin:0 0 0 0;
}
.episode-banner .ep-heading{
    font-size:18px;
    font-weight:bold;
    margin:0;
    letter-spacing:2px;
}
/* 书签标记：极小浅灰文字，肉眼几乎不可见但 PDF 文本可提取 */
.ep-marker{
    font-size:1px;
    color:#fafafa;
    line-height:0;
    overflow:hidden;
}

/* 打印优化 */
@page{size:A4;margin:12mm;}
@media print{
    body{background:#fff;}
    .merge-cover{min-height:auto;page-break-after:always;}
    .merge-toc{page-break-after:always;}
    .episode{page-break-before:always;}
}
"""


def build_merged_html(episodes, src_dir, out_html_path):
    """
    构建完整的合订本 HTML。
    返回 toc_entries: [(ep_num, ep_id, title, marker), ...]
    """
    src_dir_name = os.path.basename(src_dir.rstrip(os.sep))
    out_dir = os.path.dirname(os.path.abspath(out_html_path))

    # 计算图片相对路径前缀（从输出 HTML 到源目录）
    # 输出在项目根目录，源目录是 小米汽车答网友问/
    # 所以路径前缀就是 src_dir_name/
    img_prefix = src_dir_name

    # 提取公共样式
    common_style = extract_common_style(episodes[0][2])

    # 解析所有集数
    print(f"正在解析 {len(episodes)} 集HTML...")
    parsed = []
    for i, (ep_num, folder, html_path) in enumerate(episodes):
        title, content = parse_episode(html_path, ep_num, folder, img_prefix)
        pub_time = extract_publish_time(html_path)
        ep_id = f"ep-{ep_num:03d}"
        marker = f"{MARKER_PREFIX}{ep_num:03d}"
        parsed.append({
            "ep_num": ep_num,
            "folder": folder,
            "title": title,
            "content": content,
            "pub_time": pub_time,
            "ep_id": ep_id,
            "marker": marker,
        })
        if (i + 1) % 20 == 0:
            print(f"  已解析 {i + 1}/{len(episodes)} 集")

    print(f"解析完成，正在组装合订本HTML...")

    # 构建封面信息
    first_ep = parsed[0]
    last_ep = parsed[-1]
    first_date = first_ep["pub_time"][:10] if first_ep["pub_time"] else ""
    last_date = last_ep["pub_time"][:10] if last_ep["pub_time"] else ""

    # 构建目录
    toc_items = []
    for p in parsed:
        toc_items.append(
            f'<li><a href="#{p["ep_id"]}">'
            f'<span class="toc-num">第{p["ep_num"]:03d}集</span>'
            f'<span class="toc-title">{p["title"]}</span>'
            f"</a></li>"
        )
    toc_html = "\n".join(toc_items)

    # 构建各集 section
    sections = []
    for p in parsed:
        sections.append(
            f'<section class="episode" id="{p["ep_id"]}">\n'
            f'<span class="ep-marker">{p["marker"]}</span>\n'
            f'<div class="episode-banner"><h2 class="ep-heading">第{p["ep_num"]:03d}集</h2></div>\n'
            f'{p["content"]}\n'
            f"</section>"
        )
    sections_html = "\n".join(sections)

    # 组装完整 HTML
    date_range = ""
    if first_date and last_date:
        date_range = f'<div class="cover-date">{first_date} ~ {last_date}</div>'

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>小米汽车答网友问（第{first_ep["ep_num"]:03d}-{last_ep["ep_num"]:03d}集合订本）</title>
<style>
/* ===== 各集原有公共样式 ===== */
{common_style}

/* ===== 合订本附加样式 ===== */
{MERGE_STYLE}
</style>
</head>
<body>

<!-- ===== 封面 ===== -->
<div class="merge-cover">
    <div class="cover-logo">Mi</div>
    <h1>小米汽车答网友问</h1>
    <div class="cover-sub">第{first_ep["ep_num"]:03d}集 — 第{last_ep["ep_num"]:03d}集 合订本</div>
    <div class="cover-count">共 {len(parsed)} 集</div>
    {date_range}
</div>

<!-- ===== 目录 ===== -->
<div class="merge-toc">
    <h1>目 录</h1>
    <ol class="toc-list">
{toc_html}
    </ol>
</div>

<!-- ===== 各集正文 ===== -->
{sections_html}

</body>
</html>"""

    with open(out_html_path, "w", encoding="utf-8") as f:
        f.write(html)

    file_size = os.path.getsize(out_html_path)
    print(f"合订本HTML已生成: {out_html_path}")
    print(f"文件大小: {file_size / 1024 / 1024:.1f} MB")

    return parsed


# ============================================================
# 第四步：生成 PDF（Edge headless）
# ============================================================

def generate_pdf(html_path, pdf_path):
    """使用 Edge headless 将 HTML 转换为 PDF"""
    html_uri = Path(html_path).resolve().as_uri()

    # 如果已存在旧 PDF，先删除
    if os.path.exists(pdf_path):
        os.remove(pdf_path)

    cmd = [
        EDGE,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--virtual-time-budget=60000",
        f"--print-to-pdf={pdf_path}",
        html_uri,
    ]

    print(f"正在生成PDF（Edge headless）...")
    print(f"  输入: {html_path}")
    print(f"  输出: {pdf_path}")

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

    if not os.path.exists(pdf_path):
        print(f"错误：PDF生成失败")
        print(f"stdout: {result.stdout[:500]}")
        print(f"stderr: {result.stderr[:500]}")
        return False

    file_size = os.path.getsize(pdf_path)
    print(f"PDF已生成: {pdf_path}")
    print(f"文件大小: {file_size / 1024 / 1024:.1f} MB")
    return True


# ============================================================
# 第五步：添加 PDF 书签（pypdf）
# ============================================================

def add_pdf_bookmarks(pdf_path, output_path, parsed_episodes):
    """
    使用 pypdf 为 PDF 添加书签（大纲导航）。
    通过搜索不可见标记文字定位每集起始页。
    """
    # 准备书签数据
    bookmark_items = []
    for p in parsed_episodes:
        ep_str = f'{p["ep_num"]:03d}'
        bookmark_items.append({
            "marker": p["marker"],
            "ep_str": ep_str,
            "title": f'第{ep_str}集 {p["title"]}',
        })

    data = json.dumps({
        "pdf": str(pdf_path),
        "out": str(output_path),
        "items": bookmark_items,
    })

    # pypdf 处理脚本（运行于系统 Python 3.14）
    bookmark_script = r'''
import json, sys, re
from pypdf import PdfReader, PdfWriter

data = json.loads(sys.argv[1])
reader = PdfReader(data["pdf"])
writer = PdfWriter(clone_from=reader)

total_pages = len(reader.pages)
print(f"PDF总页数: {total_pages}")

# 预提取所有页文本
page_texts = []
for page_num in range(total_pages):
    try:
        text = reader.pages[page_num].extract_text() or ""
    except Exception:
        text = ""
    page_texts.append(text)

# 双重定位策略：
# 策略1：搜索标记文字 EPBMNNN（不可见但可能在PDF文本流中）
# 策略2：搜索页面开头的"第NNN集"标题（可见的集数横幅）
found = {}  # ep_str -> page_num

for item in data["items"]:
    marker = item["marker"]
    ep_str = item["ep_str"]
    heading = f"第{ep_str}集"
    located = None

    for page_num in range(total_pages):
        text = page_texts[page_num]
        # 策略1：标记文字
        if marker in text:
            located = page_num
            break
        # 策略2：页面文本以"第NNN集"开头（集数横幅在页面顶部）
        text_stripped = text.lstrip()
        if text_stripped.startswith(heading):
            # 排除目录页（目录页含多个集数引用）
            ep_count = text.count("第")
            if ep_count <= 3:  # 集数横幅页只有少量"第"字
                located = page_num
                break

    if located is not None:
        found[ep_str] = located

print(f"已定位 {len(found)}/{len(data['items'])} 集的起始页")

# 添加书签：封面 + 目录
toc_page = 0
for pn in range(min(5, total_pages)):
    t = page_texts[pn]
    if "目" in t and "录" in t:
        toc_page = pn
        break

writer.add_outline_item("封面", 0)
writer.add_outline_item("目录", toc_page)

# 按集数顺序添加书签
added = 0
for item in data["items"]:
    ep_str = item["ep_str"]
    title = item["title"]
    if ep_str in found:
        writer.add_outline_item(title, found[ep_str])
        added += 1
    else:
        print(f"  警告：未定位 {title}")

writer.write(data["out"])
print(f"书签添加完成: {added} 个集数书签 + 封面 + 目录")
'''

    print(f"正在添加PDF书签（pypdf）...")

    # 将脚本写入临时文件（避免命令行转义问题）
    import tempfile
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(bookmark_script)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            [SYS_PYTHON, tmp_path, data],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode != 0:
            print(f"书签添加失败:")
            print(f"stderr: {result.stderr[:500]}")
            return False
        print(result.stdout)
        if result.stderr:
            print(f"stderr: {result.stderr[:200]}")
        return True
    finally:
        os.unlink(tmp_path)


# ============================================================
# 主函数
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="小米汽车答网友问 HTML 合订本生成器"
    )
    parser.add_argument(
        "--src",
        default=str(DEFAULT_SRC),
        help=f"源目录（默认: {DEFAULT_SRC}）",
    )
    parser.add_argument("--start", type=int, default=None, help="起始集数")
    parser.add_argument("--end", type=int, default=None, help="结束集数")
    parser.add_argument(
        "--out-html",
        default=str(DEFAULT_OUT_HTML),
        help="输出HTML路径",
    )
    parser.add_argument(
        "--out-pdf",
        default=str(DEFAULT_OUT_PDF),
        help="输出PDF路径",
    )
    parser.add_argument("--skip-pdf", action="store_true", help="跳过PDF生成")
    parser.add_argument(
        "--skip-bookmarks", action="store_true", help="跳过书签添加"
    )
    parser.add_argument(
        "--test",
        type=int,
        default=None,
        help="测试模式：仅处理前N集",
    )

    args = parser.parse_args()

    print("=" * 60)
    print("小米汽车答网友问 HTML 合订本生成器")
    print("=" * 60)

    # 1. 发现集数
    episodes = discover_episodes(args.src)
    print(f"发现 {len(episodes)} 集")
    if episodes:
        print(f"  范围: 第{episodes[0][0]:03d}集 ~ 第{episodes[-1][0]:03d}集")

    # 过滤范围
    episodes = filter_episodes(episodes, args.start, args.end)
    if args.test:
        episodes = episodes[: args.test]
    print(f"将处理 {len(episodes)} 集")

    if not episodes:
        print("没有可处理的集数，退出。")
        return

    # 2. 构建合订本 HTML
    print("\n--- 第一步：生成合订本HTML ---")
    parsed = build_merged_html(episodes, args.src, args.out_html)

    if args.skip_pdf:
        print("\n跳过PDF生成（--skip-pdf）")
        print(f"\n完成！合订本HTML: {args.out_html}")
        return

    # 3. 生成 PDF
    print("\n--- 第二步：生成PDF ---")
    if not generate_pdf(args.out_html, args.out_pdf):
        print("PDF生成失败，退出。")
        return

    if args.skip_bookmarks:
        print("\n跳过书签添加（--skip-bookmarks）")
        print(f"\n完成！")
        print(f"  HTML: {args.out_html}")
        print(f"  PDF:  {args.out_pdf}")
        return

    # 4. 添加书签
    print("\n--- 第三步：添加PDF书签 ---")
    # 先输出到临时文件，成功后替换
    tmp_pdf = args.out_pdf + ".tmp"
    if add_pdf_bookmarks(args.out_pdf, tmp_pdf, parsed):
        # 替换原文件
        os.replace(tmp_pdf, args.out_pdf)
        print(f"书签已添加，PDF已更新: {args.out_pdf}")
    else:
        if os.path.exists(tmp_pdf):
            os.remove(tmp_pdf)
        print("书签添加失败，保留无书签版本PDF")

    print("\n" + "=" * 60)
    print("全部完成！")
    print(f"  HTML: {args.out_html}")
    print(f"  PDF:  {args.out_pdf}")
    print("=" * 60)


if __name__ == "__main__":
    main()
