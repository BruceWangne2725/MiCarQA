# -*- coding: utf-8 -*-
"""Batch builder for episodes 1..190."""
import sys, os, json, time, random, traceback
sys.path.insert(0, r"D:\source\Repos\MiCarQA\work")
os.chdir(r"D:\source\Repos\MiCarQA")
import wxbuild

EPS_FILE = r"D:\source\Repos\MiCarQA\work\episodes_1_190.json"
ROOT_OUT = r"D:\source\Repos\MiCarQA\小米汽车答网友问"
RAW_CACHE = r"D:\source\Repos\MiCarQA\work\rawl"
LOG = r"D:\source\Repos\MiCarQA\work\batch_log.txt"

def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def exists_ok(ep):
    tag = f"{ep:03d}"
    h = os.path.join(ROOT_OUT, f"第{tag}集", f"index{tag}.html")
    p = os.path.join(ROOT_OUT, f"第{tag}集", f"index{tag}.pdf")
    return (os.path.exists(h) and os.path.getsize(h) > 2000
            and os.path.exists(p) and os.path.getsize(p) > 5000)

def main():
    eps = json.load(open(EPS_FILE, encoding="utf-8"))
    eps = sorted(eps, key=lambda e: e["ep"])
    total = len(eps)
    done = 0; skipped = 0; failed = 0
    log(f"==== BATCH START total={total} ====")
    for i, ep in enumerate(eps, 1):
        num = ep["ep"]
        tag = f"{num:03d}"
        if exists_ok(num):
            skipped += 1
            if i % 20 == 0:
                log(f"[{i}/{total}] skip 第{tag}集 (already done) skipped={skipped}")
            continue
        t0 = time.time()
        try:
            hp, pp, n = wxbuild.process_episode(ep, ROOT_OUT, RAW_CACHE)
            ok = wxbuild.render_pdf(hp, pp)
            dt = time.time() - t0
            if ok and os.path.getsize(pp) > 5000:
                done += 1
                log(f"[{i}/{total}] OK 第{tag}集 assets={n} pdf={os.path.getsize(pp)//1024}KB {dt:.1f}s done={done} skip={skipped} fail={failed}")
            else:
                failed += 1
                log(f"[{i}/{total}] FAIL-PDF 第{tag}集 ok={ok} {dt:.1f}s")
        except Exception as e:
            failed += 1
            log(f"[{i}/{total}] ERROR 第{tag}集 {type(e).__name__}: {e}")
            log(traceback.format_exc().strip().splitlines()[-1])
        # polite delay between episodes (only when we fetched)
        time.sleep(random.uniform(0.6, 1.4))
    log(f"==== BATCH END done={done} skipped={skipped} failed={failed} total={total} ====")

if __name__ == "__main__":
    main()
