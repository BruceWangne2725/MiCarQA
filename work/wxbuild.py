# -*- coding: utf-8 -*-
"""Core: build faithful offline HTML+PDF for one WeChat article episode."""
import os, re, sys, time, hashlib, subprocess, shutil
from urllib.parse import unquote
import requests
from bs4 import BeautifulSoup

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 MicroMessenger/8.0"
HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Referer": "https://mp.weixin.qq.com/",
    "sec-ch-ua": '"Chromium";v="124", "Not-A.Brand";v="99"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "same-origin",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "Cache-Control": "max-age=0",
}

SESSION = requests.Session()
SESSION.headers.update(HEADERS)

# WeChat base reading CSS (faithful to rich_media_content)
BASE_CSS = r"""
*{box-sizing:border-box;}
html,body{margin:0;padding:0;background:#f5f5f5;}
body{font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue","PingFang SC","Hiragino Sans GB","Microsoft YaHei UI","Microsoft YaHei",Arial,sans-serif;}
.page-wrap{max-width:677px;margin:0 auto;background:#fff;min-height:100vh;}
.wx-header{padding:18px 22px 14px;border-bottom:1px solid #ececec;background:#fafafa;font-size:13px;color:#888;line-height:1.7;}
.wx-header .src{word-break:break-all;}
.wx-header .src a{color:#576b95;text-decoration:none;}
.wx-header .time{margin-top:4px;color:#999;}
.wx-title{font-size:22px;font-weight:bold;color:#000;line-height:1.4;padding:20px 22px 6px;letter-spacing:.5px;}
.wx-meta{padding:0 22px 14px;font-size:14px;color:#999;}
.wx-meta .acct{color:#576b95;}
.rich_media_content{padding:0 22px 30px;font-size:16px;color:#333;line-height:1.75;letter-spacing:.05em;word-wrap:break-word;overflow-wrap:break-word;visibility:visible!important;opacity:1!important;}
.rich_media_content *{max-width:100%;}
.rich_media_content p{clear:both;min-height:1em;margin:0;}
.rich_media_content img{height:auto;vertical-align:middle;border:0;display:block;margin:0 auto;max-width:100%!important;}
.rich_media_content section,.rich_media_content span,.rich_media_content div{box-sizing:border-box;}
.rich_media_content a{color:#576b95;text-decoration:none;word-break:break-all;}
.rich_media_content table{max-width:100%!important;border-collapse:collapse;}
.rich_media_content td{word-break:break-all;}
.wx-footer-note{padding:14px 22px 30px;font-size:12px;color:#bbb;text-align:center;}
@page{size:A4;margin:12mm;}
@media print{body{background:#fff;}.page-wrap{max-width:none;margin:0;}}
"""

def fetch_html(url, retries=5):
    """Fetch WeChat article HTML. Detects anti-bot verification pages and retries."""
    last = None
    for i in range(retries):
        # fresh session each attempt to rotate cookies
        s = requests.Session()
        s.headers.update(HEADERS)
        try:
            r = s.get(url, timeout=40)
            txt = r.text
            if r.status_code == 200 and "js_content" in txt:
                r.encoding = "utf-8"
                return r.text
            last = f"status={r.status_code} len={len(txt)} has_js={'js_content' in txt}"
        except Exception as e:
            last = str(e)
        # backoff: longer each time
        time.sleep(3 + i*3)
    raise RuntimeError(f"fetch failed {url}: {last}")

def ext_from_url(url, data_type=None):
    if data_type:
        dt = data_type.lower()
        if dt in ("jpeg","jpg"): return "jpg"
        if dt == "png": return "png"
        if dt == "gif": return "gif"
        if dt == "webp": return "webp"
    m = re.search(r'(jpg|jpeg|png|gif|webp)', url, re.I)
    if m:
        e = m.group(1).lower()
        return "jpg" if e in ("jpg","jpeg") else e
    return "jpg"

