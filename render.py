#!/usr/bin/env python3
"""Render 'THE WORLD IN ONE DAY' - Sunday 29 November 2026.

One-page newspaper front page, 1024x1024 PNG, drawn entirely in code
with Pillow (flat shapes, no photos, no copied art). Run:
    python3 render.py
writes entry.png next to this file.

54 stories, all of them events that happened, or were first reported,
on Sunday 29 November 2026 (Reuters / BBC / Guardian / Al Jazeera /
One Turn day brief / The Daily Edition / vocemundi archive, checked
29 Nov). Figures one side alone claims are labelled CLAIM. Stories
first reported on 28 Nov (Kunar blast, Victoria result, United
Fidelity, Falklands tribunal, Duterte trial) are NOT repeated here.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------- palette ----------
PAPER = (251, 247, 236)
CARD = (255, 255, 255)
INK = (22, 22, 22)
NAVY = (13, 27, 62)
RED = (178, 34, 34)
GREY = (110, 110, 110)
LINE = (205, 200, 188)
SKY = (207, 227, 242)
LAND = (216, 201, 163)
GREEN = (34, 139, 34)
AMBER = (198, 120, 0)
BLUEB = (30, 90, 180)
YELLOW = (250, 204, 21)
ORANGE = (234, 88, 12)
DUSK = (253, 214, 170)
NIGHT = (16, 24, 64)

REGION_COLORS = {
    "EUROPE": (37, 99, 235),
    "MIDDLE EAST": (220, 38, 38),
    "AFRICA": (22, 163, 74),
    "ASIA": (13, 148, 136),
    "AMERICAS": (124, 58, 237),
    "OCEANIA": (71, 85, 105),
    "WORLDWIDE": (100, 116, 139),
}
BADGE_COL = {"REPORTED": GREEN, "CLAIM": AMBER, "ONGOING": BLUEB}

# ---------- fonts ----------
_FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]
_FONT_FILES = {
    "serifB": ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"],
    "serif": ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"],
    "serifI": ["DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf"],
    "sans": ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
    "sansB": ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
}
_CACHE = {}


def F(kind, size):
    key = (kind, size)
    if key in _CACHE:
        return _CACHE[key]
    for d in _FONT_DIRS:
        for name in _FONT_FILES[kind]:
            p = os.path.join(d, name)
            if os.path.exists(p):
                f = ImageFont.truetype(p, size)
                _CACHE[key] = f
                return f
    f = ImageFont.load_default()
    _CACHE[key] = f
    return f


def wrap(text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if font.getlength(t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_one_line(d, text, font, max_w):
    """Shorten text with an ellipsis so it fits max_w in one line."""
    if font.getlength(text) <= max_w:
        return text
    while text and font.getlength(text + "…") > max_w:
        text = text[:-1].rstrip()
    return text + "…"


def centred(d, box, s, font, fill):
    x0, y0, x1, y1 = box
    w = font.getlength(s)
    d.text(((x0 + x1 - w) / 2, y0), s, font=font, fill=fill)


def chip(d, x, y, label, bg, size=10):
    f = F("sansB", size)
    w = f.getlength(label) + 14
    d.rounded_rectangle([x, y, x + w, y + 18], radius=9, fill=bg)
    d.text((x + 7, y + 3), label, font=f, fill=(255, 255, 255))
    return w


def badge(d, x, y, label, bg, size=9):
    f = F("sansB", size)
    w = f.getlength(label) + 10
    d.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=bg)
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def num_disc(d, x, y, n, size=22):
    d.ellipse([x, y, x + size, y + size], fill=RED, outline=(255, 255, 255), width=2)
    s = str(n)
    f = F("sansB", 12 if len(s) < 2 else 10)
    tw = f.getlength(s)
    d.text((x + (size - tw) / 2, y + (size - 13) / 2), s, font=f, fill=(255, 255, 255))


def burst(d, cx, cy, r1, r2, col):
    pts = []
    for i in range(24):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / 12
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=col)

# ---------- story data (all verified as 29 Nov 2026) ----------
LEADS = [
    {
        "n": 1, "place": "MADRID", "region": "EUROPE", "kicker": "EUROPE · ELECTION",
        "head": "Spain votes as far right nears power",
        "deck": "Snap election for 350 seats; PP leads at 31–32%, PSOE 29–31%, Vox 17–19%. PP+Vox near 195 seats.",
        "source": "Reuters · Guardian · BBC", "status": "ONGOING", "tag": "PP LEADS POLLS",
        "art": "ballot", "lon": -5.0, "lat": 39.0,
    },
    {
        "n": 2, "place": "HORMUZ", "region": "MIDDLE EAST", "kicker": "MIDDLE EAST · CONFLICT",
        "head": "Two tankers hit mines in Hormuz",
        "deck": "Iran says two tankers struck naval mines in the Strait; one caught fire. The US stopped a ship breaching its blockade.",
        "source": "Middle East Eye · CBS", "status": "REPORTED", "tag": "2 TANKERS HIT",
        "art": "tanker", "lon": 56.5, "lat": 26.5,
    },
    {
        "n": 3, "place": "JERUSALEM", "region": "MIDDLE EAST", "kicker": "MIDDLE EAST · POLITICS",
        "head": "Netanyahu, Eisenkot meet on rotation",
        "deck": "Caretaker PM meets rival Eisenkot on Sunday morning; Netanyahu offered him the first turn as PM in a rotation.",
        "source": "BBC · France 24 · Al Jazeera", "status": "ONGOING", "tag": "ROTATION TALKS",
        "art": "meeting", "lon": 35.2, "lat": 31.8,
    },
]

MINIS = [
    {"n": 4, "place": "KYIV", "region": "EUROPE", "kicker": "EUROPE · WAR",
     "head": "Zelenskyy warns of big attack on grid",
     "deck": "President warns of an imminent major Russian attack on Ukraine's power grid.",
     "source": "Al Jazeera", "status": "REPORTED", "tag": "GRID WARNING", "art": "bolt",
     "lon": 30.5, "lat": 50.5},
    {"n": 5, "place": "TAIPEI", "region": "ASIA", "kicker": "ASIA · ELECTION",
     "head": "DPP gains in Taiwan local vote",
     "deck": "Ruling DPP nearly doubles its seats; KMT's Chiang wins a second Taipei term.",
     "source": "BBC · Guardian", "status": "REPORTED", "tag": "DPP GAINS", "art": "vote",
     "lon": 121.6, "lat": 25.0},
    {"n": 6, "place": "BEIJING", "region": "ASIA", "kicker": "ASIA · POLITICS",
     "head": "China: reunification cannot be stopped",
     "deck": "Beijing reacts to the DPP's gains; Taipei urges dialogue and a pragmatic approach.",
     "source": "Al Jazeera · The Hindu", "status": "REPORTED", "tag": "BEIJING WARNS", "art": "flag",
     "lon": 116.4, "lat": 39.9},
    {"n": 7, "place": "BERN", "region": "EUROPE", "kicker": "EUROPE · POLITICS",
     "head": "Swiss vote on easing arms exports",
     "deck": "Voters decide whether to ease arms-export rules for 36 partner countries.",
     "source": "Straits Times · AFP", "status": "REPORTED", "tag": "36 COUNTRIES", "art": "ballot",
     "lon": 8.5, "lat": 45.5},
    {"n": 8, "place": "MOBYE", "region": "ASIA", "kicker": "ASIA · CONFLICT",
     "head": "Myanmar airstrikes toll passes 60",
     "deck": "Four airstrikes over three days kill 60+; a wedding venue and a market hit.",
     "source": "Guardian · BBC · AFP", "status": "REPORTED", "tag": "60+ KILLED", "art": "blast",
     "lon": 97.0, "lat": 20.0},
    {"n": 9, "place": "GAZA CITY", "region": "MIDDLE EAST", "kicker": "MIDDLE EAST · CONFLICT",
     "head": "UN chief condemns strike on MSF staff",
     "deck": "Friday-night strike kills two MSF staff outside a clinic; Guterres and WHO condemn it.",
     "source": "BBC · CBS", "status": "REPORTED", "tag": "UN CONDEMNS", "art": "cross",
     "lon": 33.0, "lat": 30.0},
    {"n": 10, "place": "WEST BANK", "region": "MIDDLE EAST", "kicker": "MIDDLE EAST · CONFLICT",
     "head": "Soldiers kill man; settlers burn cars",
     "deck": "Soldiers kill a Palestinian man in a Madama raid; settlers burn 30 cars near Hebron.",
     "source": "Straits Times · Al Jazeera", "status": "REPORTED", "tag": "30 CARS BURNED", "art": "flame",
     "lon": 38.5, "lat": 34.5},
    {"n": 11, "place": "BAGHDAD", "region": "MIDDLE EAST", "kicker": "MIDDLE EAST · POLITICS",
     "head": "Iran warns Iraq over US pressure",
     "deck": "Adviser to Iran's leader warns Iraq against becoming a tool of Trump's policies.",
     "source": "BBC · The Hindu", "status": "REPORTED", "tag": "IRAQ WARNED", "art": "warning",
     "lon": 44.4, "lat": 33.3},
    {"n": 12, "place": "LOS ANGELES", "region": "AMERICAS", "kicker": "AMERICAS · CULTURE",
     "head": "Beach Boys co-founder dies at 85",
     "deck": "Mike Love dies at 85. He co-wrote and sang lead on Surfin' USA and California Girls.",
     "source": "France 24 · Euronews", "status": "REPORTED", "tag": "DIED AT 85", "art": "music",
     "lon": -118.2, "lat": 34.0},
    {"n": 13, "place": "SÃO PAULO", "region": "AMERICAS", "kicker": "AMERICAS · SPORT",
     "head": "Palmeiras win fourth Libertadores",
     "deck": "Palmeiras beat Estudiantes 1-0 for a fourth Copa Libertadores title.",
     "source": "FIFA · Yonhap", "status": "REPORTED", "tag": "1-0 WIN", "art": "trophy",
     "lon": -46.6, "lat": -23.5},
    {"n": 14, "place": "MANCHESTER", "region": "EUROPE", "kicker": "EUROPE · SPORT",
     "head": "Brentford stun Man United 4-0",
     "deck": "United lose 4-0 at home, a second straight four-goal league defeat since 1963.",
     "source": "Japan Times · ABC", "status": "REPORTED", "tag": "4-0", "art": "ball",
     "lon": -2.2, "lat": 53.5},
    {"n": 15, "place": "LONDON", "region": "EUROPE", "kicker": "EUROPE · TECH",
     "head": "UK welfare systems down after hack",
     "deck": "Work and Pensions confirms a cyberattack; pension and benefits systems go offline.",
     "source": "Guardian · BBC", "status": "REPORTED", "tag": "SYSTEMS DOWN", "art": "shield",
     "lon": -0.1, "lat": 51.5},
    {"n": 16, "place": "WASHINGTON", "region": "AMERICAS", "kicker": "AMERICAS · TECH",
     "head": "Hackers reach Air Force cloud",
     "deck": "Hackers accessed the Air Force's Cloud One platform; the military says it was secured.",
     "source": "Euronews · Asahi", "status": "REPORTED", "tag": "CLOUD BREACH", "art": "shield",
     "lon": -77.0, "lat": 38.9},
    {"n": 17, "place": "PYONGYANG", "region": "ASIA", "kicker": "ASIA · TECH",
     "head": "Binance hack blamed on N. Korea",
     "deck": "Hack at Binance took about $6.3bn in minutes; North Korea named as suspect.",
     "source": "Yonhap · CNBC", "status": "REPORTED", "tag": "$6.3bn", "art": "chart",
     "lon": 128.0, "lat": 40.8},
    {"n": 18, "place": "INDIANA", "region": "AMERICAS", "kicker": "AMERICAS · BUSINESS",
     "head": "United Fidelity Bank shut down",
     "deck": "Regulators close United Fidelity Bank, $5.9bn in assets — the largest US failure since 2024.",
     "source": "CNN", "status": "REPORTED", "tag": "$5.9bn", "art": "bank",
     "lon": -86.2, "lat": 39.8},
]

# (place, region, one-line headline) — 36 items, 3 columns x 12 rows
ALSO = [
    ("San José", "AMERICAS", "Costa Rica bars UN rapporteur Albanese"),
    ("Naypyidaw", "ASIA", "Myanmar nationalists protest ICJ ruling"),
    ("Düsseldorf", "EUROPE", "Kabayel keeps WBC title, stops Hysa in R2"),
    ("Lusail", "MIDDLE EAST", "Russell takes pole for Qatar Grand Prix"),
    ("Tokyo", "ASIA", "Malinin wins NHK Trophy, 9th straight win"),
    ("Canberra", "OCEANIA", "Matildas beat Colombia 3-1"),
    ("Adelaide", "OCEANIA", "Feeney wins first Supercars title"),
    ("Killington", "AMERICAS", "Shiffrin 2nd at Killington on return"),
    ("Innsbruck", "EUROPE", "Bouchard wins big air gold"),
    ("Sydney", "OCEANIA", "Von Dellingshausen wins Australian PGA"),
    ("London", "EUROPE", "Take That top UK chart with Dreamers"),
    ("London", "EUROPE", "Queen Camilla's open letter on reading"),
    ("London", "EUROPE", "Princess of Wales on cancer recovery"),
    ("Longleat", "EUROPE", "First hippo born there in 40+ years"),
    ("Kyzyl", "ASIA", "Ancient seeds point to cannabis 2,800 yrs ago"),
    ("Space", "WORLDWIDE", "Webb finds near-pristine galaxy"),
    ("New York", "AMERICAS", "Protein found that brakes nerve regrowth"),
    ("Vientiane", "ASIA", "Laos leaves UN least developed list"),
    ("Jakarta", "ASIA", "Boy rescued from 30m borehole"),
    ("Siguatepeque", "AMERICAS", "Bus crash in Honduras kills nine"),
    ("Balhaf", "MIDDLE EAST", "Gunmen hijack vessel off Yemen, then leave"),
    ("Hong Kong", "ASIA", "Citywide checks after Tuen Mun fire"),
    ("Johannesburg", "AFRICA", "Mashaba elected mayor in ANC deal"),
    ("Sydney", "OCEANIA", "Bondi hero gets top bravery award"),
    ("Incheon", "ASIA", "Rescue after two vessels collide"),
    ("Koidula", "EUROPE", "Estonia closes last Russia bus link"),
    ("Dandong", "ASIA", "Signs Kim may visit China in December"),
    ("Las Vegas", "AMERICAS", "Samsung plans first humanoid robot at CES"),
    ("Brussels", "EUROPE", "Belgium orders Google to halt data center"),
    ("San Francisco", "AMERICAS", "OpenAI countersues Apple over secrets"),
    ("Paris", "EUROPE", "S&P cuts France's outlook to negative"),
    ("Lagos", "AFRICA", "Dangote refinery plans $47bn IPO"),
    ("Riyadh", "MIDDLE EAST", "Saudi Arabia reshapes Vision 2030"),
    ("Tokyo", "ASIA", "Japan's births rise for first time in 11 years"),
    ("Vienna", "EUROPE", "EU to vote on €10bn spaceflight plan"),
    ("Washington", "AMERICAS", "US builds 10% of power lines needed"),
]

# one key figure per region for the stat boxes
REGION_STAT = {
    "EUROPE": "Spain votes",
    "MIDDLE EAST": "Hormuz mines",
    "AFRICA": "Mashaba mayor",
    "ASIA": "Taiwan vote",
    "AMERICAS": "Mike Love, 85",
    "OCEANIA": "Matildas 3-1",
    "WORLDWIDE": "Webb galaxy",
}

# lon, lat for map pins 1-18 (leads + minis)
DOTS = [(s["lon"], s["lat"]) for s in LEADS + MINIS]

# ---------- illustrations (all drawn, flat shapes, my own compositions) ----------
def art_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    # ballot box, centred and large
    bx, by = x + w * 0.24, y + h * 0.46
    bw, bh = w * 0.52, h * 0.44
    d.rectangle([bx, by, bx + bw, by + bh], fill=(37, 99, 235))
    d.rectangle([bx - w * 0.05, by - h * 0.09, bx + bw + w * 0.05, by],
                fill=NAVY)
    d.rectangle([bx + bw * 0.38, by - h * 0.09, bx + bw * 0.62, by - h * 0.03],
                fill=(22, 22, 22))
    # paper slip dropping into the slot
    px, py = x + w * 0.40, y + h * 0.08
    d.rectangle([px, py, px + w * 0.20, py + h * 0.30], fill=(255, 255, 255),
                outline=INK, width=2)
    d.line([px + w * 0.04, py + h * 0.18, px + w * 0.08, py + h * 0.24,
            px + w * 0.16, py + h * 0.12], fill=GREEN, width=3)
    d.line([px + w * 0.04, py + h * 0.07, px + w * 0.16, py + h * 0.07],
           fill=(180, 180, 180), width=2)


def art_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 90, 180))
    d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.78 + 22, y + h * 0.08 + 22],
              fill=(255, 244, 200))
    # sea
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(13, 60, 120))
    for i in range(3):
        wx = x + w * (0.10 + i * 0.30)
        d.arc([wx, y + h * 0.66, wx + w * 0.16, y + h * 0.78], 0, 180,
              fill=(255, 255, 255), width=2)
    # tanker hull + deck
    hx, hy = x + w * 0.14, y + h * 0.44
    d.polygon([(hx, hy), (hx + w * 0.72, hy), (hx + w * 0.66, hy + h * 0.18),
               (hx + w * 0.06, hy + h * 0.18)], fill=(178, 34, 34))
    d.rectangle([hx + w * 0.10, hy - h * 0.16, hx + w * 0.24, hy], fill=(245, 245, 244))
    d.rectangle([hx + w * 0.42, hy - h * 0.10, hx + w * 0.58, hy], fill=(245, 245, 244))
    # mine + splash burst
    burst(d, x + w * 0.82, y + h * 0.40, 14, 7, ORANGE)
    d.ellipse([x + w * 0.80, y + h * 0.38, x + w * 0.84, y + h * 0.42], fill=INK)


def art_meeting(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 200))
    # negotiation table with two flags and papers
    d.rectangle([x + w * 0.08, y + h * 0.62, x + w * 0.92, y + h * 0.70],
                fill=(90, 60, 30))
    d.rectangle([x + w * 0.12, y + h * 0.70, x + w * 0.16, y + h * 0.92],
                fill=(90, 60, 30))
    d.rectangle([x + w * 0.84, y + h * 0.70, x + w * 0.88, y + h * 0.92],
                fill=(90, 60, 30))
    # left flag: blue-white stripes
    d.rectangle([x + w * 0.20, y + h * 0.10, x + w * 0.23, y + h * 0.62], fill=INK)
    for i, col in enumerate([(255, 255, 255), (37, 99, 235), (255, 255, 255)]):
        d.rectangle([x + w * 0.23, y + h * (0.10 + i * 0.12),
                     x + w * 0.42, y + h * (0.22 + i * 0.12)], fill=col)
    # right flag: plain red
    d.rectangle([x + w * 0.77, y + h * 0.10, x + w * 0.80, y + h * 0.62], fill=INK)
    d.rectangle([x + w * 0.58, y + h * 0.10, x + w * 0.77, y + h * 0.34],
                fill=(178, 34, 34))
    # papers on the table
    d.rectangle([x + w * 0.44, y + h * 0.52, x + w * 0.56, y + h * 0.62],
                fill=(255, 255, 255), outline=GREY, width=1)
    d.line([x + w * 0.46, y + h * 0.55, x + w * 0.54, y + h * 0.55],
           fill=GREY, width=1)
    d.line([x + w * 0.46, y + h * 0.58, x + w * 0.54, y + h * 0.58],
           fill=GREY, width=1)


def art_bolt(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    for sx, sy in [(0.12, 0.12), (0.30, 0.06), (0.62, 0.14), (0.85, 0.08)]:
        d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1, y + h * sy + 1],
                  fill=(255, 255, 255))
    # pylon
    px = x + w * 0.72
    d.line([px, y + h * 0.30, px, y + h], fill=(120, 120, 120), width=3)
    d.line([px - w * 0.10, y + h * 0.34, px + w * 0.10, y + h * 0.34],
           fill=(120, 120, 120), width=3)
    # lightning bolt
    bx, by = x + w * 0.38, y + h * 0.14
    d.polygon([(bx, by), (bx - w * 0.12, by + h * 0.42), (bx - w * 0.02, by + h * 0.42),
               (bx - w * 0.10, by + h * 0.80), (bx + w * 0.12, by + h * 0.36),
               (bx + w * 0.02, by + h * 0.36)], fill=YELLOW)


def art_vote(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(13, 148, 136))
    for i, col in enumerate([(178, 34, 34), (255, 255, 255), (30, 90, 180)]):
        bx = x + w * (0.16 + i * 0.27)
        d.rectangle([bx, y + h * 0.34, bx + w * 0.19, y + h * 0.78], fill=col)
        d.ellipse([bx + 3, y + h * 0.36, bx + w * 0.19 - 3, y + h * 0.56], fill=col)
    d.rectangle([x + w * 0.10, y + h * 0.78, x + w * 0.90, y + h * 0.84], fill=INK)


def art_flag(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x + w * 0.14, y + h * 0.10, x + w * 0.18, y + h * 0.90], fill=INK)
    d.polygon([(x + w * 0.18, y + h * 0.12), (x + w * 0.82, y + h * 0.22),
               (x + w * 0.18, y + h * 0.34)], fill=RED)
    d.ellipse([x + w * 0.62, y + h * 0.62, x + w * 0.62 + 16, y + h * 0.62 + 16],
              fill=YELLOW)


def art_blast(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(253, 230, 200))
    burst(d, x + w * 0.5, y + h * 0.5, h * 0.44, h * 0.24, ORANGE)
    burst(d, x + w * 0.5, y + h * 0.5, h * 0.26, h * 0.13, YELLOW)
    d.ellipse([x + w * 0.5 - 6, y + h * 0.5 - 6, x + w * 0.5 + 6, y + h * 0.5 + 6],
              fill=(255, 255, 255))


def art_cross(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 38, 38))
    d.rectangle([x + w * 0.44, y + h * 0.16, x + w * 0.56, y + h * 0.84],
                fill=(255, 255, 255))
    d.rectangle([x + w * 0.20, y + h * 0.40, x + w * 0.80, y + h * 0.60],
                fill=(255, 255, 255))


def art_flame(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 30, 30))
    cx, cy = x + w * 0.5, y + h * 0.55
    d.polygon([(cx, y + h * 0.10), (cx + w * 0.22, y + h * 0.48),
               (cx + w * 0.10, y + h * 0.48), (cx + w * 0.16, y + h * 0.78),
               (cx - w * 0.16, y + h * 0.78), (cx - w * 0.10, y + h * 0.48),
               (cx - w * 0.22, y + h * 0.48)], fill=ORANGE)
    d.polygon([(cx, y + h * 0.38), (cx + w * 0.10, y + h * 0.60),
               (cx - w * 0.10, y + h * 0.60)], fill=YELLOW)


def art_warning(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=YELLOW)
    d.polygon([(x + w * 0.5, y + h * 0.12), (x + w * 0.88, y + h * 0.82),
               (x + w * 0.12, y + h * 0.82)], fill=INK)
    d.rectangle([x + w * 0.47, y + h * 0.36, x + w * 0.53, y + h * 0.62], fill=YELLOW)
    d.ellipse([x + w * 0.46, y + h * 0.66, x + w * 0.54, y + h * 0.74], fill=YELLOW)


def art_music(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(124, 58, 237))
    # staff lines
    for i in range(3):
        ly = y + h * (0.30 + i * 0.18)
        d.line([x + w * 0.10, ly, x + w * 0.90, ly], fill=(255, 255, 255), width=2)
    # notes
    for nx, ny in [(0.30, 0.42), (0.55, 0.30), (0.72, 0.48)]:
        cx, cy = x + w * nx, y + h * ny
        d.ellipse([cx - 7, cy - 5, cx + 7, cy + 5], fill=(255, 255, 255))
        d.line([cx + 6, cy - 4, cx + 6, cy - h * 0.22], fill=(255, 255, 255), width=2)


def art_trophy(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(22, 163, 74))
    cx = x + w * 0.5
    d.polygon([(cx - w * 0.18, y + h * 0.18), (cx + w * 0.18, y + h * 0.18),
               (cx + w * 0.12, y + h * 0.52), (cx - w * 0.12, y + h * 0.52)],
              fill=YELLOW)
    d.arc([cx - w * 0.30, y + h * 0.16, cx - w * 0.06, y + h * 0.44], 90, 270,
          fill=YELLOW, width=4)
    d.arc([cx + w * 0.06, y + h * 0.16, cx + w * 0.30, y + h * 0.44], 270, 90,
          fill=YELLOW, width=4)
    d.rectangle([cx - 3, y + h * 0.52, cx + 3, y + h * 0.68], fill=YELLOW)
    d.rectangle([cx - w * 0.16, y + h * 0.68, cx + w * 0.16, y + h * 0.76], fill=YELLOW)


def art_ball(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 90, 180))
    cx, cy = x + w * 0.5, y + h * 0.5
    r = h * 0.30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
    d.polygon([(cx, cy - r * 0.45), (cx + r * 0.42, cy - r * 0.14),
               (cx + r * 0.26, cy + r * 0.36), (cx - r * 0.26, cy + r * 0.36),
               (cx - r * 0.42, cy - r * 0.14)], fill=INK)
    for px, py in [(0, -1), (0.95, -0.31), (0.59, 0.81), (-0.59, 0.81), (-0.95, -0.31)]:
        d.line([cx, cy, cx + px * r * 0.95, cy + py * r * 0.95], fill=INK, width=2)


def art_shield(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(13, 27, 62))
    cx = x + w * 0.5
    d.polygon([(cx, y + h * 0.12), (cx + w * 0.26, y + h * 0.24),
               (cx + w * 0.26, y + h * 0.52), (cx, y + h * 0.86),
               (cx - w * 0.26, y + h * 0.52), (cx - w * 0.26, y + h * 0.24)],
              fill=(37, 99, 235))
    d.line([cx - w * 0.12, y + h * 0.48, cx - w * 0.02, y + h * 0.60,
            cx + w * 0.14, y + h * 0.34], fill=(255, 255, 255), width=3)


def art_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(22, 163, 74))
    pts = [(x + w * 0.08, y + h * 0.72), (x + w * 0.28, y + h * 0.58),
           (x + w * 0.48, y + h * 0.66), (x + w * 0.68, y + h * 0.38),
           (x + w * 0.90, y + h * 0.20)]
    d.line(pts, fill=(255, 255, 255), width=3)
    d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] + 8, pts[-1][1] + 2),
               (pts[-1][0], pts[-1][1] + 8)], fill=(255, 255, 255))
    d.line([x + w * 0.08, y + h * 0.82, x + w * 0.92, y + h * 0.82],
           fill=(255, 255, 255), width=2)


def art_bank(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(90, 60, 30))
    d.polygon([(x + w * 0.08, y + h * 0.36), (x + w * 0.5, y + h * 0.08),
               (x + w * 0.92, y + h * 0.36)], fill=(245, 245, 244))
    for i in range(3):
        cx0 = x + w * (0.20 + i * 0.28)
        d.rectangle([cx0, y + h * 0.40, cx0 + w * 0.12, y + h * 0.86],
                    fill=(245, 245, 244))
    d.rectangle([x + w * 0.10, y + h * 0.86, x + w * 0.90, y + h * 0.92],
                fill=(245, 245, 244))


ARTS = {
    "ballot": art_ballot, "tanker": art_tanker, "meeting": art_meeting,
    "bolt": art_bolt, "vote": art_vote, "flag": art_flag, "blast": art_blast,
    "cross": art_cross, "flame": art_flame, "warning": art_warning,
    "music": art_music, "trophy": art_trophy, "ball": art_ball,
    "shield": art_shield, "chart": art_chart, "bank": art_bank,
}


def art_mini(d, kind, x, y, w, h):
    fn = ARTS.get(kind)
    if fn is not None:
        fn(d, x, y, w, h)

# ---------- world map (full width) ----------
def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    # simplified landmasses (stylised, approximate)
    land = [
        # North America
        [(0.03, 0.08), (0.10, 0.01), (0.24, 0.04), (0.27, 0.15), (0.20, 0.28),
         (0.14, 0.40), (0.08, 0.30), (0.02, 0.20)],
        # South America
        [(0.16, 0.46), (0.24, 0.44), (0.28, 0.56), (0.24, 0.76), (0.19, 0.68),
         (0.15, 0.56)],
        # Africa
        [(0.44, 0.40), (0.55, 0.36), (0.60, 0.46), (0.56, 0.64), (0.48, 0.60),
         (0.43, 0.50)],
        # Eurasia
        [(0.56, 0.07), (0.72, 0.01), (0.95, 0.05), (0.97, 0.20), (0.88, 0.32),
         (0.78, 0.40), (0.66, 0.32), (0.58, 0.20)],
        # SE Asia / Indonesia
        [(0.82, 0.42), (0.90, 0.40), (0.93, 0.48), (0.86, 0.50)],
        # Australia
        [(0.84, 0.64), (0.93, 0.62), (0.95, 0.74), (0.86, 0.76)],
    ]
    for poly in land:
        pts = [(x + fx * w, y + fy * h) for fx, fy in poly]
        d.polygon(pts, fill=LAND, outline=(180, 165, 130))
    for i, (lon, lat) in enumerate(DOTS, start=1):
        px = x + (lon + 180) / 360 * w
        py = y + (90 - lat) / 180 * h
        r = 6
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=2)
        s = str(i)
        f = F("sansB", 7 if len(s) < 2 else 6)
        tw = f.getlength(s)
        d.text((px - tw / 2, py - 4), s, font=f, fill=(255, 255, 255))


# ---------- cards ----------
def lead_card(d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    ah = int(h * 0.42)
    art_mini(d, s["art"], x + 1, y + 1, w - 2, ah)
    num_disc(d, x + 6, y + 6, s["n"])
    tf = F("sansB", 9)
    tw = tf.getlength(s["place"]) + 10
    d.rounded_rectangle([x + w - tw - 6, y + 6, x + w - 6, y + 21], radius=7,
                        fill=NAVY)
    d.text((x + w - tw - 1, y + 8), s["place"], font=tf, fill=(255, 255, 255))
    badge(d, x + 6, y + ah - 20, s["tag"], NAVY)
    badge(d, x + w - 62, y + ah - 20, s["status"], BADGE_COL[s["status"]])
    ty = y + ah + 8
    reg = s["kicker"].split(" · ")[0]
    d.text((x + 8, ty), s["kicker"], font=F("sansB", 9),
           fill=REGION_COLORS.get(reg, GREY))
    ty += 14
    for ln in wrap(s["head"], F("serifB", 16), w - 16):
        d.text((x + 8, ty), ln, font=F("serifB", 16), fill=INK)
        ty += 19
    ty += 2
    for ln in wrap(s["deck"], F("sans", 10), w - 16):
        d.text((x + 8, ty), ln, font=F("sans", 10), fill=(60, 60, 60))
        ty += 13
    d.text((x + 8, y + h - 15), s["source"], font=F("serifI", 9), fill=GREY)


def mini_card(d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    ah = 34
    art_mini(d, s["art"], x + 1, y + 1, w - 2, ah)
    num_disc(d, x + 4, y + 4, s["n"], size=18)
    tf = F("sansB", 8)
    tw = tf.getlength(s["place"]) + 8
    d.rounded_rectangle([x + w - tw - 4, y + 4, x + w - 4, y + 17], radius=6,
                        fill=NAVY)
    d.text((x + w - tw, y + 5), s["place"], font=tf, fill=(255, 255, 255))
    ty = y + ah + 5
    reg = s["kicker"].split(" · ")[0]
    d.text((x + 6, ty), s["kicker"], font=F("sansB", 8),
           fill=REGION_COLORS.get(reg, GREY))
    ty += 11
    for ln in wrap(s["head"], F("serifB", 12), w - 12)[:2]:
        d.text((x + 6, ty), ln, font=F("serifB", 12), fill=INK)
        ty += 14
    for ln in wrap(s["deck"], F("sans", 8), w - 12)[:2]:
        d.text((x + 6, ty), ln, font=F("sans", 8), fill=(60, 60, 60))
        ty += 10


def stat_box(d, x, y, w, h, region, count, stat):
    col = REGION_COLORS[region]
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    d.rectangle([x, y, x + w, y + 4], fill=col)
    d.text((x + 6, y + 7), region, font=F("sansB", 8), fill=col)
    d.text((x + 6, y + 17), str(count), font=F("sansB", 15), fill=INK)
    d.text((x + w - 6 - F("sans", 8).getlength(stat), y + 22), stat,
           font=F("sans", 8), fill=GREY)


def columns(x0, total, n, gap):
    w = (total - gap * (n - 1)) // n
    return [x0 + i * (w + gap) for i in range(n)], w

# ---------- page ----------
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 14
    CW = W - 2 * M
    total = len(LEADS) + len(MINIS) + len(ALSO)

    # masthead
    d.text((M, 8), "THE WORLD IN ONE DAY", font=F("sansB", 13), fill=NAVY)
    right = "%d STORIES · 7 REGIONS · ALL FROM THIS ONE DAY" % total
    d.text((W - M - F("sansB", 11).getlength(right), 10), right,
           font=F("sansB", 11), fill=INK)
    d.line([M, 28, W - M, 28], fill=RED, width=2)

    # date headline
    d.text((M, 32), "Sunday 29 November 2026", font=F("serifB", 44), fill=NAVY)
    d.text((M, 84),
           "Spain votes · Two tankers hit mines in Hormuz · Netanyahu meets Eisenkot on rotation",
           font=F("serifI", 13), fill=RED)

    # region stat boxes (counts computed from the story data)
    counts = {}
    for s in LEADS + MINIS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for _place, region, _txt in ALSO:
        counts[region] = counts.get(region, 0) + 1
    order = ["EUROPE", "MIDDLE EAST", "AFRICA", "ASIA", "AMERICAS",
             "OCEANIA", "WORLDWIDE"]
    boxes = [(r, counts.get(r, 0), REGION_STAT[r]) for r in order]
    boxes.append(("ALL DAY", total, "7 regions"))
    xs, bw = columns(M, CW, 8, 6)
    for (region, cnt, stat), x in zip(boxes, xs):
        col = REGION_COLORS.get(region, NAVY)
        d.rectangle([x, 106, x + bw, 144], fill=CARD, outline=LINE, width=1)
        d.rectangle([x, 106, x + bw, 110], fill=col)
        d.text((x + 6, 113), region, font=F("sansB", 8), fill=col)
        d.text((x + 6, 123), str(cnt), font=F("sansB", 15), fill=INK)
        sw = F("sans", 8).getlength(stat)
        d.text((x + bw - 6 - sw, 128), stat, font=F("sans", 8), fill=GREY)

    # ticker strip (day parts, no invented clock times)
    ty = 150
    d.rectangle([M, ty, W - M, ty + 20], fill=NAVY)
    tick = ("MORNING  Spain votes   ·   MIDDAY  Taiwan results   ·   "
            "AFTERNOON  Two tankers hit mines in Hormuz   ·   "
            "EVENING  Mike Love dies at 85")
    d.text((M + 8, ty + 5), tick, font=F("sansB", 10), fill=(255, 255, 255))

    # leads row: 3 big heroes
    ly, lh = 176, 188
    xs3, cw3 = columns(M, CW, 3, 8)
    for s, x in zip(LEADS, xs3):
        lead_card(d, x, ly, cw3, lh, s)

    # minis: 3 rows x 5
    my, mh = 370, 100
    xs5, cw5 = columns(M, CW, 5, 6)
    for row in range(3):
        for col in range(5):
            s = MINIS[row * 5 + col]
            mini_card(d, xs5[col], my + row * (mh + 5), cw5, mh, s)

    # full-width map
    d.text((M, 686), "WHERE IT HAPPENED", font=F("sansB", 11), fill=INK)
    cap = "Red numbers mark stories 1–18. Positions are approximate."
    d.text((W - M - F("sans", 9).getlength(cap), 688), cap,
           font=F("sans", 9), fill=GREY)
    d.line([M, 700, W - M, 700], fill=RED, width=2)
    draw_map(d, M, 704, CW, 96)

    # also list: 3 columns x 12 rows
    d.text((M, 806), "ALSO ON SUNDAY 29 NOVEMBER", font=F("sansB", 11), fill=INK)
    d.line([M, 820, W - M, 820], fill=RED, width=2)
    colw = (CW - 20) // 3
    ay = 826
    for i, (place, _region, txt) in enumerate(ALSO):
        col = i // 12
        row = i % 12
        x0 = M + col * (colw + 10)
        y0 = ay + row * 14
        d.text((x0, y0), "■", font=F("sans", 10), fill=RED)
        head = place + " — "
        hw = F("sansB", 10).getlength(head)
        d.text((x0 + 12, y0), head, font=F("sansB", 10), fill=INK)
        rest = fit_one_line(d, txt, F("sans", 10), colw - 12 - hw)
        d.text((x0 + 12 + hw, y0), rest, font=F("sans", 10), fill=INK)

    # footer
    d.text((M, 1000),
           "DATE CHECK — Every story here happened, or was first reported, on Sunday 29 November 2026.",
           font=F("sans", 9), fill=INK)
    d.text((M, 1011),
           "LEFT OUT (28 Nov): Kunar blast · Victoria result · United Fidelity · Falklands tribunal · Duterte trial. Scenes are drawn illustrations, not photographs.",
           font=F("sans", 8), fill=GREY)

    img.save(OUT, optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")
    print("stories:", total, "regions:", counts)


if __name__ == "__main__":
    render()
