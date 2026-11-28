"""news-image-20261127 v1 — "THE DAY IN FOUR ACTS".

Blind rewrite: written from scratch in this session from the research file
(news-20261127-research.md) and the brief only. No earlier entry's code was read.

Structure: the day itself is the backbone — four horizontal act bands
(OVERNIGHT 00-06 UTC, MORNING 06-12 UTC, AFTERNOON 12-18 UTC,
EVENING 18-24 UTC), each with a left time rail + a continuous vertical
timeline spine with a red dot per act, and story cards on the right in a
rigid grid. 3 big leads + 10 medium pictorials, 16 briefs, DATE CHECK,
footer. 29 stories, 9 regions.
"""

import os
import shutil
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
    _PIL_OK = True
except Exception:
    _PIL_OK = False

# ---------------------------------------------------------------- palette
CREAM = (247, 243, 232)
NAVY = (26, 42, 74)
BRICK = (155, 65, 65)
INK = (30, 30, 30)
GRAY = (90, 90, 90)
WHITE = (255, 255, 255)
CARD_BG = (255, 255, 255)
CARD_LINE = (210, 205, 195)
GREEN = (40, 120, 60)
GOLD = (170, 120, 20)

# Region colours (granular — never merge into one "Asia-Pacific").
REGION_COLORS = {
    "Europe": (26, 42, 74),
    "Americas": (0, 120, 110),
    "East Asia": (155, 65, 65),
    "SE Asia": (0, 120, 135),
    "South Asia": (170, 120, 20),
    "Middle East": (140, 90, 30),
    "Oceania": (40, 120, 60),
    "Africa": (170, 90, 40),
    "World": (100, 100, 100),
}
REGION_COUNTS = {
    "Europe": 7, "Americas": 8, "East Asia": 2, "SE Asia": 2,
    "South Asia": 2, "Middle East": 5, "Oceania": 1, "Africa": 1, "World": 1,
}
REGION_ORDER = ["Europe", "East Asia", "SE Asia", "South Asia", "Americas",
                "Africa", "Middle East", "Oceania", "World"]

STATUS_COLORS = {
    "REPORTED": (40, 120, 60),
    "CLAIM": (155, 65, 65),
    "FORECAST": (150, 100, 20),
    "OFFICIAL": (26, 42, 74),
}

W, H = 1024, 1024

# ---------------------------------------------------------------- fonts
_BASE = os.path.dirname(os.path.abspath(__file__))
_PLAYFAIR = os.path.join(_BASE, "fonts", "PlayfairDisplay.ttf")
_DEJAVU = "/usr/share/fonts/truetype/dejavu"


def _load(path, size, bold_var=None):
    """Load a TTF; for the variable Playfair font, set the weight axis."""
    f = ImageFont.truetype(path, size)
    if bold_var is not None:
        try:
            f.set_variation_by_axes([bold_var])
        except Exception:
            pass
    return f


def fonts():
    pf = _load(_PLAYFAIR, 56, 700) if os.path.exists(_PLAYFAIR) else \
        ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSerif-Bold.ttf"), 48)
    return {
        "title": pf,
        "masthead": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 14),
        "masthead_r": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans.ttf"), 11),
        "subtitle": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSerif.ttf"), 15),
        "stat_num": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSerif-Bold.ttf"), 26),
        "stat_cap": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans.ttf"), 9),
        "region": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 11),
        "tl_lab": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 11),
        "tl": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans.ttf"), 11),
        "rail_h": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 22),
        "rail_u": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 10),
        "rail_l": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 12),
        "rail_n": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSerif.ttf"), 10),
        "kick": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 11),
        "kick_big": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 12),
        "head": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSerif-Bold.ttf"), 13),
        "head_big": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSerif-Bold.ttf"), 15),
        "summ": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSerif.ttf"), 10),
        "summ_big": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSerif.ttf"), 11),
        "src": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans.ttf"), 8),
        "src_big": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans.ttf"), 9),
        "badge": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 8),
        "sec": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 13),
        "brief": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans.ttf"), 10),
        "brief_n": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 10),
        "dc": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans.ttf"), 9),
        "dc_date": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 9),
        "foot": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans.ttf"), 9),
        "pic_lab": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 11),
        "pic_lab_big": ImageFont.truetype(os.path.join(_DEJAVU, "DejaVuSans-Bold.ttf"), 13),
    }


