# -*- coding: utf-8 -*-
"""根据抓取结果回填《小米汽车答网友问.xlsx》：
   1) 发布时间   2) 是否纯文字 / 备注   3) 正文内容（并补充新集数行）
"""
import json, io, os, sys, datetime, copy
import openpyxl
from openpyxl.utils import get_column_letter

SRC = r'D:\source\Repos\MiCarQA\小米汽车答网友问.xlsx'
DST = r'D:\source\Repos\MiCarQA\小米汽车答网友问.xlsx'
HERE = os.path.dirname(os.path.abspath(__file__))

# 视频数修正（按 video_iframe 精确计数）
VIDEO_FIX = {2: 5, 85: 1, 120: 1, 122: 1, 148: 1}


def load(path):
    out = []
    if os.path.exists(path):
        for line in io.open(path, encoding='utf-8'):
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def classify(d):
    """返回 (是否纯文字, 备注)"""
    if not d or not d.get('create_time'):
        return None, None
    img = d.get('img_count', 0) or 0
    gif = d.get('gif_count', 0) or 0
    still = max(img - gif, 0)
    if d.get('video_fixed') is not None:
        vid = d['video_fixed']
    elif d.get('row') in VIDEO_FIX:
        vid = VIDEO_FIX[d['row']]
    else:
        vid = 0
    aud = d.get('audio_count', 0) or 0
    tbl = d.get('table_count', 0) or 0

    parts = []
    if still:
        parts.append('静态图片%d张' % still)
    if gif:
        parts.append('动图(GIF)%d张' % gif)
    if vid:
        parts.append('视频%d个' % vid)
    if aud:
        parts.append('音频%d个' % aud)

    if not parts:
        note = '正文仅文字（含分条编号排版），无图片、动图、视频等非文字元素'
        if tbl:
            note += '；含文字表格%d个' % tbl
        return '是', note

    note = '正文含非文字元素：' + '、'.join(parts)
    if tbl:
        note += '；另含文字表格%d个' % tbl
    return '否', note


def main():
    recs = {}
    for d in load(os.path.join(HERE, 'existing_fixed.jsonl')):
        recs[d.get('row')] = d

    newrecs = {}
    for d in load(os.path.join(HERE, 'new_eps.jsonl')):
        if d.get('ep') is not None:
            newrecs[int(d['ep'])] = d

    wb = openpyxl.load_workbook(SRC)
    ws = wb['Sheet1']

    hdr = [c.value for c in ws[1]]
    # 定位/新增列
    def col_of(name, default_idx):
        if name in hdr:
            return hdr.index(name) + 1
        return default_idx

    C_NO, C_TITLE, C_URL, C_TIME, C_STD = 1, 2, 3, 4, 5
    C_PURE, C_NOTE, C_BODY = 6, 7, 8

    style_src = ws.cell(1, 5)
    for idx, name in [(C_PURE, '是否纯文字'), (C_NOTE, '备注'), (C_BODY, '正文内容')]:
        c = ws.cell(1, idx)
        c.value = name
        c._style = copy.copy(style_src._style)

    filled_time = filled_cls = 0
    for r in range(2, ws.max_row + 1):
        d = recs.get(r)
        if not d:
            continue
        if d.get('create_time'):
            ws.cell(r, C_TIME).value = datetime.datetime.fromtimestamp(d['create_time'])
            ws.cell(r, C_TIME).number_format = 'yyyy-mm-dd hh:mm:ss'
            filled_time += 1
        pure, note = classify(d)
        if pure:
            ws.cell(r, C_PURE).value = pure
            ws.cell(r, C_NOTE).value = note
            filled_cls += 1
        elif d.get('url'):
            ws.cell(r, C_NOTE).value = '原文链接已失效，无法核验正文'
        if d.get('text'):
            ws.cell(r, C_BODY).value = d['text'][:32000]

    # ---- 追加/补齐 191 集及以后 ----
    # 现有表中 199~206 行对应第191~198集（无网址）
    row_of_ep = {}
    for r in range(2, ws.max_row + 1):
        std = ws.cell(r, C_STD).value
        if std and '第' in str(std) and '集' in str(std):
            try:
                n = int(str(std).split('第')[1].split('集')[0])
                row_of_ep[n] = r
            except Exception:
                pass

    last_row = ws.max_row
    last_no = 0
    for r in range(2, last_row + 1):
        v = ws.cell(r, C_NO).value
        if isinstance(v, int):
            last_no = max(last_no, v)

    added = 0
    for ep in sorted(newrecs):
        d = newrecs[ep]
        r = row_of_ep.get(ep)
        if r is None:
            last_row += 1
            last_no += 1
            r = last_row
            ws.cell(r, C_NO).value = last_no
            ws.cell(r, C_STD).value = '小米汽车答网友问(第%03d集)' % ep
            added += 1
        if d.get('title'):
            ws.cell(r, C_TITLE).value = d['title']
        if d.get('url'):
            ws.cell(r, C_URL).value = d['url']
        pub_val = None
        if d.get('create_time'):
            pub_val = datetime.datetime.fromtimestamp(d['create_time'])
        elif d.get('pub_date'):
            s = str(d['pub_date']).strip()
            for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d'):
                try:
                    pub_val = datetime.datetime.strptime(s, fmt); break
                except Exception:
                    continue
            if pub_val is None:
                pub_val = s
        if pub_val is not None:
            ws.cell(r, C_TIME).value = pub_val
            if isinstance(pub_val, datetime.datetime):
                ws.cell(r, C_TIME).number_format = 'yyyy-mm-dd hh:mm:ss'
        # 新集数优先使用显式判定（媒体组成无法在此环境逐张核验）
        pure = d.get('pure')
        note = d.get('note')
        if not pure:
            pure, note = classify(d)
        if pure:
            ws.cell(r, C_PURE).value = pure
            ws.cell(r, C_NOTE).value = note
        elif d.get('note'):
            ws.cell(r, C_NOTE).value = d['note']
        if d.get('text'):
            ws.cell(r, C_BODY).value = d['text'][:32000]

    # 列宽
    for idx, w in [(C_PURE, 11), (C_NOTE, 46), (C_BODY, 60), (C_TIME, 20)]:
        ws.column_dimensions[get_column_letter(idx)].width = w

    wb.save(DST)
    print('saved. 发布时间填充=%d 分类填充=%d 新增行=%d 总行=%d' % (filled_time, filled_cls, added, ws.max_row))


if __name__ == '__main__':
    main()
