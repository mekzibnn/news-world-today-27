"""verify.py — self-checks for news-image-20261127 v2 (written from scratch).

Checks the rendered entry.png + main.py data + README + LICENSE.
Exit 0 = all pass. Prints PASS/FAIL per check.
"""
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

spec = importlib.util.spec_from_file_location("entry_main", os.path.join(HERE, "main.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

try:
    from PIL import Image, ImageDraw
    _PIL_OK = True
except Exception:
    _PIL_OK = False

PASS = 0
FAIL = 0

def check(tag, ok, msg):
    global PASS, FAIL
    if ok:
        PASS += 1
        print("PASS   (%s) %s" % (tag, msg))
    else:
        FAIL += 1
        print("FAIL   (%s) %s" % (tag, msg))

def main():
    src = open(os.path.join(HERE, "main.py")).read()
    img = Image.open(os.path.join(HERE, "entry.png")).convert("RGB") if _PIL_OK else None
    d = ImageDraw.Draw(img) if _PIL_OK else None
    F = M.Fonts() if _PIL_OK else None

    # (a) size
    check("a", img is not None and img.size == (1024, 1024),
          "size %s" % (img.size if img is not None else None,))

    # (b) title width
    if _PIL_OK:
        tw = M.text_w(d, "Friday 27 November 2026", F.title)
        check("b", 400 < tw < 1000, "title width %.0f" % tw)

    # (c) total stories = 40 (13 pictorials + 27 briefs)
    total = len(M.STORIES) + len(M.BRIEFS)
    check("c", total == 40, "total stories %d" % total)

    # (c2) region counts computed from data match declared counts, sum 40
    counts = {}
    for s in M.STORIES + M.BRIEFS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    check("c2", counts == M.REGION_COUNTS and sum(counts.values()) == 40,
          "regions %s" % (counts,))

    # (c3) 3 big + 10 medium
    bigs = [s for s in M.STORIES if s["big"]]
    meds = [s for s in M.STORIES if not s["big"]]
    check("c3", len(bigs) == 3 and len(meds) == 10,
          "%d big + %d medium" % (len(bigs), len(meds)))

    # (c4) 27 briefs numbered 14-40
    nums = sorted(b["num"] for b in M.BRIEFS)
    check("c4", len(M.BRIEFS) == 27 and nums == list(range(14, 41)),
          "%d briefs (14-40)" % len(M.BRIEFS))

    # (d) every story has source + status
    missing = [s["num"] for s in M.STORIES + M.BRIEFS
               if not s.get("source") or not s.get("status")]
    check("d", not missing, "stories missing source/status: %s" % missing)

    # (d2) status values known
    unknown = [s["num"] for s in M.STORIES + M.BRIEFS
               if s["status"] not in M.STATUS_COLORS]
    check("d2", not unknown, "unknown status: %s" % unknown)

    # (d3) mediums have summaries
    nosum = [s["num"] for s in meds if not s.get("summary")]
    check("d3", not nosum, "mediums missing summary: %s" % nosum)

    # (e) headlines <= 2 lines (measured with real fonts)
    if _PIL_OK:
        over = []
        for s in M.STORIES:
            hf = F.head_big if s["big"] else F.head_med
            mw = 408 if s["big"] else 188
            if len(M.wrap(d, s["headline"], hf, mw)) > 2:
                over.append(s["num"])
        check("e", not over, "headlines over 2 lines: %s" % over)

        # (e3) summaries <= 2 lines
        over3 = []
        for s in M.STORIES:
            sf = F.sum_big if s["big"] else F.sum_med
            mw = 408 if s["big"] else 188
            if len(M.wrap(d, s["summary"], sf, mw)) > 2:
                over3.append(s["num"])
        check("e3", not over3, "summaries over 2 lines: %s" % over3)

        # (e5) big-card content must clear the SOURCE line (WHY/source overlap)
        bad5 = []
        for s in bigs:
            pic_h = 35
            ky = pic_h + 4
            hy = ky + 13
            hl = M.wrap(d, s["headline"], F.head_big, 408)[:2]
            sy = hy + len(hl) * 20 + 2
            sl = M.wrap(d, s["summary"], F.sum_big, 408)[:2]
            cur = sy + len(sl) * 12 + 2
            why_end = cur + 12
            src_y = 150 - 14  # card height 150, source at h-14
            if why_end + 2 > src_y:
                bad5.append(s["num"])
        check("e5", not bad5, "big-card WHY over source line: %s" % bad5)

        # (e6) source line must clear the status badge on every card
        bad6 = []
        for s in M.STORIES:
            wdt = 424 if s["big"] else 204
            src_txt = "SOURCE: " + s["source"]
            bw = M.text_w(d, s["status"], F.badge) + 8
            bx = wdt - 8 - bw
            if M.text_w(d, src_txt, F.source) + 8 > bx:
                bad6.append(s["num"])
        check("e6", not bad6, "source over badge: %s" % bad6)

        # (e2) briefs fit one line in their column
        over2 = []
        for b in M.BRIEFS:
            line = "%d %s \u2014 %s \u2014 %s" % (
                b["num"], b["city"], b["headline"],
                b["source"] + (" \u00b7 " + b["status"] if b["status"] != "REPORTED" else ""))
            if M.text_w(d, line, F.brief) > 330:
                over2.append(b["num"])
        check("e2", not over2, "briefs over one line: %s" % over2)

        # (e4) HOW SURE footer line fits
        foot = ("HOW SURE: OFFICIAL = government, court or agency \u00b7 CONFIRMED = two or more "
                "outlets \u00b7 REPORTED = the day\u2019s wires \u00b7 CLAIM = one side\u2019s account \u00b7 "
                "FORECAST = still to happen.")
        check("e4", M.text_w(d, foot, F.footer) <= 992,
              "HOW SURE line width %.0f (max 992)" % M.text_w(d, foot, F.footer))

        # (n) rail notes <= 4 lines
        overn = [a["n"] for a in M.ACTS
                 if len(M.wrap(d, a["note"], F.rail_note, 104)) > 4]
        check("n", not overn, "rail notes over 4 lines: %s" % overn)

        # (o) WHY IT MATTERS on all 3 bigs, exactly 1 line
        bad_o = [s["num"] for s in bigs
                 if not s.get("why") or
                 len(M.wrap(d, "WHY IT MATTERS: " + s["why"], F.why, 408)) != 1]
        check("o", not bad_o, "bigs missing 1-line WHY IT MATTERS: %s" % bad_o)

    # (f) DATE CHECK 12 items
    check("f", len(M.DATE_CHECK) == 12, "DATE CHECK items %d" % len(M.DATE_CHECK))

    # (f2) timeline 6 entries
    check("f2", len(M.TIMELINE) == 6, "timeline entries %d" % len(M.TIMELINE))

    # (f2b) every timeline entry has a verified HH:MM time
    bad_t = [(tm, lbl) for tm, lbl in M.TIMELINE
             if not re.match(r"^\d{2}:\d{2}$", tm)]
    check("f2b", not bad_t, "timeline entries without a time: %s" % bad_t)

    # (f3) stat strip 6 numbers
    check("f3", len(M.STATS) == 6, "stat strip numbers %d" % len(M.STATS))

    # (f4) timeline ends inside the canvas (measure)
    if _PIL_OK:
        tx = 118
        for tm, lbl in M.TIMELINE:
            tx += M.text_w(d, tm, F.timeline) + 4 + M.text_w(d, lbl, F.timeline) + 18
        check("f4", tx <= 1024, "timeline ends at x=%.0f" % tx)

    # (g) trap numbers must NOT appear in the source
    traps = ["$3,645", "$3,668", "180+", "126 juta", "$1 triliun", "113,87",
             "113.87", "19th ship", "48 jam", "$97,30", "22.624"]
    present = [t for t in traps if t in src]
    check("g", not present, "trap numbers present: %s" % present)

    # (g2) Friday numbers that MUST be present
    need_fri = ["$3,639.60", "+4.34%", "155", "123", "114.81", "15th", "65 of 130"]
    missing_n = [t for t in need_fri if t not in src]
    check("g2", not missing_n, "Friday numbers missing: %s" % missing_n)

    # (h) no future-dated story presented as Friday news
    bad_future = []
    for s in M.STORIES + M.BRIEFS:
        txt = (s["headline"] + " " + s.get("summary", "")).lower()
        if "saturday" in txt and "re-inflat" not in txt and "sat." not in txt:
            bad_future.append(s["num"])
        if "sunday" in txt and "vote" not in txt and "race" not in txt:
            bad_future.append(s["num"])
    check("h", not bad_future, "future-dated stories: %s" % bad_future)

    # (i) no '...' in main.py
    check("i", "..." not in src, "no '...' in main.py")

    # (i2) top-level imports: only os/shutil/sys (no Pillow at top level)
    top = []
    for line in src.splitlines():
        if line.startswith("import ") or line.startswith("from "):
            if "try:" in src.split(line)[0][-200:]:
                continue
            top.append(line.strip())
    pil_top = [t for t in top if "PIL" in t or "Pillow" in t]
    check("i2", not pil_top, "top-level imports: %s" % top)

    # (i3)-(i6) output-dir rules
    check("i3", "MAKEFUN_OUTPUT_DIR" in src, "honours $MAKEFUN_OUTPUT_DIR")
    check("i4", "ENTRY_OUTPUT" in src, "honours $ENTRY_OUTPUT")
    check("i5", '"/output/entry.png"' in src, "falls back to /output/entry.png")
    check("i6", "shutil.copyfile(committed" in src,
          "fallback copies committed entry.png")

    # (j) README badges exact
    readme = open(os.path.join(HERE, "README.md")).read()
    need_badges = [
        "https://make.fun/badge/news-image-20261127.svg",
        "https://make.fun/badge/news-image-20261127/mekzibnn/news-world-today-27/rank.svg",
        "https://make.fun/badge/news-image-20261127/mekzibnn/news-world-today-27/reward.svg",
    ]
    missing_b = [b for b in need_badges if b not in readme]
    check("j", not missing_b, "badges missing: %s" % missing_b)
    check("j2", "shields.io" not in readme, "no shields.io")
    check("j3", "https://make.fun/bounty/news-image-20261127" in readme,
          "badge links to bounty")

    # (k) MIT LICENSE
    lic = open(os.path.join(HERE, "LICENSE")).read()
    check("k", "MIT" in lic[:200], "MIT LICENSE present")

    # (l) flame-orange pixels in the timeline band (y 156-176)
    if _PIL_OK:
        orange = 0
        for yy in range(156, 177):
            for xx in range(0, 1024):
                r, g, b = img.getpixel((xx, yy))
                if r > 180 and 60 < g < 170 and b < 100:
                    orange += 1
        check("l", orange == 0, "flame-orange pixels in timeline band: %d" % orange)

    # (m) final y from a fresh render fits the canvas
    if _PIL_OK:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "entry.png")
            final_y = M.render(out)
        check("m", final_y <= 1024, "final y %d (canvas 1024)" % final_y)

    print("\n%d PASS, %d FAIL" % (PASS, FAIL))
    return 1 if FAIL else 0

if __name__ == "__main__":
    sys.exit(main())