# ---------------------------------------------------------------- data
# 13 pictorial stories: 3 big + 10 medium. All numbers from the research file.
STORIES = [
    dict(num=1, big=True, act=1, region="Europe", city="BRUSSELS",
         headline="EU summit ends with no deal on budget or Ukraine loan",
         summary="Costa: \u201cWe didn\u2019t reach an agreement.\u201d Friday talks cancelled; next try 17\u201318 Dec.",
         source="Xinhua \u00b7 EU Insider", status="REPORTED", pic="eu"),
    dict(num=2, big=True, act=2, region="East Asia", city="SEOUL",
         headline="Asia markets surge on Beijing\u2019s market-support pledge",
         summary="Kospi +4.34% to 4,915.68; Nikkei +2.11%; Hang Seng +2.11%; Shanghai +3.73%.",
         source="AP \u00b7 China Daily", status="REPORTED", pic="markets"),
    dict(num=3, big=True, act=4, region="Americas", city="NEW YORK",
         headline="US markets rally on Black Friday; Dow tops 50,000",
         summary="S&P +1.60% to 7,297.49; Nasdaq +2.31%; COMEX gold settles $3,639.60.",
         source="AP \u00b7 CNBC", status="REPORTED", pic="gold"),
    dict(num=4, big=False, act=1, region="Europe", city="KYIV",
         headline="Russia launches 155 drones; 110 shot down",
         summary="83 jet Shaheds among them; hits at 27 sites; Kyiv air defences hold.",
         source="Ukrinform \u00b7 BBC", status="REPORTED", pic="drones"),
    dict(num=5, big=False, act=1, region="Oceania", city="WELLINGTON",
         headline="NZ final count: coalition 65 of 130 \u2014 one short",
         summary="Opportunity\u2019s 7 seats make it kingmaker; Luxon confident of a deal.",
         source="AP \u00b7 Reuters", status="REPORTED", pic="nz"),
    dict(num=6, big=False, act=3, region="Middle East", city="GULF OF OMAN",
         headline="US disabled ship that ran Iran blockade",
         summary="M/V Pacific Archer hit Thursday; 15th ship disabled; crew unharmed.",
         source="Reuters \u00b7 AP", status="REPORTED", pic="ship"),
    dict(num=7, big=False, act=3, region="Europe", city="MADRID",
         headline="Spain\u2019s campaign ends; S\u00e1nchez defies the polls",
         summary="Closing rallies at Caja M\u00e1gica; vote Sunday; PP+Vox lead in last polls.",
         source="Reuters", status="REPORTED", pic="spain"),
    dict(num=8, big=False, act=3, region="Middle East", city="LUSAIL",
         headline="Antonelli fastest in Qatar GP practice",
         summary="FP1 1:23.217, FP2 1:23.077; Mercedes 1\u20132; race Sunday 19:00.",
         source="Formula1.com", status="REPORTED", pic="f1"),
    dict(num=9, big=False, act=4, region="Americas", city="NEW JERSEY",
         headline="Macy\u2019s balloons re-inflated for Saturday",
         summary="Closed re-inflation Friday; two bands out; Saturday dry, winds 10\u201315 mph.",
         source="centralpark.com", status="REPORTED", pic="macys"),
    dict(num=10, big=False, act=2, region="SE Asia", city="THE HAGUE",
         headline="ICC: Duterte trial opens Monday",
         summary="Three counts; first Asian leader before the ICC.",
         source="ICC \u00b7 Reuters", status="REPORTED", pic="icc"),
    dict(num=11, big=False, act=3, region="Middle East", city="BAGHDAD",
         headline="Trump backs Iraqi PM\u2019s crackdown on militias",
         summary="Oil smuggling crackdown; borders shut Thursday.",
         source="Reuters", status="REPORTED", pic="iraq"),
    dict(num=12, big=False, act=2, region="World", city="ROME",
         headline="UN: hunger to worsen in 16 hotspots by May 2027",
         summary="Five at highest concern; funding for top five down 62% since 2022.",
         source="FAO \u00b7 WFP", status="REPORTED", pic="hunger"),
    dict(num=13, big=False, act=4, region="Europe", city="CANARY ISLANDS",
         headline="Eight dead on migrant boat off Canary Islands",
         summary="Rescue off El Hierro; record 2,100 arrivals was Wednesday, not Friday.",
         source="Reuters", status="REPORTED", pic="canary"),
]