def download_asset(url, dest, retries=3):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return True
    for i in range(retries):
        try:
            r = SESSION.get(url, timeout=60, stream=True)
            if r.status_code == 200 and len(r.content) > 0:
                with open(dest, "wb") as f:
                    for chunk in r.iter_content(8192):
                        if chunk: f.write(chunk)
                if os.path.getsize(dest) > 0:
                    return True
        except Exception:
            pass
        time.sleep(1+i)
    return False

def sniff_ext(data):
    if data[:6] in (b'GIF87a', b'GIF89a'): return 'gif'
    if data[:8] == b'\x89PNG\r\n\x1a\n': return 'png'
    if data[:3] == b'\xff\xd8\xff': return 'jpg'
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP': return 'webp'
    if data[:2] == b'BM': return 'bmp'
    return 'bin'

def download_and_sniff(url, assets_dir, idx, want_gif=False):
    """Download url, sniff real format, save as image_NN.<ext>. Returns (basename, ok)."""
    # upgrade http -> https for mmbiz (http often returns 400)
    if url.startswith("http://mmbiz"):
        url = "https://" + url[len("http://"):]
    candidates = [url]
    if want_gif:
        # try to fetch animated gif: force wx_fmt=gif
        if 'wx_fmt=' in url:
            g = re.sub(r'wx_fmt=\w+', 'wx_fmt=gif', url)
        else:
            sep = '&' if '?' in url else '?'
            g = url + sep + 'wx_fmt=gif'
        candidates.insert(0, g)
    for cand in candidates:
        data = b''
        for i in range(3):
            try:
                r = SESSION.get(cand, timeout=60)
                if r.status_code == 200 and len(r.content) > 0:
                    data = r.content
                    break
            except Exception:
                pass
            time.sleep(1+i)
        if data:
            ext = sniff_ext(data)
            if want_gif and ext != 'gif' and cand != candidates[-1]:
                continue  # try next candidate (the original url)
            fname = f"image_{idx:02d}.{ext}"
            dest = os.path.join(assets_dir, fname)
            with open(dest, "wb") as f:
                f.write(data)
            return fname, True
    return None, False

