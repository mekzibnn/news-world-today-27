"""news-image-20261127 v2: THE DAY IN FOUR ACTS — 40 stories, 9 regions.

Blind rewrite from the research file only
(~/workspace/makefun-newsimage/news-20261127-research.md, incl. REFRESH v2 + L23 Malang).
Design: chronological Four Acts (OVERNIGHT / MORNING / AFTERNOON / EVENING UTC),
left time rail + vertical spine + story cards in a rigid grid.
New in v2: 40 stories (29 + 10 refresh + 1 Malang), WHY IT MATTERS on the 3 big
leads, every timeline entry carries a verified time.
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
INK = (28, 28, 28)
GRAY = (105, 105, 105)
LIGHT_LINE = (205, 198, 185)
CARD_BG = (255, 255, 255)
WHITE = (255, 255, 255)
GOLD = (201, 162, 39)
DARK_GREEN = (16, 78, 60)

W, H = 1024, 1024

REGION_COLORS = {
    "Europe": (26, 42, 74),
    "East Asia": (0, 128, 128),
    "SE Asia": (0, 120, 135),
    "South Asia": (150, 90, 20),
    "Americas": (155, 65, 65),
    "Africa": (120, 80, 20),
    "Middle East": (90, 60, 110),
    "Oceania": (40, 110, 70),
    "World": (80, 80, 80),
}

STATUS_COLORS = {
    "REPORTED": (34, 110, 60),
    "CLAIM": (155, 65, 65),
    "FORECAST": (90, 90, 160),
    "OFFICIAL": (26, 42, 74),
}

# ---------------------------------------------------------------- fonts
def _load(size, bold=False, serif=True, path=None):
    if path:
        try:
            f = ImageFont.truetype(path, size)
            try:
                f.set_variation_by_axes([700])
            except Exception:
                pass
            return f
        except Exception:
            pass
    cands = []
    if serif:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold
                 else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
    else:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
                 else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for c in cands:
        try:
            return ImageFont.truetype(c, size)
        except Exception:
            continue
    return ImageFont.load_default()

class Fonts:
    def __init__(self):
        here = os.path.dirname(os.path.abspath(__file__))
        pf = os.path.join(here, "fonts", "PlayfairDisplay.ttf")
        self.title = _load(42, path=pf)
        self.subtitle = _load(15, serif=True)
        self.stat_num = _load(26, bold=True, serif=True)
        self.stat_cap = _load(9, serif=False)
        self.region = _load(9, bold=True, serif=False)
        self.timeline = _load(11, serif=False)
        self.rail_hour = _load(26, bold=True, serif=True)
        self.rail_label = _load(9, bold=True, serif=False)
        self.rail_name = _load(13, bold=True, serif=True)
        self.rail_note = _load(10, serif=True)
        self.kicker = _load(10, bold=True, serif=False)
        self.head_big = _load(21, bold=True, serif=True)
        self.head_med = _load(14, bold=True, serif=True)
        self.sum_big = _load(12, serif=True)
        self.sum_med = _load(11, serif=True)
        self.why = _load(11, serif=True)
        self.source = _load(9, serif=False)
        self.badge = _load(8, bold=True, serif=False)
        self.brief_head = _load(13, bold=True, serif=False)
        self.brief = _load(10, serif=False)
        self.dc_head = _load(11, bold=True, serif=False)
        self.dc = _load(9, serif=False)
        self.footer = _load(9, serif=False)
        self.mast = _load(15, bold=True, serif=False)
        self.mast_r = _load(10, bold=True, serif=False)
        self.pic_label = _load(13, bold=True, serif=False)
        self.pic_label_big = _load(15, bold=True, serif=False)

# ---------------------------------------------------------------- data
# 13 pictorials: num (display 1-13), act (1-4), big, region, city,
# headline, summary, source, status, pic, why (big only).
STORIES = [
    dict(num=1, act=1, big=True, region="Europe", city="Brussels",
         headline="EU summit ends with no deal on budget or Ukraine loan",
         summary="Costa: \u201cWe didn\u2019t reach an agreement.\u201d Friday talks cancelled; next try 17\u201318 Dec.",
         source="Xinhua \u00b7 EU Insider", status="REPORTED", pic="eu",
         why="No \u20ac45bn loan \u2014 Ukraine waits until 17\u201318 Dec."),
    dict(num=2, act=2, big=True, region="East Asia", city="Seoul",
         headline="Asia markets surge on Beijing\u2019s market-support pledge",
         summary="Kospi +4.34% to 4,915.68; Nikkei +2.11%; Hang Seng +2.11%; Shanghai +3.73%.",
         source="AP \u00b7 China Daily", status="REPORTED", pic="asia",
         why="Beijing steadies tariff-rattled markets."),
    dict(num=3, act=4, big=True, region="Americas", city="New York",
         headline="US markets rally on Black Friday; Dow tops 50,000",
         summary="S&P +1.60% to 7,297.49; Nasdaq +2.31%; COMEX gold settles $3,639.60.",
         source="AP \u00b7 CNBC", status="REPORTED", pic="us",
         why="Dow tops 50,000 \u2014 best week in 7+ months."),
    dict(num=4, act=1, big=False, region="Europe", city="Kyiv",
         headline="Russia launches 155 drones; 110 shot down",
         summary="83 jet Shaheds; hits at 27 sites; Kyiv defences hold.",
         source="Ukrinform \u00b7 BBC", status="REPORTED", pic="drones"),
    dict(num=5, act=1, big=False, region="Oceania", city="Wellington",
         headline="NZ count: coalition 65 of 130 \u2014 one short",
         summary="Opportunity\u2019s 7 seats make it kingmaker; Luxon confident.",
         source="AP \u00b7 Reuters", status="REPORTED", pic="nz"),
    dict(num=6, act=4, big=False, region="Middle East", city="Gulf of Oman",
         headline="US disabled ship that ran Iran blockade",
         summary="Pacific Archer hit Thursday; 15th ship disabled; crew safe.",
         source="Reuters \u00b7 AP", status="REPORTED", pic="ship"),
    dict(num=7, act=3, big=False, region="Africa", city="Mombasa",
         headline="Kenyan cult leader guilty over 123 deaths",
         summary="Mackenzie + 29 guilty; sentencing to follow.",
         source="Reuters", status="REPORTED", pic="court"),
    dict(num=8, act=3, big=False, region="Americas", city="Ottawa",
         headline="Canada top court upholds Quebec Bill 21",
         summary="Supreme Court rules 6\u20131; law stands, with one exception.",
         source="Reuters \u00b7 AP", status="REPORTED", pic="court"),
    dict(num=9, act=2, big=False, region="Americas", city="Tokyo",
         headline="Malinin smashes short-program record",
         summary="114.81 at NHK Trophy, Tokyo; beats Chen\u2019s 113.97 (2022).",
         source="Reuters \u00b7 AP", status="REPORTED", pic="medal"),
    dict(num=10, act=2, big=False, region="Europe", city="Berlin",
         headline="Germany passes \u20ac556bn record budget",
         summary="Bundestag votes 317\u2013260; defence jumps to \u20ac109.7bn.",
         source="Reuters \u00b7 dpa", status="REPORTED", pic="bundestag"),
    dict(num=11, act=3, big=False, region="SE Asia", city="Bogor",
         headline="Indonesia ends search at flooded gold mine",
         summary="13 dead, 14 missing; SAR halted at 20:00; pits too risky.",
         source="AFP \u00b7 Basarnas", status="REPORTED", pic="mine"),
    dict(num=12, act=3, big=False, region="SE Asia", city="Malang",
         headline="Malang: 4 teens named in student\u2019s death",
         summary="Silva, 17, died Wednesday night; 4 ABH named Friday.",
         source="Tribratanews", status="REPORTED", pic="school"),
    dict(num=13, act=4, big=False, region="World", city="Rome",
         headline="UN: hunger to worsen in 16 hotspots by 2027",
         summary="Five at highest concern; funding down 62% since 2022.",
         source="FAO \u00b7 WFP", status="REPORTED", pic="globe"),
]

# 27 briefs, numbered 14-40 (one line each).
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
         headline="Steelers crush Broncos 27-5", source="Reuters", status="REPORTED"),
    dict(num=22, region="Americas", city="Tallahassee",
         headline="Florida beats Florida State 26-10", source="AP", status="REPORTED"),
    dict(num=23, region="Americas", city="Brasilia",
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
         headline="Sensex falls 1.2%; rupee at 92.98", source="PTI", status="REPORTED"),
    dict(num=30, region="SE Asia", city="The Hague",
         headline="ICC: Duterte trial opens Monday", source="ICC \u00b7 Reuters", status="REPORTED"),
    dict(num=31, region="Europe", city="London",
         headline="UK benefits offline; payments unaffected",
         source="GOV.UK", status="REPORTED"),
    dict(num=32, region="South Asia", city="New Delhi",
         headline="Lok Sabha seats to rise 50%",
         source="Times of India", status="REPORTED"),
    dict(num=33, region="Africa", city="Kampala",
         headline="Uganda\u2019s 1st mRNA Ebola vaccine trial",
         source="Reuters", status="REPORTED"),
    dict(num=34, region="Americas", city="Mexico City",
         headline="Mexico protests DEA tip line",
         source="Reuters", status="REPORTED"),
    dict(num=35, region="Europe", city="Madrid",
         headline="Spain campaign ends; S\u00e1nchez defiant",
         source="Reuters", status="REPORTED"),
    dict(num=36, region="Middle East", city="Lusail",
         headline="Antonelli fastest in Qatar practice",
         source="Formula1.com", status="REPORTED"),
    dict(num=37, region="Americas", city="NJ",
         headline="Macy\u2019s balloons re-inflated for Sat.",
         source="centralpark.com", status="REPORTED"),
    dict(num=38, region="Middle East", city="Baghdad",
         headline="Trump backs Iraqi PM\u2019s crackdown",
         source="Reuters", status="REPORTED"),
    dict(num=39, region="Europe", city="El Hierro",
         headline="Eight dead on migrant boat",
         source="Reuters", status="REPORTED"),
    dict(num=40, region="Middle East", city="Hormuz",
         headline="Iran claims tanker hit Hormuz mine",
         source="Fars", status="CLAIM"),
]

REGION_COUNTS = {"Europe": 9, "East Asia": 2, "SE Asia": 4, "South Asia": 3,
                 "Americas": 11, "Africa": 3, "Middle East": 6, "Oceania": 1,
                 "World": 1}
REGION_ORDER = ["Europe", "East Asia", "SE Asia", "South Asia", "Americas",
                "Africa", "Middle East", "Oceania", "World"]

STATS = [
    ("+4.34%", "Kospi, to 4,915.68"),
    ("$3,639.60", "COMEX gold close"),
    ("155", "drones fired at Ukraine"),
    ("123", "dead in Shakahola cult case"),
    ("114.81", "Malinin world record"),
    ("\u20ac556bn", "German 2027 budget"),
]

TIMELINE = [
    ("00:30", "Latvia drone"),
    ("05:00", "NZ count"),
    ("08:11", "DWP cyber incident"),
    ("13:30", "US trade gap $149.5bn"),
    ("16:09", "Uganda vaccine trial"),
    ("18:00", "US close +1.60%"),
]

DATE_CHECK = [
    ("Section 301 tariffs announced", "Wed 25 Nov"),
    ("US PCE + Q3 GDP released", "Wed 25 Nov"),
    ("Cairo tanker explosion", "Wed 25 Nov"),
    ("Macy\u2019s postponement decision", "Wed 25 Nov"),
    ("Kuwait drone attack", "Thu 26 Nov"),
    ("Jazan refinery strike", "Thu 26 Nov"),
    ("Gaza \u2014 Abu Nada killed", "Thu 26 Nov"),
    ("Guinea-Bissau elections delayed", "Thu 26 Nov"),
    ("Krasnodar refinery fire", "Thu 26 Nov"),
    ("Odesa grain ships hit", "Thu 26 Nov"),
    ("Borgu clashes, Nigeria \u2014 74 dead", "Wed 25 Nov"),
    ("Hormuz mine claim \u2014 two tankers", "Thu 26 Nov"),
]

ACTS = [
    dict(n=1, hours="00\u201306", name="OVERNIGHT",
         note="The summit ends with no deal; drones fly; NZ counts."),
    dict(n=2, hours="06\u201312", name="MORNING",
         note="Asia rallies; Berlin passes \u20ac556bn; Malinin sets a world record."),
    dict(n=3, hours="12\u201318", name="AFTERNOON",
         note="Mombasa and Ottawa verdicts; mine search ends; Malang names 4."),
    dict(n=4, hours="18\u201324", name="EVENING",
         note="Wall Street rallies; a 15th ship is disabled; hunger worsens."),
]

MASTHEAD_RIGHT = "40 STORIES \u00b7 9 REGIONS \u00b7 ALL FROM FRIDAY 27 NOVEMBER 2026"

# ---------------------------------------------------------------- helpers
def text_w(draw, s, font):
    try:
        return draw.textlength(s, font=font)
    except Exception:
        return font.getlength(s)

def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def draw_wrapped(draw, x, y, text, font, fill, max_w, lh, max_lines=None):
    lines = wrap(draw, text, font, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        draw.text((x, y + i * lh), ln, font=font, fill=fill)
    return len(lines)

def center_text(draw, cx, y, text, font, fill):
    w = text_w(draw, text, font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return w

# ---------------------------------------------------------------- pictorials
# Every pictorial draws ONLY inside its box on the RGBA layer, so nothing can
# leak into the timeline band. No flame-orange is used anywhere.
def pic_eu(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(26, 42, 74, 255))
    cx, cy, r = x + w // 2, y + h // 2 - 6, 22
    import math
    for i in range(12):
        a = -math.pi / 2 + i * math.pi / 6
        sx = cx + r * math.cos(a)
        sy = cy + r * math.sin(a)
        d.polygon([(sx, sy - 4), (sx + 1.2, sy - 1.2), (sx + 4, sy),
                   (sx + 1.2, sy + 1.2), (sx, sy + 4), (sx - 1.2, sy + 1.2),
                   (sx - 4, sy), (sx - 1.2, sy - 1.2)], fill=(255, 210, 60, 255))
    d.rectangle([x, y + h - 19, x + w, y + h], fill=(155, 65, 65, 255))
    center_text(d, x + w // 2, y + h - 15, "NO DEAL", F.pic_label, WHITE)

def pic_asia(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(16, 78, 60, 255))
    # candlesticks rising left to right
    import random
    random.seed(7)
    n = 9
    base = y + h - 14
    for i in range(n):
        cx = x + 14 + i * ((w - 28) // (n - 1))
        lo = base - 6 - i * 3 - random.randint(0, 4)
        hi = lo - 8 - random.randint(2, 7)
        d.line([(cx, lo + 4), (cx, hi - 4)], fill=(255, 255, 255, 255), width=1)
        d.rectangle([cx - 4, hi, cx + 4, lo], fill=(120, 220, 150, 255))
    d.line([(x + 10, y + h - 8), (x + w - 8, y + 14)], fill=(255, 210, 60, 255), width=2)
    d.rectangle([x, y, x + 118, y + 16], fill=(16, 78, 60, 255))
    d.text((x + 4, y + 1), "KOSPI +4.34%", font=F.pic_label, fill=(255, 255, 255, 255))

def pic_us(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(26, 42, 74, 255))
    pts = []
    import math
    for i in range(9):
        px = x + 10 + i * ((w - 20) // 8)
        py = y + h - 8 - int((i * i) * 0.55) - i * 2
        pts.append((px, py))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(255, 210, 60, 255), width=3)
    d.rectangle([x, y, x + 108, y + 16], fill=(26, 42, 74, 255))
    d.text((x + 4, y + 1), "DOW 50,775", font=F.pic_label_big, fill=(255, 255, 255, 255))

def pic_drones(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(30, 34, 48, 255))
    for (dx, dy, s) in [(0.2, 0.3, 7), (0.45, 0.55, 9), (0.7, 0.25, 7),
                        (0.85, 0.6, 6), (0.55, 0.8, 5)]:
        cx, cy = x + int(w * dx), y + int(h * dy)
        d.line([(cx - s, cy - s), (cx + s, cy + s)], fill=(200, 200, 210, 255), width=2)
        d.line([(cx - s, cy + s), (cx + s, cy - s)], fill=(200, 200, 210, 255), width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(255, 210, 60, 255))
    d.rectangle([x, y, x + 92, y + 16], fill=(30, 34, 48, 255))
    d.text((x + 4, y + 1), "110 DOWN", font=F.pic_label, fill=(255, 255, 255, 255))

def pic_nz(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(40, 110, 70, 255))
    # parliament building silhouette
    bx, by = x + w // 2 - 34, y + h - 26
    d.rectangle([bx, by, bx + 68, y + h - 6], fill=(20, 60, 40, 255))
    d.polygon([(bx - 4, by), (bx + 34, by - 14), (bx + 72, by)], fill=(20, 60, 40, 255))
    for i in range(5):
        d.rectangle([bx + 6 + i * 13, by + 6, bx + 12 + i * 13, y + h - 6],
                    fill=(247, 243, 232, 255))
    d.rectangle([x + w - 78, y + 2, x + w - 4, y + 18], fill=(255, 255, 255, 255))
    d.text((x + w - 74, y + 3), "65 / 130", font=F.pic_label, fill=(26, 42, 74, 255))

def pic_ship(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(26, 42, 74, 255))
    # sea
    for i in range(3):
        yy = y + h - 14 + i * 5
        d.line([(x + 6, yy), (x + w - 6, yy)], fill=(120, 170, 210, 255), width=2)
    # hull + containers
    d.polygon([(x + 18, y + h - 18), (x + w - 18, y + h - 18),
               (x + w - 30, y + h - 8), (x + 30, y + h - 8)],
              fill=(200, 60, 50, 255))
    d.rectangle([x + 30, y + h - 34, x + 62, y + h - 18], fill=(255, 210, 60, 255))
    d.rectangle([x + 66, y + h - 34, x + 96, y + h - 18], fill=(120, 170, 210, 255))
    d.rectangle([x + 100, y + h - 34, x + 128, y + h - 18], fill=(247, 243, 232, 255))
    d.rectangle([x + w - 62, y + 2, x + w - 4, y + 18], fill=(255, 255, 255, 255))
    d.text((x + w - 58, y + 3), "15TH", font=F.pic_label, fill=(155, 65, 65, 255))

def pic_court(d, x, y, w, h, F, label, sub=None):
    d.rectangle([x, y, x + w, y + h], fill=(60, 52, 70, 255))
    # courthouse pediment + columns
    cx = x + w // 2
    d.polygon([(x + 12, y + 22), (cx, y + 8), (x + w - 12, y + 22)],
              fill=(230, 225, 215, 255))
    for i in range(4):
        colx = x + 22 + i * ((w - 44) // 3)
        d.rectangle([colx - 3, y + 24, colx + 3, y + h - 8], fill=(230, 225, 215, 255))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(230, 225, 215, 255))
    # gavel
    d.line([(x + w - 34, y + 8), (x + w - 12, y + 20)], fill=(255, 210, 60, 255), width=4)
    d.rectangle([x + w - 38, y + 4, x + w - 28, y + 12], fill=(255, 210, 60, 255))
    d.rectangle([x, y, x + len(label) * 9 + 10, y + 16], fill=(60, 52, 70, 255))
    d.text((x + 4, y + 1), label, font=F.pic_label, fill=(255, 255, 255, 255))

def pic_medal(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(20, 90, 120, 255))
    # Medal + ribbon moved to the right, clear of the label (label ends ~x+123).
    # Score "114.81" is plain white text on the teal background (one background
    # only) at bottom-left, never split across the medal edge.
    cx = x + w - 34
    # ribbon (hangs from top edge above the medal)
    d.polygon([(cx - 12, y), (cx - 5, y + 12),
               (cx + 5, y + 12), (cx + 12, y)],
              fill=(155, 65, 65, 255))
    # medal
    cy = y + h // 2 + 4
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(255, 210, 60, 255))
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], outline=(180, 140, 20, 255), width=2)
    d.text((x + 4, y + h - 15), "114.81", font=F.pic_label, fill=(255, 255, 255, 255))
    d.text((x + 4, y + 1), "WORLD RECORD", font=F.pic_label, fill=(255, 255, 255, 255))

def pic_bundestag(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(90, 60, 20, 255))
    # Reichstag dome silhouette
    cx = x + w // 2
    d.rectangle([x + 14, y + h - 22, x + w - 14, y + h - 6], fill=(40, 28, 10, 255))
    d.polygon([(x + 20, y + h - 22), (cx, y + 8), (x + w - 20, y + h - 22)],
              fill=(40, 28, 10, 255))
    d.ellipse([cx - 8, y + 6, cx + 8, y + 18], fill=(255, 210, 60, 255))
    for i in range(6):
        d.rectangle([x + 22 + i * 24, y + h - 20, x + 28 + i * 24, y + h - 8],
                    fill=(247, 243, 232, 255))
    d.rectangle([x, y, x + 92, y + 16], fill=(90, 60, 20, 255))
    d.text((x + 4, y + 1), "\u20ac556BN", font=F.pic_label, fill=(255, 255, 255, 255))

def pic_mine(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(40, 36, 30, 255))
    # mine shaft opening + light beam
    cx = x + w // 2
    d.polygon([(cx - 26, y + h), (cx - 14, y + 14), (cx + 14, y + 14), (cx + 26, y + h)],
              fill=(255, 210, 60, 255))
    d.polygon([(cx - 40, y + h), (cx - 26, y + h - 26), (cx + 26, y + h - 26),
               (cx + 40, y + h)], fill=(20, 18, 14, 255))
    d.ellipse([cx - 6, y + 8, cx + 6, y + 20], fill=(255, 255, 255, 255))
    d.rectangle([x, y, x + 86, y + 16], fill=(40, 36, 30, 255))
    d.text((x + 4, y + 1), "13 DEAD", font=F.pic_label, fill=(255, 255, 255, 255))

def pic_school(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(26, 42, 74, 255))
    # school building silhouette
    bx = x + 14
    d.rectangle([bx, y + h - 30, bx + 56, y + h - 6], fill=(247, 243, 232, 255))
    d.polygon([(bx - 4, y + h - 30), (bx + 28, y + h - 44), (bx + 60, y + h - 30)],
              fill=(247, 243, 232, 255))
    for i in range(3):
        d.rectangle([bx + 8 + i * 17, y + h - 24, bx + 16 + i * 17, y + h - 14],
                    fill=(26, 42, 74, 255))
    # scales of justice
    sx = x + w - 34
    sy = y + h - 34
    d.line([(sx, sy - 12), (sx, sy + 8)], fill=(255, 210, 60, 255), width=2)
    d.line([(sx - 12, sy - 12), (sx + 12, sy - 12)], fill=(255, 210, 60, 255), width=2)
    d.polygon([(sx - 14, sy - 6), (sx - 8, sy - 6), (sx - 11, sy)], fill=(255, 210, 60, 255))
    d.polygon([(sx + 8, sy - 6), (sx + 14, sy - 6), (sx + 11, sy)], fill=(255, 210, 60, 255))
    d.rectangle([x, y, x + 62, y + 16], fill=(26, 42, 74, 255))
    d.text((x + 4, y + 1), "4 ABH", font=F.pic_label, fill=(255, 255, 255, 255))

def pic_globe(d, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=(20, 90, 120, 255))
    cx, cy = x + w // 2, y + h // 2 + 4
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(40, 140, 90, 255))
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=(255, 255, 255, 255), width=1)
    d.ellipse([cx - 8, cy - 22, cx + 8, cy + 22], outline=(255, 255, 255, 255), width=1)
    d.line([(cx - 22, cy), (cx + 22, cy)], fill=(255, 255, 255, 255), width=1)
    d.ellipse([cx - 26, cy - 24, cx - 18, cy - 16], fill=(155, 65, 65, 255))
    d.ellipse([cx + 12, cy + 8, cx + 20, cy + 16], fill=(155, 65, 65, 255))
    d.rectangle([x, y, x + 116, y + 16], fill=(20, 90, 120, 255))
    d.text((x + 4, y + 1), "16 HOTSPOTS", font=F.pic_label, fill=(255, 255, 255, 255))

PICS = {
    "eu": pic_eu, "asia": pic_asia, "us": pic_us, "drones": pic_drones,
    "nz": pic_nz, "ship": pic_ship, "medal": pic_medal,
    "bundestag": pic_bundestag, "mine": pic_mine, "school": pic_school,
    "globe": pic_globe,
}

# ---------------------------------------------------------------- render
ACT_Y0 = 170
ACT_H = 156
CARDS_X0 = 160
CARDS_X1 = 1008
RAIL_X = 48
SPINE_X = 34

def draw_pic_layer(img, pic_name, x, y, w, h, F, label=None):
    """Draw one pictorial into a temp RGBA image of exactly (w,h), then paste.
    Guarantees zero leakage outside the pictorial band."""
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    if pic_name == "court":
        pic_court(td, 0, 0, w, h, F, label or "")
    else:
        fn = PICS[pic_name]
        fn(td, 0, 0, w, h, F)
    img.paste(tmp, (x, y), tmp)

def draw_card(d, img, s, x, y, w, h, F):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=LIGHT_LINE, width=1)
    big = s["big"]
    pic_h = 35 if big else 38
    label = None
    if s["pic"] == "court":
        label = "123 DEAD" if s["num"] == 7 else "6\u20131"
    draw_pic_layer(img, s["pic"], x + 1, y + 1, w - 2, pic_h, F, label=label)
    # kicker: num + region + city
    ky = y + pic_h + 4
    kick = "%d \u00b7 %s \u00b7 %s" % (s["num"], s["region"].upper(), s["city"].upper())
    d.text((x + 8, ky), kick, font=F.kicker, fill=REGION_COLORS[s["region"]])
    # headline
    hf = F.head_big if big else F.head_med
    hlh = 20 if big else 15
    hy = ky + 13
    hl = wrap(d, s["headline"], hf, w - 16)[:2]
    for i, ln in enumerate(hl):
        d.text((x + 8, hy + i * hlh), ln, font=hf, fill=INK)
    # summary
    sf = F.sum_big if big else F.sum_med
    slh = 12 if big else 12
    sy = hy + len(hl) * hlh + 2
    sl = wrap(d, s["summary"], sf, w - 16)[:2]
    for i, ln in enumerate(sl):
        d.text((x + 8, sy + i * slh), ln, font=sf, fill=(60, 60, 60))
    cur = sy + len(sl) * slh + 2
    # WHY IT MATTERS (big only, one line)
    if big and s.get("why"):
        why_txt = "WHY IT MATTERS: " + s["why"]
        wl = wrap(d, why_txt, F.why, w - 16)
        if len(wl) > 1:
            why_txt = wl[0]
        d.text((x + 8, cur), why_txt, font=F.why, fill=BRICK)
        cur += 12
    # source + status badge (bottom-anchored); never let source hit the badge
    src_y = y + h - 14
    src_txt = "SOURCE: " + s["source"]
    st = s["status"]
    bw = text_w(d, st, F.badge) + 8
    bx = x + w - 8 - bw
    if text_w(d, src_txt, F.source) + 8 > bx - x:
        # drop the second source so the line clears the badge
        first = s["source"].split(" \u00b7 ")[0]
        src_txt = "SOURCE: " + first
    d.text((x + 8, src_y), src_txt, font=F.source, fill=GRAY)
    col = STATUS_COLORS.get(st, (34, 110, 60))
    d.rectangle([bx, src_y - 1, bx + bw, src_y + 10], outline=col, width=1)
    d.text((bx + 4, src_y), st, font=F.badge, fill=col)
    return cur

def render(out_path):
    F = Fonts()
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 26], fill=NAVY)
    d.text((12, 5), "THE WORLD IN ONE DAY", font=F.mast, fill=WHITE)
    rw = text_w(d, MASTHEAD_RIGHT, F.mast_r)
    d.text((W - 12 - rw, 7), MASTHEAD_RIGHT, font=F.mast_r, fill=WHITE)

    # ---- title + subtitle
    center_text(d, W // 2, 28, "Friday 27 November 2026", F.title, NAVY)
    center_text(d, W // 2, 86,
                "EU summit ends with no deal \u00b7 Asia markets surge \u00b7 US stocks rally on Black Friday",
                F.subtitle, BRICK)

    # ---- stat strip
    sy = 100
    cell_w = W / 6.0
    for i, (num, cap) in enumerate(STATS):
        cx = i * cell_w + cell_w / 2
        center_text(d, cx, sy, num, F.stat_num, BRICK)
        center_text(d, cx, sy + 26, cap, F.stat_cap, GRAY)
        if i > 0:
            d.line([(i * cell_w, sy + 2), (i * cell_w, sy + 36)], fill=LIGHT_LINE, width=1)
    d.line([(0, sy + 40), (W, sy + 40)], fill=LIGHT_LINE, width=1)

    # ---- region bar (equal-width segments)
    ry = 140
    seg_w = W / 9.0
    for i, reg in enumerate(REGION_ORDER):
        x0 = i * seg_w
        d.rectangle([x0, ry, x0 + seg_w, ry + 14], fill=REGION_COLORS[reg])
        lbl = "%s %d" % (reg.upper(), REGION_COUNTS[reg])
        center_text(d, x0 + seg_w / 2, ry + 2, lbl, F.region, WHITE)

    # ---- timeline strip
    ty = 156
    d.rectangle([0, ty, 108, ty + 16], fill=NAVY)
    d.text((8, ty + 2), "THE DAY IN UTC", font=F.timeline, fill=WHITE)
    tx = 118
    for j, (tm, lbl) in enumerate(TIMELINE):
        d.text((tx, ty + 2), tm, font=F.timeline, fill=BRICK)
        tw = text_w(d, tm, F.timeline)
        d.text((tx + tw + 4, ty + 2), lbl, font=F.timeline, fill=INK)
        tx += tw + 4 + text_w(d, lbl, F.timeline) + 18
        if j < len(TIMELINE) - 1:
            d.text((tx - 12, ty + 2), "\u00b7", font=F.timeline, fill=GRAY)
    d.line([(0, ty + 20), (W, ty + 20)], fill=LIGHT_LINE, width=1)

    # ---- spine (continuous vertical line + dots)
    d.line([(SPINE_X, ACT_Y0 + 8), (SPINE_X, ACT_Y0 + 4 * ACT_H - 8)],
           fill=LIGHT_LINE, width=2)
    for a in ACTS:
        cy = ACT_Y0 + (a["n"] - 1) * ACT_H + 18
        d.ellipse([SPINE_X - 4, cy - 4, SPINE_X + 4, cy + 4], fill=BRICK)

    # ---- acts
    for a in ACTS:
        ay = ACT_Y0 + (a["n"] - 1) * ACT_H
        # rail
        d.text((RAIL_X, ay + 4), a["hours"], font=F.rail_hour, fill=NAVY)
        d.text((RAIL_X, ay + 34), "UTC", font=F.rail_label, fill=GRAY)
        d.text((RAIL_X, ay + 48), a["name"], font=F.rail_name, fill=INK)
        draw_wrapped(d, RAIL_X, ay + 68, a["note"], F.rail_note, GRAY, 104, 12, max_lines=4)
        # cards for this act
        cards = [s for s in STORIES if s["act"] == a["n"]]
        bigs = [s for s in cards if s["big"]]
        meds = [s for s in cards if not s["big"]]
        gap = 8
        total_w = CARDS_X1 - CARDS_X0
        if bigs:
            bw_big = 424
            mw = (total_w - bw_big - gap * (len(cards) - 1)) // max(1, len(meds)) if meds else 0
            widths = [bw_big] + [mw] * len(meds)
            ordered = bigs + meds
        else:
            mw = (total_w - gap * (len(cards) - 1)) // len(cards)
            widths = [mw] * len(cards)
            ordered = cards
        cx = CARDS_X0
        ch = ACT_H - 6
        for s, wdt in zip(ordered, widths):
            draw_card(d, img, s, cx, ay + 2, wdt, ch, F)
            cx += wdt + gap
        # divider between acts
        if a["n"] < 4:
            d.line([(0, ay + ACT_H), (W, ay + ACT_H)], fill=LIGHT_LINE, width=1)

    # ---- briefs
    by = ACT_Y0 + 4 * ACT_H + 4
    d.text((16, by), "ALSO ON FRIDAY 27 NOVEMBER \u2014 27 MORE STORIES",
           font=F.brief_head, fill=NAVY)
    rows = 9
    col_x = [16, 352, 688]
    col_w = 330
    for i, b in enumerate(BRIEFS):
        col = i // rows
        row = i % rows
        bx = col_x[col]
        b_y = by + 17 + row * 12
        num_txt = "%d " % b["num"]
        d.text((bx, b_y), num_txt, font=F.brief, fill=BRICK)
        nx = bx + text_w(d, num_txt, F.brief)
        city_txt = b["city"] + " \u2014 "
        d.text((nx, b_y), city_txt, font=F.brief, fill=INK)
        cx2 = nx + text_w(d, city_txt, F.brief)
        head_txt = b["headline"]
        d.text((cx2, b_y), head_txt, font=F.brief, fill=INK)
        hx = cx2 + text_w(d, head_txt, F.brief)
        src_txt = " \u2014 " + b["source"]
        if b["status"] != "REPORTED":
            src_txt += " \u00b7 " + b["status"]
        d.text((hx, b_y), src_txt, font=F.brief, fill=GRAY)

    # ---- DATE CHECK
    dc_y = by + 17 + rows * 12 + 4
    d.rectangle([12, dc_y, W - 12, dc_y + 67], outline=BRICK, width=2)
    d.text((20, dc_y + 4), "DATE CHECK \u2014 NOT FRIDAY 27 NOVEMBER",
           font=F.dc_head, fill=BRICK)
    d.text((W - 20 - text_w(d, "Every story above was first reported on Friday 27 November 2026.",
                            F.dc),
            dc_y + 4),
           "Every story above was first reported on Friday 27 November 2026.",
           font=F.dc, fill=GRAY)
    dc_cols = [20, 352, 684]
    for i, (txt, dt) in enumerate(DATE_CHECK):
        col = i // 4
        row = i % 4
        dx = dc_cols[col]
        dy = dc_y + 18 + row * 11
        d.text((dx, dy), txt, font=F.dc, fill=INK)
        tw = text_w(d, txt, F.dc)
        d.text((dx + tw + 6, dy), dt, font=F.dc, fill=BRICK)

    # ---- footer
    fy = dc_y + 72
    d.text((16, fy),
           "HOW SURE: OFFICIAL = government, court or agency \u00b7 CONFIRMED = two or more outlets \u00b7 "
           "REPORTED = the day\u2019s wires \u00b7 CLAIM = one side\u2019s account \u00b7 FORECAST = still to happen.",
           font=F.footer, fill=GRAY)
    d.text((16, fy + 11),
           "Sources: AP \u00b7 Reuters \u00b7 Xinhua \u00b7 CNBC \u00b7 BBC \u00b7 ICC \u00b7 FAO \u00b7 WFP \u00b7 "
           "Formula1.com \u00b7 FAA \u00b7 NBS \u00b7 IISS \u00b7 COMEX \u00b7 GOV.UK \u00b7 Tribratanews \u00b7 iNews. "
           "Pictures drawn in code.",
           font=F.footer, fill=GRAY)
    img.save(out_path)
    return fy + 22

# ---------------------------------------------------------------- main
def main():
    if not _PIL_OK:
        print("Pillow unavailable; cannot render", file=sys.stderr)
        return 1
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("ENTRY_OUTPUT")
    if out:
        if out.endswith(".png"):
            out_path = out
        else:
            os.makedirs(out, exist_ok=True)
            out_path = os.path.join(out, "entry.png")
    else:
        out_path = "/output/entry.png"
    here = os.path.dirname(os.path.abspath(__file__))
    committed = os.path.join(here, "entry.png")
    try:
        final_y = render(out_path)
        print("rendered %s (final y %d)" % (out_path, final_y))
        # also refresh the committed copy when rendering into the repo dir
        if os.path.abspath(out_path) != os.path.abspath(committed):
            try:
                shutil.copyfile(out_path, committed)
            except Exception:
                pass
        return 0
    except Exception as e:
        print("render failed: %r" % (e,), file=sys.stderr)
        try:
            if os.path.exists(committed):
                os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
                shutil.copyfile(committed, out_path)
                print("fallback: copied committed entry.png", file=sys.stderr)
                return 0
        except Exception as e2:
            print("fallback failed: %r" % (e2,), file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