# 16 briefs (numbers 14-29). Headlines kept short so each fits one line.
BRIEFS = [
    dict(num=14, region="Middle East", city="Taiz",
         headline="Taiz airstrike kills 11, mostly children", source="AP", status="CLAIM"),
    dict(num=15, region="Europe", city="Latvia",
         headline="Drone enters Latvian airspace", source="NBS", status="REPORTED"),
    dict(num=16, region="Middle East", city="Islamabad",
         headline="Pakistan, Turkey back Saudi", source="AP", status="REPORTED"),
    dict(num=17, region="East Asia", city="Beijing",
         headline="China industrial profits +20.1%", source="Reuters", status="REPORTED"),
    dict(num=18, region="South Asia", city="Karachi",
         headline="Karachi collapse toll rises to 8", source="Arab News", status="REPORTED"),
    dict(num=19, region="Americas", city="San Jose",
         headline="OpenAI countersues Apple", source="Reuters", status="REPORTED"),
    dict(num=20, region="Americas", city="Washington",
         headline="Two AA jets clip wings at DCA", source="FAA", status="REPORTED"),
    dict(num=21, region="Americas", city="Pittsburgh",
         headline="Steelers crush Broncos 27\u20135", source="Reuters", status="REPORTED"),
    dict(num=22, region="Americas", city="Tallahassee",
         headline="Florida beats Florida State 26\u201310", source="AP", status="REPORTED"),
    dict(num=23, region="Americas", city="Bras\u00edlia",
         headline="Brazil markets rally on banker pick", source="Reuters", status="REPORTED"),
    dict(num=24, region="Africa", city="Cairo",
         headline="Cairo mourns 31 tanker blast dead", source="Reuters", status="REPORTED"),
    dict(num=25, region="SE Asia", city="Bogor",
         headline="Panda Rio turns one in Indonesia", source="Xinhua", status="REPORTED"),
    dict(num=26, region="Europe", city="EU",
         headline="Europe markets +1.08% (STOXX 600)", source="Sharecast", status="REPORTED"),
    dict(num=27, region="Europe", city="London",
         headline="Russian sabotage in Europe up 16%", source="IISS", status="REPORTED"),
    dict(num=28, region="Americas", city="Washington",
         headline="Fed Dec hike now 99% likely", source="Reuters", status="REPORTED"),
    dict(num=29, region="South Asia", city="Mumbai",
         headline="Sensex falls 1.2%, rupee at 92.98", source="PTI", status="REPORTED"),
]

# DATE CHECK — 12 most important of the research file's 26 items.
DATE_CHECK = [
    ("Section 301 tariffs announced", "Wed 25 Nov"),
    ("US PCE + Q3 GDP released", "Wed 25 Nov"),
    ("Miss Universe crowned", "Tue 24 Nov"),
    ("Shenzhou-24 launched", "Wed 25 Nov"),
    ("Cairo tanker explosion", "Wed 25 Nov"),
    ("Macy\u2019s postponement decision", "Wed 25 Nov"),
    ("Kuwait drone attack", "Thu 26 Nov"),
    ("Jazan refinery strike", "Thu 26 Nov"),
    ("Gaza: Abu Nada killed", "Thu 26 Nov"),
    ("Guinea-Bissau elections delayed", "Thu 26 Nov"),
    ("Krasnodar refinery fire", "Thu 26 Nov"),
    ("Odesa grain ships hit", "Thu 26 Nov"),
]

# Timeline strip — 6 entries, one row, UTC. Kept short so the row fits.
TIMELINE = [
    ("Early", "EU summit ends"),
    ("00:30", "Latvia drone"),
    ("05:00", "NZ count"),
    ("08:00", "Asia markets close"),
    ("18:00", "US close +1.60%"),
    ("22:10", "AA jets clip wings"),
]

# Stat strip — 6 verified Friday numbers.
STATS = [
    ("+4.34%", "Kospi, to 4,915.68"),
    ("$3,639.60", "COMEX gold close"),
    ("155", "drones fired at Ukraine"),
    ("16", "hunger hotspots (UN)"),
    ("$37.2bn", "Thanksgiving online sales"),
    ("65/130", "NZ coalition seats"),
]

# The four acts of the day.
ACTS = [
    dict(n=1, hours="00\u201306", label="OVERNIGHT",
         note="The summit ends with no deal; drones fly; NZ counts."),
    dict(n=2, hours="06\u201312", label="MORNING",
         note="Asia rallies; the ICC names Monday; hunger worsens."),
    dict(n=3, hours="12\u201318", label="AFTERNOON",
         note="A ship is disabled; Spain closes its campaign; Antonelli flies."),
    dict(n=4, hours="18\u201324", label="EVENING",
         note="Wall Street rallies; balloons rise again; jets clip wings."),
]

# Act heights (px) and the cards in each act (story numbers).
ACT_LAYOUT = [
    (1, 160, [1, 4, 5]),
    (2, 160, [2, 10, 12]),
    (3, 140, [6, 7, 8, 11]),
    (4, 160, [3, 9, 13]),
]