def process_episode(ep, root_out, raw_cache_dir):
    num = ep["ep"]
    tag = f"{num:03d}"
    ep_dir = os.path.join(root_out, f"第{tag}集")
    assets_dir = os.path.join(ep_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    html_path = os.path.join(ep_dir, f"index{tag}.html")
    pdf_path = os.path.join(ep_dir, f"index{tag}.pdf")

    raw_path = os.path.join(raw_cache_dir, f"ep{tag}.html")
    if os.path.exists(raw_path):
        with open(raw_path, encoding="utf-8") as f:
            html = f.read()
    else:
        html = fetch_html(ep["url"])
        os.makedirs(raw_cache_dir, exist_ok=True)
        with open(raw_path, "w", encoding="utf-8") as f:
            f.write(html)
        time.sleep(1.0)

    soup = BeautifulSoup(html, "lxml")
    title = (soup.find("meta", property="og:title") or {}).get("content") if soup.find("meta", property="og:title") else ep.get("title")
    title = title or ep.get("title") or f"第{tag}集"

    js = soup.find(id="js_content")
    if js is None:
        raise RuntimeError("no js_content")

    # fix visibility
    if js.get("style"):
        js["style"] = re.sub(r'visibility\s*:\s*hidden|opacity\s*:\s*0', '', js["style"], flags=re.I)

    # --- Remove mini-program cards/links (bottom 小米汽车 cards) ---
    # 1) standalone mp card tags
    for sel in ["mp-common-mpcard","mp-miniprogram","mpcards","mp-common-miniprogram","mp-common-profilenode"]:
        for el in js.find_all(sel):
            el.decompose()
    # 2) anchors with data-miniprogram-appid:
    #    - if nearest block ancestor is a pure card (little text) -> remove whole block
    #    - else (inline link inside body text) -> remove only the anchor, keep text
    blocks_to_kill = []
    killed_ids = set()
    inline_anchors = []
    for a in js.find_all("a", attrs={"data-miniprogram-appid": True}):
        blk = None
        node = a
        for _ in range(6):
            par = node.parent
            if par is None or (par.name == "div" and par.get("id") == "js_content"):
                break
            node = par
            if node.name in ("section","p","figure","li","article","mp-common-mpcard"):
                blk = node
                break
        if blk is not None:
            txt = blk.get_text(" ", strip=True)
            if len(txt) < 30:
                if id(blk) not in killed_ids:
                    blocks_to_kill.append(blk)
                    killed_ids.add(id(blk))
                continue
        inline_anchors.append(a)
    for blk in blocks_to_kill:
        blk.decompose()
    for a in inline_anchors:
        # remove tight svg/g avatar wrapper if present, else just the anchor
        node = a
        par = node.parent
        # climb one level out of svg/g if wrapped
        if par is not None and par.name in ("g","svg"):
            node = par
            par = node.parent
        if par is not None and par.name in ("g","svg"):
            node = par
        node.decompose()

    # --- Images: set src from data-src; record data-type for ext detection ---
    url_datatype = {}
    imgs = js.find_all("img")
    for im in imgs:
        dsrc = im.get("data-src") or ""
        src = im.get("src") or ""
        real = dsrc if dsrc.startswith("http") else (src if src.startswith("http") else "")
        if real:
            im["src"] = real
            dt = im.get("data-type")
            if dt:
                url_datatype[real] = dt
        # remove lazy/data attrs that confuse
        for k in list(im.attrs.keys()):
            if k.startswith("data-") and k != "data-type":
                del im[k]
        # remove visibility hidden on imgs
        st = im.get("style") or ""
        st = re.sub(r'visibility\s*:\s*hidden|opacity\s*:\s*0', '', st, flags=re.I)
        if st.strip():
            im["style"] = st
        elif "style" in im.attrs:
            del im["style"]

    # --- Video iframes / videosnaps -> static figure (with poster if available) ---
    def make_video_figure(caption, poster_url=None):
        fig = soup.new_tag("figure")
        fig["style"] = "text-align:center;padding:8px 0;margin:10px 0;border:1px solid #eee;border-radius:6px;background:#fafafa;"
        if poster_url:
            im = soup.new_tag("img")
            im["src"] = poster_url
            im["style"] = "max-width:100%;border-radius:4px;"
            fig.append(im)
        note = soup.new_tag("div")
        note.string = f"[视频] {caption}" if caption else "[视频]"
        note["style"] = "color:#999;font-size:13px;margin-top:6px;"
        fig.append(note)
        return fig

    video_posters = []  # (url) to download later
    for ifr in js.find_all("iframe"):
        cls = " ".join(ifr.get("class") or [])
        ds = (ifr.get("data-src") or ifr.get("src") or "")
        is_video = ("video" in cls.lower()) or ("video" in ds.lower()) or ("v.qq.com" in ds) or ("readtemplate" in ds) or ("mpvideo" in ds.lower())
        if is_video:
            cover = ifr.get("data-cover") or ""
            poster_url = None
            if cover:
                poster_url = unquote(cover)
                if poster_url.startswith("http"):
                    video_posters.append(poster_url)
            cap = ifr.get("data-vidtype") or ""
            fig = make_video_figure("视频内容", poster_url)
            ifr.replace_with(fig)
    for vs in js.find_all("mp-common-videosnap") + js.find_all("mpvoice") + js.find_all("mpvideo"):
        cover = vs.get("data-cover") or vs.get("data-src") or ""
        poster_url = None
        if cover and cover.startswith("http") and "mmbiz" in cover:
            poster_url = cover
            video_posters.append(poster_url)
        cap = vs.get("data-desc") or vs.get_text(" ", strip=True) or "视频/音频内容"
        fig = make_video_figure(cap, poster_url)
        vs.replace_with(fig)

    # serialize content
    content_html = str(js)

    # --- Collect all remote image URLs (mmbiz + res.wx + others in url()/src) ---
    url_set = set(re.findall(r'https?://[^\s"\'()<>]+\.(?:jpg|jpeg|png|gif|webp)[^\s"\'()<>]*', content_html, re.I))
    url_set |= set(re.findall(r'https?://mmbiz\.qpic\.cn/[^\s"\'()<>]+', content_html, re.I))
    url_set |= set(re.findall(r'https?://res\.wx\.qq\.com/[^\s"\'()<>]+\.(?:jpg|jpeg|png|gif|webp)[^\s"\'()<>]*', content_html, re.I))
    url_set |= set(video_posters)  # video poster covers

    # clean assets dir (remove stale files from prior runs)
    for f in os.listdir(assets_dir):
        try: os.remove(os.path.join(assets_dir, f))
        except Exception: pass

    # download & build replacement map (sniff real format from magic bytes)
    mapping = {}
    idx = 0
    for u in sorted(url_set):
        idx += 1
        real = u.replace('&amp;', '&')
        want_gif = (url_datatype.get(real) == 'gif')
        fname, ok = download_and_sniff(real, assets_dir, idx, want_gif=want_gif)
        if ok and fname:
            path = "assets/" + fname
            mapping[u] = path
            if real != u:
                mapping[real] = path
        else:
            mapping[u] = u
            if real != u:
                mapping[real] = u

    # apply replacements (longest first)
    for u in sorted(mapping.keys(), key=len, reverse=True):
        content_html = content_html.replace(u, mapping[u])

    # --- Assemble page ---
    pub = ep.get("pub") or ""
    if not pub:
        # fall back to article's var ct (unix timestamp) for episodes w/o xlsx pub time
        mct = re.search(r'var ct = "(\d+)"', html)
        if mct:
            import datetime as _dt
            try:
                pub = _dt.datetime.fromtimestamp(int(mct.group(1))).strftime("%Y-%m-%d %H:%M")
            except Exception:
                pub = ""
        if not pub:
            pub = "（原文未标注发布时间）"
    src_link = ep["url"]
    header = (
        '<div class="wx-header">'
        f'<div class="src">原文链接：<a href="{src_link}" target="_blank">{src_link}</a></div>'
        f'<div class="time">发布时间：{pub}</div>'
        '</div>'
    )
    acct = "小米汽车"
    meta = f'<div class="wx-meta"><span class="acct">{acct}</span></div>'
    full = (
        '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{title}</title><style>{BASE_CSS}</style></head><body>'
        '<div class="page-wrap">'
        f'{header}'
        f'<h1 class="wx-title">{title}</h1>'
        f'{meta}'
        f'{content_html}'
        '<div class="wx-footer-note">— 内容完 —</div>'
        '</div></body></html>'
    )
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(full)
    return html_path, pdf_path, len(mapping)

def render_pdf(html_path, pdf_path, timeout=90):
    file_url = "file:///" + os.path.abspath(html_path).replace("\\", "/").lstrip("/")
    cmd = [EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
           "--virtual-time-budget=8000", f"--print-to-pdf={pdf_path}", file_url]
    try:
        subprocess.run(cmd, timeout=timeout, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    except subprocess.TimeoutExpired:
        pass
    return os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000

if __name__ == "__main__":
    import json
    epsf = sys.argv[2] if len(sys.argv) > 2 else r"D:\source\Repos\MiCarQA\work\episodes_1_190.json"
    eps = json.load(open(epsf, encoding="utf-8"))
    target_num = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    ep = next(e for e in eps if e["ep"] == target_num)
    root_out = r"D:\source\Repos\MiCarQA\小米汽车答网友问"
    raw_cache = r"D:\source\Repos\MiCarQA\work\rawl"
    hp, pp, n = process_episode(ep, root_out, raw_cache)
    ok = render_pdf(hp, pp)
    print("HTML:", hp, "assets:", n)
    print("PDF ok:", ok, "size:", os.path.getsize(pp) if os.path.exists(pp) else 0)
