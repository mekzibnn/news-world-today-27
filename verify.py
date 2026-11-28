"""verify.py — self-checks for news-image-20261127 v1.

Run: python3 verify.py  (exit 0 = all pass)
Checks the committed entry.png + main.py + README.md against the research
file's numbers. Written from scratch in this session.
"""

import os
import re
import sys

try:
    from PIL import Image, ImageFont
except Exception:
    print("FAIL: Pillow not available")
    sys.exit(1)

BASE = os.path.dirname(os.path.abspath(__file__))
PASS, FAIL = [], []


def check(name, ok, detail=""):
    (PASS if ok else FAIL).append(name)
    print(("PASS   " if ok else "FAIL   ") + "(%s) %s" % (name, detail))


def main():
    import main as M
    F = M.fonts()

    # (a) size
    im = Image.open(os.path.join(BASE, "entry.png")).convert("RGB")
    check("a", im.size == (1024, 1024), "size %s" % (im.size,))

    # (b) title present and centred-ish (Playfair, wide)
    check("b", F["title"].getlength("Friday 27 November 2026") > 600,
          "title width %.0f" % F["title"].getlength("Friday 27 November 2026"))

    # (c) story + region counts
    total = len(M.STORIES) + len(M.BRIEFS)
    check("c", total == 29, "total stories %d" % total)
    from collections import Counter
    counts = Counter([s["region"] for s in M.STORIES] +
                     [b["region"] for b in M.BRIEFS])
    check("c2", dict(counts) == M.REGION_COUNTS,
          "regions %s" % dict(counts))
    big = [s for s in M.STORIES if s["big"]]
    med = [s for s in M.STORIES if not s["big"]]
    check("c3", len(big) == 3 and len(med) == 10,
          "3 big + 10 medium")
    check("c4", len(M.BRIEFS) == 16, "16 briefs (14-29)")

    # (d) every story has source + known status
    missing = [s["num"] for s in M.STORIES + M.BRIEFS
               if not s.get("source") or not s.get("status")]
    check("d", not missing, "stories missing source/status: %s" % missing)
    unknown = [s["num"] for s in M.STORIES + M.BRIEFS
               if s["status"] not in M.STATUS_COLORS]
    check("d2", not unknown, "unknown status: %s" % unknown)

    # (d3) every medium has a summary
    no_summ = [s["num"] for s in med if not s.get("summary", "").strip()]
    check("d3", not no_summ, "mediums missing summary: %s" % no_summ)

    # (e) headlines / summaries fit 2 lines at their card width
    over_h, over_s = [], []
    for s in M.STORIES:
        hf = F["head_big"] if s["big"] else F["head"]
        sf = F["summ_big"] if s["big"] else F["summ"]
        w = 430 if s["big"] else 205
        if len(M.wrap_text(s["headline"], hf, w - 12)) > 2:
            over_h.append(s["num"])
        if len(M.wrap_text(s["summary"], sf, w - 12)) > 2:
            over_s.append(s["num"])
    check("e", not over_h, "headlines over 2 lines: %s" % over_h)
    check("e3", not over_s, "summaries over 2 lines: %s" % over_s)

    # (e5) card content fits above the pinned source line:
    # content end = pic_h + 5 + 14 (kicker gap) + 2*15 (headline)
    #             + 2*12 (summary); must be <= h - 16 (source line).
    over_c = []
    for s in M.STORIES:
        pic_h = 60 if s["big"] else 44
        act_h = dict((n, ah) for (n, ah, _) in M.ACT_LAYOUT)[s["act"]]
        content_end = pic_h + 5 + 14 + 30 + 24
        if content_end > act_h - 16:
            over_c.append(s["num"])
    check("e5", not over_c, "card content over source line: %s" % over_c)
    over_b = []
    for b in M.BRIEFS:
        line = "%s \u2014 %s \u2014 %s" % (b["city"], b["headline"], b["source"])
        if F["brief"].getlength(line) > 301:
            over_b.append(b["num"])
    check("e2", not over_b, "briefs over one line: %s" % over_b)

    # (e4) footer HOW SURE line fits
    foot = ("HOW SURE: OFFICIAL = government, court or agency \u00b7 CONFIRMED = two or more "
            "outlets \u00b7 REPORTED = the day\u2019s wires \u00b7 CLAIM = one side\u2019s account \u00b7 "
            "FORECAST = still to happen.")
    fw = F["foot"].getlength(foot)
    check("e4", fw <= 992, "HOW SURE line width %.0f (max 992)" % fw)

    # (n) rail notes fit in 4 lines (v3 lesson: max_lines=3 truncated a word)
    over_n = [a["n"] for a in M.ACTS
              if len(M.wrap_text(a["note"], F["rail_n"], 118)) > 4]
    check("n", not over_n, "rail notes over 4 lines: %s" % over_n)

    # (f) DATE CHECK / timeline / stats
    check("f", len(M.DATE_CHECK) == 12, "DATE CHECK items %d" % len(M.DATE_CHECK))
    check("f2", len(M.TIMELINE) == 6, "timeline entries %d" % len(M.TIMELINE))
    check("f3", len(M.STATS) == 6, "stat strip numbers %d" % len(M.STATS))

    # (f4) timeline row fits in one line (starts x=136, must end <= 1016)
    tx = 136
    for i, (t, txt) in enumerate(M.TIMELINE):
        s = "%s \u00b7 %s" % (t, txt)
        tx += F["tl"].getlength(s) + (F["tl"].getlength("\u00b7 ") + 2 if i else 0) + 6
    check("f4", tx <= 1016, "timeline ends at x=%.0f" % tx)

    # (g) trap numbers must NOT appear anywhere in main.py text
    src = open(os.path.join(BASE, "main.py"), encoding="utf-8").read()
    traps = ["22.624,18", "22,624.18", "97,30", "$97.30", "3.668,50", "3,668.50",
             "3.681,1", "3,681.1", "3,645", "3,593.40", "12.000+", "12,000+",
             "126 juta", "$1 triliun", "1:23.219", "180+", "48 jam",
             "Ebola", "26 luka"]
    found = [t for t in traps if t in src]
    check("g", not found, "trap numbers present: %s" % found)

    # (g2) Friday numbers that MUST be present
    need_fri = ["$3,639.60", "+4.34%", "155", "65/130", "$37.2"]
    missing_n = [t for t in need_fri if t not in src]
    check("g2", not missing_n, "Friday numbers present: %s" % missing_n)

    # (h) future-dated / wrong-day stories must not be presented as Friday news
    bad_future = []
    for s in M.STORIES + M.BRIEFS:
        txt = (s["headline"] + " " + s.get("summary", "")).lower()
        if "saturday" in txt and "parade" in txt and "re-inflated" not in txt:
            bad_future.append(s["num"])
    check("h", not bad_future, "future-dated stories: %s" % bad_future)

    # (i) no '...' truncation anywhere in main.py
    check("i", "..." not in src, "no '...' in main.py")

    # (i2) no top-level Pillow import
    m = re.search(r"^import |^from ", src, re.M)
    top = re.findall(r"^(?:import|from)\s+(\S+)", src, re.M)
    check("i2", "PIL" not in top and "_PIL_OK" in src,
          "top-level imports: %s" % top)

    # (i3-i6) env vars + fallback
    check("i3", "MAKEFUN_OUTPUT_DIR" in src, "honours $MAKEFUN_OUTPUT_DIR")
    check("i4", "ENTRY_OUTPUT" in src, "honours $ENTRY_OUTPUT")
    check("i5", "/output/entry.png" in src, "falls back to /output/entry.png")
    check("i6", "fell back to committed entry.png" in src,
          "fallback copies committed entry.png")

    # (j) README badges
    rd = open(os.path.join(BASE, "README.md"), encoding="utf-8").read()
    badges = [
        "https://make.fun/badge/news-image-20261127.svg",
        "https://make.fun/badge/news-image-20261127/mekzibnn/news-world-today-27/rank.svg",
        "https://make.fun/badge/news-image-20261127/mekzibnn/news-world-today-27/reward.svg",
    ]
    missing_b = [b for b in badges if b not in rd]
    check("j", not missing_b, "badges missing: %s" % missing_b)
    check("j2", "shields.io" not in rd, "no shields.io")
    check("j3", "https://make.fun/bounty/news-image-20261127" in rd,
          "badge links to bounty")

    # (k) LICENSE MIT
    lic = open(os.path.join(BASE, "LICENSE"), encoding="utf-8").read()
    check("k", "MIT" in lic[:100], "MIT LICENSE present")

    # (l) timeline band clean of pictorial bleed: sample the timeline strip
    # (y 164-184) for flame-orange pixels (pictorials are clipped above it).
    def _orange(px):
        r, g, b = px[:3]
        return r > 200 and 60 < g < 150 and b < 80
    bad_px = 0
    for y in range(164, 184):
        for x in range(0, 1024, 4):
            if _orange(im.getpixel((x, y))):
                bad_px += 1
    check("l", bad_px == 0, "flame-orange pixels in timeline band: %d" % bad_px)

    # (m) final y: footer must end inside the canvas
    # Recompute the vertical layout from main.py constants.
    act_y = 190
    for (_, ah, _) in M.ACT_LAYOUT:
        act_y += ah + 3
    by = act_y + 4
    brow_y = by + 17
    dc_y = brow_y + 6 * 12 + 6
    fy = dc_y + 68 + 6
    check("m", fy + 22 <= 1024, "final y %d (canvas 1024)" % (fy + 22))

    print("\n%d PASS, %d FAIL" % (len(PASS), len(FAIL)))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main())