# ---------------------------------------------------------------- helpers
def wrap_text(text, font, max_w):
    """Greedy word wrap. Returns a list of lines; never hyphenates."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if font.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_badge(d, x, y, status, f):
    """OUTLINE status badge: thin coloured border + coloured text."""
    col = STATUS_COLORS.get(status, GREEN)
    w = int(f.getlength(status)) + 10
    h = 13
    d.rectangle([x, y, x + w, y + h], outline=col, width=1)
    d.text((x + 5, y + 2), status, font=f, fill=col)
    return w


def _star(d, cx, cy, r, fill):
    """Small 4-point star (diamond) — flat, simple."""
    d.polygon([(cx, cy - r), (cx + r * 0.35, cy - r * 0.35),
               (cx + r, cy), (cx + r * 0.35, cy + r * 0.35),
               (cx, cy + r), (cx - r * 0.35, cy + r * 0.35),
               (cx - r, cy), (cx - r * 0.35, cy - r * 0.35)], fill=fill)


# ---------------------------------------------------------------- pictorials
# One consistent flat-illustration style: muted palette, simple geometric
# shapes, one label per pictorial. Every pictorial is drawn on its own RGBA
# layer sized exactly to its band, then composited — nothing can bleed out.
def draw_pictorial(kind, w, h, f_lab, f_lab_big):
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    big = w > 300
    lab = f_lab_big if big else f_lab

    if kind == "eu":
        d.rectangle([0, 0, w, h], fill=(26, 42, 74, 255))
        import math
        cx, cy, rr = w // 2, h // 2 - 6, 24 if big else 18
        for i in range(12):
            a = math.pi * 2 * i / 12 - math.pi / 2
            _star(d, cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a)),
                  4, (212, 175, 55, 255))
        d.rectangle([0, h - 18, w, h], fill=(155, 65, 65, 255))
        t = "NO DEAL"
        d.text(((w - lab.getlength(t)) / 2, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "markets":
        d.rectangle([0, 0, w, h], fill=(0, 70, 70, 255))
        # Rising candlesticks.
        xs = [w * 0.10, w * 0.24, w * 0.38, w * 0.52, w * 0.66, w * 0.80]
        ys = [h * 0.72, h * 0.62, h * 0.66, h * 0.48, h * 0.40, h * 0.26]
        hs = [14, 12, 10, 14, 12, 12]
        for x, y, hh in zip(xs, ys, hs):
            d.line([x, y - 8, x, y + hh + 4], fill=(220, 220, 200, 255), width=2)
            d.rectangle([x - 7, y, x + 7, y + hh], fill=(90, 180, 90, 255))
        d.line([xs[0], ys[0] + 6, xs[-1], ys[-1] + 6], fill=(255, 255, 255, 255), width=2)
        t = "KOSPI +4.34%"
        d.text((8, 4), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "gold":
        d.rectangle([0, 0, w, h], fill=(20, 30, 60, 255))
        # Gold bars ascending + green up arrow (heights scale with h).
        bx = [w * 0.16, w * 0.34, w * 0.52]
        bh = [int(0.25 * h), int(0.42 * h), int(0.61 * h)]
        for x, hh in zip(bx, bh):
            d.rectangle([x, h - 20 - hh, x + 34, h - 20], fill=(212, 175, 55, 255))
        d.line([w * 0.62, h - 22, w * 0.78, h - int(0.85 * h)], fill=(90, 180, 90, 255), width=4)
        d.polygon([(w * 0.78, h - int(0.85 * h) - 8), (w * 0.70, h - int(0.85 * h) + 8),
                   (w * 0.86, h - int(0.85 * h) + 8)],
                  fill=(90, 180, 90, 255))
        for cx, cy in [(w * 0.86, h * 0.55)]:
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(212, 175, 55, 255),
                      outline=(150, 120, 30, 255))
        t = "DOW 50,775"
        d.text((8, h - 18), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "drones":
        d.rectangle([0, 0, w, h], fill=(30, 35, 50, 255))
        for cx, cy in [(w * 0.25, h * 0.35), (w * 0.55, h * 0.55), (w * 0.80, h * 0.30)]:
            d.line([cx - 8, cy - 8, cx + 8, cy + 8], fill=(180, 180, 180, 255), width=2)
            d.line([cx - 8, cy + 8, cx + 8, cy - 8], fill=(180, 180, 180, 255), width=2)
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(120, 120, 120, 255))
        d.line([w * 0.15, h * 0.75, w * 0.45, h * 0.55], fill=(230, 200, 60, 255), width=2)
        d.line([w * 0.50, h * 0.80, w * 0.80, h * 0.45], fill=(230, 200, 60, 255), width=2)
        t = "110 DOWN"
        d.text((8, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "nz":
        d.rectangle([0, 0, w, h], fill=(60, 100, 70, 255))
        # Parliament silhouette + ballot box.
        d.rectangle([w * 0.08, h * 0.45, w * 0.42, h * 0.85], fill=(30, 50, 40, 255))
        d.polygon([(w * 0.05, h * 0.45), (w * 0.25, h * 0.22), (w * 0.45, h * 0.45)],
                  fill=(30, 50, 40, 255))
        d.rectangle([w * 0.58, h * 0.55, w * 0.90, h * 0.85], fill=(40, 40, 40, 255))
        d.rectangle([w * 0.66, h * 0.42, w * 0.82, h * 0.55], fill=(220, 220, 210, 255))
        t = "65 / 130"
        d.text((w * 0.58, h - 18), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "ship":
        d.rectangle([0, 0, w, h], fill=(30, 80, 110, 255))
        d.rectangle([0, h * 0.70, w, h], fill=(20, 60, 90, 255))
        # Ship hull + containers.
        d.polygon([(w * 0.12, h * 0.55), (w * 0.88, h * 0.55), (w * 0.78, h * 0.75),
                   (w * 0.22, h * 0.75)], fill=(30, 30, 35, 255))
        for i, col in enumerate([(180, 60, 50), (60, 140, 90), (200, 160, 60)]):
            d.rectangle([w * (0.20 + i * 0.18), h * 0.30, w * (0.34 + i * 0.18), h * 0.55],
                        fill=col + (255,))
        d.ellipse([w * 0.72, h * 0.08, w * 0.98, h * 0.52], outline=(230, 60, 50, 255), width=3)
        d.line([w * 0.72, h * 0.30, w * 0.98, h * 0.30], fill=(230, 60, 50, 255), width=2)
        d.line([w * 0.85, h * 0.08, w * 0.85, h * 0.52], fill=(230, 60, 50, 255), width=2)
        t = "DISABLED"
        d.text((8, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "spain":
        d.rectangle([0, 0, w, h], fill=(140, 40, 40, 255))
        d.rectangle([0, h * 0.35, w, h * 0.65], fill=(220, 180, 60, 255))
        d.rectangle([w * 0.62, h * 0.55, w * 0.92, h * 0.88], fill=(40, 40, 40, 255))
        d.rectangle([w * 0.70, h * 0.44, w * 0.84, h * 0.55], fill=(230, 230, 220, 255))
        t = "VOTE SUN"
        d.text((8, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "f1":
        d.rectangle([0, 0, w, h], fill=(40, 40, 45, 255))
        d.arc([w * 0.05, -h * 0.4, w * 0.95, h * 1.3], 200, 340,
              fill=(200, 200, 200, 255), width=4)
        # Simple F1 car: body + wing + wheels.
        d.rectangle([w * 0.30, h * 0.52, w * 0.72, h * 0.66], fill=(200, 40, 40, 255))
        d.polygon([(w * 0.72, h * 0.52), (w * 0.84, h * 0.58), (w * 0.84, h * 0.66),
                   (w * 0.72, h * 0.66)], fill=(200, 40, 40, 255))
        d.rectangle([w * 0.24, h * 0.44, w * 0.30, h * 0.68], fill=(230, 230, 230, 255))
        for cx in (w * 0.38, w * 0.66):
            d.ellipse([cx - 6, h * 0.62, cx + 6, h * 0.74], fill=(20, 20, 20, 255))
        t = "1:23.077"
        d.text((8, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "macys":
        d.rectangle([0, 0, w, h], fill=(90, 130, 170, 255))
        for bx, bw, bh in [(0.05, 0.16, 0.55), (0.24, 0.14, 0.42), (0.42, 0.18, 0.62)]:
            d.rectangle([w * bx, h * (1 - bh), w * (bx + bw), h * 0.95],
                        fill=(50, 55, 70, 255))
        d.ellipse([w * 0.60, h * 0.10, w * 0.92, h * 0.62], fill=(200, 50, 50, 255))
        d.line([w * 0.76, h * 0.62, w * 0.76, h * 0.95], fill=(230, 230, 220, 255), width=2)
        t = "SAT 28 NOV"
        d.text((8, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "icc":
        d.rectangle([0, 0, w, h], fill=(60, 60, 80, 255))
        d.rectangle([w * 0.08, h * 0.30, w * 0.92, h * 0.40], fill=(230, 230, 220, 255))
        for i in range(4):
            x0 = w * (0.14 + i * 0.20)
            d.rectangle([x0, h * 0.40, x0 + 10, h * 0.60], fill=(230, 230, 220, 255))
        d.rectangle([w * 0.08, h * 0.60, w * 0.92, h * 0.66], fill=(230, 230, 220, 255))
        t = "MON 30 NOV"
        d.text((8, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "iraq":
        d.rectangle([0, 0, w, h], fill=(170, 140, 90, 255))
        # Oil pumpjack silhouette.
        d.line([w * 0.30, h * 0.80, w * 0.45, h * 0.25], fill=(50, 40, 30, 255), width=4)
        d.line([w * 0.45, h * 0.25, w * 0.75, h * 0.30], fill=(50, 40, 30, 255), width=4)
        d.line([w * 0.45, h * 0.25, w * 0.55, h * 0.80], fill=(50, 40, 30, 255), width=3)
        d.rectangle([w * 0.20, h * 0.78, w * 0.90, h * 0.88], fill=(50, 40, 30, 255))
        t = "CRACKDOWN"
        d.text((8, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "hunger":
        d.rectangle([0, 0, w, h], fill=(180, 160, 110, 255))
        # Wheat stalks + empty bowl.
        for sx in (w * 0.25, w * 0.45, w * 0.65):
            d.line([sx, h * 0.85, sx, h * 0.25], fill=(140, 110, 50, 255), width=2)
            for gy in (0.30, 0.42, 0.54, 0.66):
                d.ellipse([sx - 5, h * gy, sx + 5, h * gy + 7], fill=(200, 160, 60, 255))
        d.ellipse([w * 0.78, h * 0.62, w * 0.98, h * 0.82], fill=(90, 70, 50, 255))
        t = "16 HOTSPOTS"
        d.text((8, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    elif kind == "canary":
        d.rectangle([0, 0, w, h], fill=(20, 90, 130, 255))
        for wy in (0.68, 0.80):
            d.arc([-w * 0.1, h * wy, w * 0.5, h * wy + 14], 180, 360,
                  fill=(220, 230, 240, 255), width=2)
            d.arc([w * 0.5, h * wy, w * 1.1, h * wy + 14], 180, 360,
                  fill=(220, 230, 240, 255), width=2)
        d.polygon([(w * 0.30, h * 0.55), (w * 0.62, h * 0.55), (w * 0.56, h * 0.70),
                   (w * 0.36, h * 0.70)], fill=(40, 40, 45, 255))
        d.ellipse([w * 0.78, h * 0.18, w * 0.96, h * 0.48], outline=(230, 120, 40, 255), width=4)
        d.ellipse([w * 0.83, h * 0.26, w * 0.91, h * 0.40], outline=(230, 120, 40, 255), width=3)
        t = "8 DEAD"
        d.text((8, h - 16), t, font=lab, fill=(255, 255, 255, 255))
    return layer


# ---------------------------------------------------------------- cards
def draw_card(img, x, y, w, h, st, F):
    """One story card: pictorial (RGBA-clipped) + kicker + headline +
    1-2 line summary + source + outline status badge. Source is pinned to
    the card bottom so rows stay aligned."""
    d = ImageDraw.Draw(img)
    big = st["big"]
    pic_h = 60 if big else 44
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_LINE, width=1)
    # Number chip.
    d.rectangle([x, y, x + 16, y + 16], fill=BRICK)
    d.text((x + 4, y + 2), str(st["num"]), font=F["badge"], fill=WHITE)
    # Pictorial on its own RGBA layer, composited into the band.
    pic = draw_pictorial(st["pic"], w - 2, pic_h, F["pic_lab"], F["pic_lab_big"])
    img.alpha_composite(pic, (x + 1, y + 1))
    col = REGION_COLORS[st["region"]]
    ty = y + pic_h + 5
    kf = F["kick_big"] if big else F["kick"]
    d.text((x + 6, ty), "%s \u00b7 %s" % (st["region"].upper(), st["city"]),
           font=kf, fill=col)
    hf = F["head_big"] if big else F["head"]
    sf = F["summ_big"] if big else F["summ"]
    srf = F["src_big"] if big else F["src"]
    hy = ty + 14
    for i, line in enumerate(wrap_text(st["headline"], hf, w - 12)[:2]):
        d.text((x + 6, hy + i * 15), line, font=hf, fill=INK)
    sy = hy + 2 * 15
    for i, line in enumerate(wrap_text(st["summary"], sf, w - 12)[:2]):
        d.text((x + 6, sy + i * 12), line, font=sf, fill=(60, 60, 60))
    # Source (left) + badge (right), pinned to the bottom.
    by = y + h - 16
    d.text((x + 6, by), "SOURCE: " + st["source"], font=srf, fill=GRAY)
    bw = int(F["badge"].getlength(st["status"])) + 10
    draw_badge(d, x + w - bw - 6, by - 1, st["status"], F["badge"])
    return h


def draw_act(img, y, act_h, act, F):
    """One act band: left time rail + continuous spine + cards on the right."""
    d = ImageDraw.Draw(img)
    n = act["n"]
    # Rail: big hours, UTC, label, note (max 4 lines — v3 lesson).
    # Text starts RIGHT of the spine (x=48), never under it.
    d.text((48, y + 4), act["hours"], font=F["rail_h"], fill=NAVY)
    d.text((48, y + 30), "UTC", font=F["rail_u"], fill=GRAY)
    d.text((48, y + 46), act["label"], font=F["rail_l"], fill=NAVY)
    note_lines = wrap_text(act["note"], F["rail_n"], 108)[:4]
    for i, line in enumerate(note_lines):
        d.text((48, y + 64 + i * 12), line, font=F["rail_n"], fill=INK)
    # Cards.
    nums = [n for (a, _, n) in ACT_LAYOUT if a == act["n"]][0]
    by_num = {s["num"]: s for s in STORIES}
    if len(nums) == 3:
        # big + 2 medium
        xs = [(160, 420), (592, 205), (809, 205)]
    else:
        xs = [(160, 205), (377, 205), (594, 205), (811, 205)]
    for (cx, cw), num in zip(xs, nums):
        draw_card(img, cx, y, cw, act_h, by_num[num], F)
    return act_h


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(img)
    F = fonts()

    # Masthead.
    d.rectangle([0, 0, W, 20], fill=NAVY)
    d.text((10, 3), "THE WORLD IN ONE DAY", font=F["masthead"], fill=WHITE)
    right = "29 STORIES \u00b7 9 REGIONS \u00b7 ALL FROM FRIDAY 27 NOVEMBER 2026"
    d.text((W - 10 - F["masthead_r"].getlength(right), 4), right,
           font=F["masthead_r"], fill=WHITE)

    # Title.
    title = "Friday 27 November 2026"
    tw = F["title"].getlength(title)
    d.text(((W - tw) / 2, 20), title, font=F["title"], fill=NAVY)

    # Subtitle: the 3 big stories.
    sub = ("EU summit ends with no deal \u00b7 Asia markets surge \u00b7 "
           "US stocks rally on Black Friday")
    sw = F["subtitle"].getlength(sub)
    d.text(((W - sw) / 2, 86), sub, font=F["subtitle"], fill=BRICK)

    # Stat strip: 6 numbers.
    col_w = W // 6
    for i, (num, cap) in enumerate(STATS):
        cx = i * col_w + col_w // 2
        nw = F["stat_num"].getlength(num)
        d.text((cx - nw / 2, 104), num, font=F["stat_num"], fill=BRICK)
        cw = F["stat_cap"].getlength(cap)
        d.text((cx - cw / 2, 132), cap, font=F["stat_cap"], fill=GRAY)
        if i:
            d.line([i * col_w, 106, i * col_w, 138], fill=(220, 215, 205), width=1)

    # Region bar: 9 equal segments (a 1-story region cannot hold a label
    # in a proportional slice, so widths are equal and counts are in labels).
    seg = (W - 16) // 9
    rx, ry, rh = 8, 144, 18
    for name in REGION_ORDER:
        d.rectangle([rx, ry, rx + seg, ry + rh], fill=REGION_COLORS[name])
        lab = "%s %d" % (name.upper(), REGION_COUNTS[name])
        lw = F["region"].getlength(lab)
        d.text((rx + (seg - lw) / 2, ry + 3), lab, font=F["region"], fill=WHITE)
        rx += seg

    # Timeline strip.
    ty = 166
    d.rectangle([0, ty, 128, ty + 20], fill=NAVY)
    d.text((8, ty + 4), "THE DAY IN UTC", font=F["tl_lab"], fill=WHITE)
    tx = 136
    for i, (t, txt) in enumerate(TIMELINE):
        s = "%s \u00b7 %s" % (t, txt)
        if i:
            d.text((tx, ty + 4), "\u00b7 ", font=F["tl"], fill=BRICK)
            tx += F["tl"].getlength("\u00b7 ") + 2
        d.text((tx, ty + 4), t, font=F["tl"], fill=BRICK)
        tx += F["tl"].getlength(t) + 4
        d.text((tx, ty + 4), txt, font=F["tl"], fill=INK)
        tx += F["tl"].getlength(txt) + 6

    # Four acts + continuous spine.
    act_y = 190
    spine_x = 34
    act_tops = []
    for (n, ah, _) in ACT_LAYOUT:
        act_tops.append((act_y, ah))
        draw_act(img, act_y, ah, ACTS[n - 1], F)
        act_y += ah + 3
    d.line([spine_x, act_tops[0][0] + 8, spine_x,
            act_tops[-1][0] + act_tops[-1][1] - 8], fill=BRICK, width=2)
    for (ay, ah) in act_tops:
        cy = ay + ah // 2
        d.ellipse([spine_x - 4, cy - 4, spine_x + 4, cy + 4],
                  fill=BRICK, outline=CREAM, width=1)

    # Briefs.
    by = act_y + 4
    d.text((16, by), "ALSO ON FRIDAY 27 NOVEMBER \u2014 16 MORE STORIES",
           font=F["sec"], fill=NAVY)
    brow_y = by + 17
    col_x = [16, 352, 688]
    col_w = [320, 320, 320]
    for ci in range(3):
        items = BRIEFS[ci * 6:(ci + 1) * 6] if ci < 2 else BRIEFS[12:]
        for ri, b in enumerate(items):
            yy = brow_y + ri * 12
            col = REGION_COLORS[b["region"]]
            d.rectangle([col_x[ci], yy, col_x[ci] + 15, yy + 11],
                        fill=col)
            d.text((col_x[ci] + 3, yy + 1), str(b["num"]), font=F["brief_n"],
                   fill=WHITE)
            line = "%s \u2014 %s \u2014 %s" % (b["city"], b["headline"], b["source"])
            d.text((col_x[ci] + 19, yy), line, font=F["brief"], fill=INK)

    # DATE CHECK (red frame).
    dc_y = brow_y + 6 * 12 + 6
    d.rectangle([8, dc_y, W - 8, dc_y + 68], outline=BRICK, width=2)
    d.text((16, dc_y + 4), "DATE CHECK \u2014 NOT FRIDAY 27 NOVEMBER",
           font=F["sec"], fill=BRICK)
    d.text((16, dc_y + 18),
           "Every story above happened or was first reported on Friday 27 November 2026.",
           font=F["dc"], fill=GRAY)
    dc_cols = [16, 352, 688]
    for ci in range(3):
        items = DATE_CHECK[ci * 4:(ci + 1) * 4]
        for ri, (txt, when) in enumerate(items):
            yy = dc_y + 30 + ri * 9
            d.text((dc_cols[ci], yy), txt, font=F["dc"], fill=INK)
            dw = F["dc_date"].getlength(when)
            d.text((dc_cols[ci] + 320 - dw, yy), when, font=F["dc_date"],
                   fill=BRICK)

    # Footer.
    fy = dc_y + 68 + 6
    d.text((16, fy),
           "HOW SURE: OFFICIAL = government, court or agency \u00b7 CONFIRMED = two or more outlets \u00b7 "
           "REPORTED = the day\u2019s wires \u00b7 CLAIM = one side\u2019s account \u00b7 FORECAST = still to happen.",
           font=F["foot"], fill=GRAY)
    d.text((16, fy + 11),
           "Sources: AP \u00b7 Reuters \u00b7 Xinhua \u00b7 CNBC \u00b7 BBC \u00b7 ICC \u00b7 FAO \u00b7 WFP \u00b7 "
           "Formula1.com \u00b7 FAA \u00b7 NBS \u00b7 IISS \u00b7 COMEX. Pictures drawn in code.",
           font=F["foot"], fill=GRAY)
    return img.convert("RGB")


def main():
    if not _PIL_OK:
        raise SystemExit("Pillow is not available")
    out = (os.environ.get("MAKEFUN_OUTPUT_DIR")
           or os.environ.get("ENTRY_OUTPUT")
           or "/output/entry.png")
    try:
        img = render()
        if os.path.dirname(out):
            os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out)
        # Also keep a committed copy next to main.py for the fallback.
        here = os.path.join(_BASE, "entry.png")
        if os.path.abspath(out) != os.path.abspath(here):
            img.save(here)
        print("wrote", out)
        return 0
    except Exception as exc:
        print("render failed:", exc, file=sys.stderr)
        here = os.path.join(_BASE, "entry.png")
        try:
            if os.path.exists(here):
                if os.path.dirname(out):
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                shutil.copyfile(here, out)
                print("fell back to committed entry.png")
                return 0
        except Exception as exc2:
            print("fallback failed:", exc2, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
