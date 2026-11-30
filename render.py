#!/usr/bin/env python3
"""Render the front page for 29 November 2026 as a single square image.

Draws a white broadsheet (1024x1024) with PIL: masthead, a day-at-a-glance
strip, three lead stories with drawn scenes, eight region stat boxes,
twelve mini stories with small pictograms, a world map with numbered pins,
a strip of shorter items, and a footer naming the stories left out because
they belong to other days. Every story was checked against a real report
from 29 November 2026 (or, where noted, reported that day).

Run: python3 render.py  -> writes entry.png next to this file.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

W, H = 1024, 1024
MARGIN = 28
CW = W - 2 * MARGIN  # 968

INK = (17, 17, 17)
MUTED = (90, 90, 90)
RULE = (200, 200, 200)
PAPER = (255, 255, 255)
RED = (176, 30, 36)
NAVY = (27, 42, 74)
SEA = (214, 232, 240)
LAND = (220, 231, 220)
LAND_LINE = (168, 191, 168)
GRID = (227, 234, 238)

REGION = {
    "EUROPE": (46, 90, 136),
    "MIDDLE EAST": (166, 58, 46),
    "ASIA": (46, 125, 79),
    "AMERICAS": (106, 76, 147),
    "OCEANIA": (31, 122, 140),
    "WORLDWIDE": (90, 90, 90),
}


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    return ImageFont.truetype(path, size)


F_TITLE = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_SANSB = lambda s: font("DejaVuSans-Bold.ttf", s)


def tint(rgb, frac=0.88):
    """Mix a colour toward white; used for the pale mini art bands."""
    return tuple(int(255 - (255 - c) * (1 - frac)) for c in rgb)


def wrap(draw, text, fnt, max_w):
    """Split text into lines that fit max_w pixels (greedy, word by word)."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories

LEADS = [
    {
        "num": 1, "city": "MADRID", "region": "EUROPE",
        "tag": "SPAIN VOTES",
        "headline": "Sánchez concedes as PP and Vox win a majority",
        "deck": ("PP 133–134 seats, PSOE 115–116, Vox 52–53. PP and Vox hold "
                 "185–186 of 350 seats, above the 176 needed. Turnout near 79%, "
                 "the highest since 1982, ends eight years of Sánchez."),
        "scene": "spain",
    },
    {
        "num": 2, "city": "STRAIT OF HORMUZ", "region": "MIDDLE EAST",
        "tag": "IRAN SAYS — CLAIM",
        "headline": "Iran says two tankers hit mines in the Strait",
        "deck": ("The IRGC Navy says two “violating” tankers struck mines and "
                 "caught fire, one a supertanker carrying over 2m barrels, "
                 "north of Khasab. No vessel names, flags or casualties confirmed."),
        "scene": "hormuz",
    },
    {
        "num": 3, "city": "TAIPEI", "region": "ASIA",
        "tag": "TAIWAN VOTES",
        "headline": "DPP doubles its seats in Taiwan local vote",
        "deck": ("Final count: DPP 10 of 22 city and county posts, up from 5; "
                 "KMT 11, down from 14; one independent. DPP flips Taichung; "
                 "Chiang Wan-an is re-elected in Taipei. The nuclear referendum passes."),
        "scene": "taiwan",
    },
]

MINIS = [
    {"num": 4, "city": "MYANMAR", "region": "ASIA", "icon": "plane",
     "headline": "Airstrikes kill 60+ over three days",
     "deck": "A wedding in Mobye and a market in Mrauk-U were hit on Saturday; toll reported Sunday."},
    {"num": 5, "city": "GAZA CITY", "region": "MIDDLE EAST", "icon": "cross",
     "headline": "UN condemns strike on MSF clinic",
     "deck": "Two unarmed watchmen were killed at a Gaza City clinic on Friday night."},
    {"num": 6, "city": "WEST BANK", "region": "MIDDLE EAST", "icon": "flame",
     "headline": "Soldier kills man; settlers burn cars",
     "deck": "A man was shot dead and settlers torched cars in a day of violence reported Sunday."},
    {"num": 7, "city": "BAGHDAD", "region": "MIDDLE EAST", "icon": "warn",
     "headline": "Iran warns Iraq over US pressure",
     "deck": "Tehran warns Baghdad against yielding to US pressure as Hormuz tensions rise."},
    {"num": 8, "city": "BERN", "region": "EUROPE", "icon": "ballot",
     "headline": "Swiss vote to ease arms exports",
     "deck": "54.3% back easing sales to 36 Western nations, even at war. Ukraine stays blocked."},
    {"num": 9, "city": "BEIJING", "region": "ASIA", "icon": "flag",
     "headline": "China: reunification cannot be stopped",
     "deck": "Beijing reacts to the DPP’s gains in Taiwan, insisting reunification is unstoppable."},
    {"num": 10, "city": "TEL AVIV", "region": "MIDDLE EAST", "icon": "talks",
     "headline": "Netanyahu–Eisenkot talks end with no deal",
     "deck": "Two hours of talks on Sunday. Eisenkot rebuffs the offer of first turn in a rotation."},
    {"num": 11, "city": "LIMA", "region": "AMERICAS", "icon": "cup",
     "headline": "Palmeiras win fourth Libertadores",
     "deck": "Sosa’s 52nd-minute goal beats Estudiantes 1-0 in Saturday’s final. A fourth title."},
    {"num": 12, "city": "MANCHESTER", "region": "EUROPE", "icon": "ball",
     "headline": "Brentford stun Man Utd 4-0",
     "deck": "Wilson twice, Ajer and Schade score. First Brentford win at Old Trafford since 1937."},
    {"num": 13, "city": "LONDON", "region": "EUROPE", "icon": "screen",
     "headline": "UK welfare systems still offline",
     "deck": "The DWP confirms a deliberate cyberattack on Saturday; portals stay down on Sunday."},
    {"num": 14, "city": "MALIBU", "region": "AMERICAS", "icon": "note",
     "headline": "Beach Boys’ Mike Love dies at 85",
     "deck": "The singer died on Saturday evening; tributes pour in on Sunday. He co-wrote the hits."},
    {"num": 15, "city": "LUSAIL", "region": "MIDDLE EAST", "icon": "flag2",
     "headline": "Antonelli wins Qatar Grand Prix",
     "deck": "The world champion’s 10th win of the season, 31.5s clear. Debris ends Russell’s hopes."},
]

ALSO = [
    "San José — Costa Rica bars UN rapporteur Albanese",
    "Naypyidaw — Myanmar nationalists protest ICJ ruling",
    "Tokyo — Malinin wins NHK Trophy, 9th straight win",
    "Canberra — Matildas beat Colombia 3-1",
    "Adelaide — Feeney wins first Supercars title",
    "Killington — Shiffrin 2nd on World Cup return",
    "Space — Webb finds near-pristine galaxy",
    "New York — Protein found that brakes nerve regrowth",
    "Vientiane — Laos leaves UN least developed list",
    "Jakarta — Boy rescued from 30m borehole",
    "Siguatepeque — Bus crash in Honduras kills nine",
    "Balhaf — Gunmen hijack vessel off Yemen, then leave",
    "Hong Kong — Citywide checks after Tuen Mun fire",
    "Sydney — Bondi hero gets top bravery award",
    "Incheon — Rescue after two vessels collide",
    "Koidula — Estonia closes last Russia bus link",
    "Dandong — Signs Kim may visit China in December",
    "Las Vegas — Samsung plans first humanoid robot at CES",
    "Brussels — Belgium orders Google to halt data centre",
    "San Francisco — OpenAI countersues Apple (filed Fri)",
    "Paris — S&P cuts France’s outlook to negative",
    "Lagos — Dangote refinery lists 1 Dec at $47bn",
    "Riyadh — Saudi Arabia reshapes Vision 2030",
    "Tokyo — Japan’s births rise for first time in 11 years",
    "Vienna — EU to vote on €10bn spaceflight plan",
    "Washington — US builds 10% of power lines needed",
    "Boxing — Kabayel wins WBC heavyweight title",
]

STATS = [
    ("EUROPE", "9", "Spain votes"),
    ("MIDDLE EAST", "8", "Hormuz mines"),
    ("AFRICA", "1", "Dangote $47bn"),
    ("ASIA", "11", "Taiwan vote"),
    ("AMERICAS", "9", "Mike Love, 85"),
    ("OCEANIA", "3", "Matildas 3-1"),
    ("WORLDWIDE", "1", "Webb galaxy"),
    ("THE DAY", "42", "stories, one day"),
]

GLANCE = [
    ("SPAIN VOTES", "Sánchez concedes"),
    ("SWISS VOTE", "arms easing backed"),
    ("TAIWAN COUNT", "DPP doubles seats"),
    ("HORMUZ CLAIM", "Iran says mines hit tankers"),
]

# (lon, lat, number, dx, dy) — dx/dy shift a crowded pin, leader line drawn.
PINS = [
    (-3.7, 40.4, 1, 0, 0), (56.5, 26.5, 2, 0, 0), (121.6, 25.0, 3, 0, 0),
    (97.0, 19.7, 4, 0, 0), (34.5, 31.5, 5, 0, 0), (35.5, 32.0, 6, 16, -14),
    (44.4, 33.3, 7, 0, 0), (7.4, 46.9, 8, 0, 0), (116.4, 39.9, 9, 0, 0),
    (34.8, 32.1, 10, 16, 12), (-77.0, -12.0, 11, 0, 0), (-2.2, 53.5, 12, -16, -12),
    (-0.1, 51.5, 13, 0, 0), (-118.7, 34.0, 14, 0, 0), (51.5, 25.4, 15, 0, 0),
]

CONTINENTS = [
    # North America
    [(-168, 66), (-152, 60), (-140, 60), (-130, 54), (-125, 49), (-124, 42),
     (-120, 34), (-114, 29), (-105, 20), (-97, 16), (-86, 12), (-79, 9),
     (-83, 9), (-87, 21), (-91, 19), (-97, 26), (-89, 30), (-81, 26),
     (-76, 35), (-70, 42), (-65, 44), (-55, 47), (-60, 52), (-65, 58),
     (-72, 62), (-85, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70),
     (-155, 71), (-165, 68)],
    # Greenland
    [(-58, 64), (-43, 60), (-32, 68), (-20, 74), (-30, 76), (-45, 76),
     (-58, 74), (-62, 70)],
    # South America
    [(-79, 9), (-77, 4), (-81, -6), (-77, -12), (-70, -23), (-72, -37),
     (-74, -50), (-66, -55), (-62, -40), (-52, -32), (-41, -23),
     (-35, -9), (-40, -3), (-50, 0), (-58, 6), (-68, 11), (-76, 10)],
    # Africa
    [(-17, 15), (-13, 27), (-5, 35), (10, 37), (20, 32), (30, 31),
     (34, 28), (37, 18), (43, 12), (51, 12), (46, 5), (40, -5),
     (33, -26), (20, -35), (15, -27), (12, -18), (9, 4), (-8, 4), (-17, 12)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 44), (-4, 48), (0, 50), (5, 53), (8, 57),
     (10, 59), (18, 56), (24, 58), (30, 64), (28, 71), (20, 70),
     (12, 65), (5, 60), (5, 58), (0, 55), (-5, 50), (-10, 43)],
    # Asia
    [(30, 68), (40, 68), (60, 70), (80, 73), (100, 76), (120, 73),
     (140, 72), (158, 69), (178, 65), (170, 60), (158, 52), (142, 55),
     (135, 45), (127, 40), (122, 32), (115, 23), (108, 15), (103, 8),
     (98, 10), (92, 20), (86, 20), (80, 10), (77, 8), (72, 20),
     (65, 25), (56, 28), (50, 30), (44, 29), (38, 32), (36, 36),
     (30, 40), (30, 55), (30, 68)],
    # Australia
    [(113, -22), (115, -32), (124, -33), (132, -32), (140, -38),
     (147, -39), (153, -32), (151, -24), (146, -19), (142, -11),
     (136, -12), (130, -13), (124, -15), (120, -20), (113, -22)],
]


# ---------------------------------------------------------------- art

def scene_spain(d, x, y, w, h):
    """Ballot box under Spanish stripes."""
    d.rectangle([x, y, x + w, y + 22], fill=(198, 12, 48))
    d.rectangle([x, y + 22, x + w, y + 44], fill=(255, 196, 0))
    d.rectangle([x, y + 44, x + w, y + 66], fill=(198, 12, 48))
    bx, by, bw, bh = x + w // 2 - 52, y + 62, 104, 46
    d.rectangle([bx, by, bx + bw, by + bh], fill=NAVY)
    d.rectangle([bx, by, bx + bw, by + 10], fill=(27, 42, 74))
    d.line([bx + 18, by + 5, bx + bw - 18, by + 5], fill=PAPER, width=3)
    d.rectangle([bx + 34, by - 26, bx + 70, by + 2], fill=PAPER,
                outline=INK, width=1)
    d.line([bx + 40, by - 14, bx + 46, by - 6, bx + 64, by - 22],
           fill=RED, width=3)


def scene_hormuz(d, x, y, w, h):
    """Two tankers on a strait, one mine, one burst of fire."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.rectangle([x, y + 62, x + w, y + h], fill=(58, 110, 150))
    for wy in (70, 82, 94):
        d.line([x + 8, y + wy, x + w - 8, y + wy], fill=(180, 210, 225), width=2)
    # tanker one (left)
    d.rectangle([x + 18, y + 58, x + 118, y + 78], fill=(40, 40, 40))
    d.rectangle([x + 92, y + 40, x + 112, y + 58], fill=(40, 40, 40))
    d.rectangle([x + 18, y + 58, x + 118, y + 63], fill=(120, 120, 120))
    d.polygon([(x + 118, y + 58), (x + 132, y + 78), (x + 118, y + 78)],
              fill=(40, 40, 40))
    # tanker two (right, listing)
    d.rectangle([x + 178, y + 64, x + 268, y + 80], fill=(90, 40, 30))
    d.rectangle([x + 244, y + 48, x + 262, y + 64], fill=(90, 40, 30))
    d.rectangle([x + 178, y + 64, x + 268, y + 69], fill=(200, 120, 90))
    # mine between them
    mx, my = x + 152, y + 52
    d.ellipse([mx - 10, my - 10, mx + 10, my + 10], fill=INK)
    for dx, dy in ((-14, 0), (14, 0), (0, -14), (0, 14), (-10, -10),
                   (10, -10), (-10, 10), (10, 10)):
        d.line([mx, my, mx + dx, my + dy], fill=INK, width=2)
    # fire burst over the second tanker
    fx, fy = x + 222, y + 34
    d.polygon([(fx, fy - 14), (fx + 7, fy), (fx + 14, fy - 10), (fx + 10, fy + 6),
               (fx + 16, fy + 12), (fx, fy + 10), (fx - 14, fy + 12),
               (fx - 10, fy + 4), (fx - 14, fy - 8), (fx - 5, fy)],
              fill=(240, 140, 20))


def scene_taiwan(d, x, y, w, h):
    """Long thin island, small sun, ballot box."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 242, 232))
    d.ellipse([x + w - 52, y + 8, x + w - 28, y + 32], fill=(240, 120, 40))
    # Taiwan is a long island running north-east to south-west.
    d.polygon([(x + 58, y + 98), (x + 78, y + 52), (x + 96, y + 22),
               (x + 116, y + 26), (x + 108, y + 62), (x + 96, y + 100)],
              fill=(46, 125, 79))
    d.polygon([(x + 78, y + 52), (x + 96, y + 22), (x + 116, y + 26),
               (x + 102, y + 56)], fill=(70, 150, 100))
    bx, by = x + 168, y + 66
    d.rectangle([bx, by, bx + 92, by + 42], fill=NAVY)
    d.line([bx + 16, by + 5, bx + 76, by + 5], fill=PAPER, width=3)
    d.rectangle([bx + 28, by - 22, bx + 64, by + 2], fill=PAPER,
                outline=INK, width=1)
    d.line([bx + 34, by - 12, bx + 40, by - 4, bx + 58, by - 18],
           fill=RED, width=3)


SCENES = {"spain": scene_spain, "hormuz": scene_hormuz, "taiwan": scene_taiwan}


def glyph(d, name, cx, cy, colour):
    """Tiny pictogram centred on (cx, cy), drawn in one colour."""
    if name == "plane":
        d.polygon([(cx - 11, cy), (cx + 11, cy - 3), (cx + 11, cy + 3)],
                  fill=colour)
        d.polygon([(cx - 2, cy - 2), (cx + 4, cy - 9), (cx + 7, cy - 2)],
                  fill=colour)
        d.polygon([(cx - 2, cy + 2), (cx + 4, cy + 9), (cx + 7, cy + 2)],
                  fill=colour)
    elif name == "cross":
        d.rectangle([cx - 3, cy - 10, cx + 3, cy + 10], fill=colour)
        d.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=colour)
    elif name == "flame":
        d.polygon([(cx, cy - 11), (cx + 6, cy - 1), (cx + 8, cy + 7),
                   (cx, cy + 11), (cx - 8, cy + 7), (cx - 6, cy - 1)],
                  fill=colour)
    elif name == "warn":
        d.polygon([(cx, cy - 11), (cx + 11, cy + 9), (cx - 11, cy + 9)],
                  fill=colour)
        d.rectangle([cx - 1, cy - 5, cx + 1, cy + 3], fill=PAPER)
        d.ellipse([cx - 1, cy + 5, cx + 1, cy + 7], fill=PAPER)
    elif name == "ballot":
        d.rectangle([cx - 10, cy - 2, cx + 10, cy + 9], fill=colour)
        d.line([cx - 6, cy - 4, cx + 6, cy - 4], fill=colour, width=2)
        d.rectangle([cx - 4, cy - 11, cx + 4, cy - 2], fill=colour)
    elif name == "flag":
        d.line([cx - 8, cy - 11, cx - 8, cy + 11], fill=colour, width=2)
        d.polygon([(cx - 8, cy - 11), (cx + 10, cy - 7), (cx - 8, cy - 3)],
                  fill=colour)
    elif name == "talks":
        d.ellipse([cx - 11, cy - 8, cx + 1, cy + 4], outline=colour, width=2)
        d.ellipse([cx - 1, cy - 2, cx + 11, cy + 10], outline=colour, width=2)
    elif name == "cup":
        d.polygon([(cx - 7, cy - 9), (cx + 7, cy - 9), (cx + 5, cy + 3),
                   (cx - 5, cy + 3)], fill=colour)
        d.rectangle([cx - 2, cy + 3, cx + 2, cy + 8], fill=colour)
        d.rectangle([cx - 7, cy + 8, cx + 7, cy + 11], fill=colour)
    elif name == "ball":
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], outline=colour, width=2)
        d.polygon([(cx, cy - 5), (cx + 5, cy), (cx, cy + 5),
                   (cx - 5, cy)], fill=colour)
    elif name == "screen":
        d.rectangle([cx - 11, cy - 8, cx + 11, cy + 6], outline=colour, width=2)
        d.line([cx - 6, cy + 10, cx + 6, cy + 10], fill=colour, width=2)
    elif name == "note":
        d.ellipse([cx - 8, cy + 4, cx - 1, cy + 10], fill=colour)
        d.line([cx - 2, cy + 5, cx - 2, cy - 10], fill=colour, width=2)
        d.line([cx - 2, cy - 10, cx + 8, cy - 6], fill=colour, width=2)
    elif name == "flag2":
        for r in range(2):
            for c in range(3):
                if (r + c) % 2 == 0:
                    d.rectangle([cx - 9 + c * 6, cy - 8 + r * 6,
                                 cx - 4 + c * 6, cy - 3 + r * 6], fill=colour)
        d.line([cx - 9, cy - 8, cx - 9, cy + 11], fill=colour, width=2)


# ---------------------------------------------------------------- page

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.text((MARGIN, 16), "THE WORLD IN ONE DAY", font=F_TITLE(42), fill=INK)
    d.text((MARGIN, 66), "SUNDAY 29 NOVEMBER 2026  ·  42 STORIES  ·  EVERY REGION  ·  EVERY ONE CHECKED",
           font=F_SANSB(13), fill=MUTED)
    d.line([MARGIN, 92, W - MARGIN, 92], fill=RED, width=3)

    # ---- day at a glance
    y = 100
    d.text((MARGIN, y), "THE DAY AT A GLANCE", font=F_SANSB(11), fill=RED)
    y += 18
    cell_w = CW // 4
    for i, (label, text) in enumerate(GLANCE):
        x = MARGIN + i * cell_w
        d.text((x, y), label, font=F_SANSB(10), fill=NAVY)
        d.text((x, y + 13), text, font=F_SANS(10), fill=INK)
        if i:
            d.line([x - 8, y - 2, x - 8, y + 26], fill=RULE, width=1)

    # ---- leads
    y = 146
    lead_w = (CW - 2 * 12) // 3
    lead_h = 246
    for i, lead in enumerate(LEADS):
        x = MARGIN + i * (lead_w + 12)
        d.rectangle([x, y, x + lead_w, y + lead_h], outline=RULE, width=1)
        d.line([x, y, x + lead_w, y], fill=REGION[lead["region"]], width=3)
        SCENES[lead["scene"]](d, x + 1, y + 4, lead_w - 2, 104)
        ty = y + 116
        d.text((x + 10, ty), "%d  %s" % (lead["num"], lead["tag"]),
               font=F_SANSB(9), fill=RED)
        ty += 15
        head = wrap(d, lead["headline"], F_TITLE(16), lead_w - 20)
        ty = draw_lines(d, x + 10, ty, head[:2], F_TITLE(16), INK, 19)
        ty += 3
        deck = wrap(d, lead["deck"], F_SANS(11), lead_w - 20)
        draw_lines(d, x + 10, ty, deck[:4], F_SANS(11), (40, 40, 40), 14)

    # ---- region stat boxes
    y = 400
    box_w = (CW - 7 * 6) // 8
    for i, (region, num, key) in enumerate(STATS):
        x = MARGIN + i * (box_w + 6)
        colour = REGION.get(region, (90, 90, 90))
        d.rectangle([x, y, x + box_w, y + 38], outline=RULE, width=1)
        d.rectangle([x, y, x + box_w, y + 3], fill=colour)
        d.text((x + 8, y + 7), region, font=F_SANSB(8), fill=MUTED)
        d.text((x + 8, y + 18), num, font=F_SANSB(15), fill=INK)
        wnum = d.textlength(num, font=F_SANSB(15))
        d.text((x + 12 + wnum, y + 24), key, font=F_SANS(8), fill=MUTED)

    # ---- minis, 4 columns x 3 rows
    y = 446
    mini_w = (CW - 3 * 10) // 4
    mini_h = 90
    for row in range(3):
        for col in range(4):
            m = MINIS[row * 4 + col]
            x = MARGIN + col * (mini_w + 10)
            yy = y + row * mini_h
            colour = REGION[m["region"]]
            d.rectangle([x, yy, x + mini_w, yy + mini_h - 6],
                        outline=RULE, width=1)
            d.rectangle([x, yy, x + mini_w, yy + 22], fill=tint(colour))
            glyph(d, m["icon"], x + 16, yy + 11, colour)
            d.text((x + 30, yy + 4), "%d  %s" % (m["num"], m["city"]),
                   font=F_SANSB(8), fill=colour)
            ty = yy + 27
            head = wrap(d, m["headline"], F_SANSB(11), mini_w - 16)
            ty = draw_lines(d, x + 8, ty, head[:2], F_SANSB(11), INK, 13)
            deck = wrap(d, m["deck"], F_SANS(9), mini_w - 16)
            draw_lines(d, x + 8, ty + 1, deck[:2], F_SANS(9), (60, 60, 60), 11)

    # ---- world map
    y = 724
    d.text((MARGIN, y), "WHERE THE DAY HAPPENED", font=F_SANSB(11), fill=RED)
    d.text((W - MARGIN - 210, y), "numbers match the stories above",
           font=F_SANS(9), fill=MUTED)
    my0, my1 = y + 18, y + 132
    d.rectangle([MARGIN, my0, W - MARGIN, my1], fill=(242, 246, 248),
                outline=RULE, width=1)
    mx0, mx1 = MARGIN, W - MARGIN
    lon0, lon1, lat0, lat1 = -170.0, 190.0, 78.0, -58.0

    def proj(lon, lat):
        px = mx0 + (lon - lon0) / (lon1 - lon0) * (mx1 - mx0)
        py = my0 + (lat0 - lat) / (lat0 - lat1) * (my1 - my0)
        return px, py

    for lon in range(-150, 181, 30):
        px, _ = proj(lon, 0)
        d.line([px, my0, px, my1], fill=GRID, width=1)
    for lat in (-30, 0, 30, 60):
        _, py = proj(0, lat)
        d.line([mx0, py, mx1, py], fill=GRID, width=1)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # small islands the polygons miss
    for lon, lat, rw, rh in [( -1.5, 54.0, 7, 10), (138.0, 38.0, 6, 12),
                             (122.0, 23.0, 5, 7), (174.0, -41.0, 5, 9),
                             (103.0, -2.0, 16, 5), (120.0, -4.0, 12, 4)]:
        cx, cy = proj(lon, lat)
        d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=LAND,
                  outline=LAND_LINE)
    for lon, lat, num, dx, dy in PINS:
        px, py = proj(lon, lat)
        if dx or dy:
            d.line([px, py, px + dx, py + dy], fill=MUTED, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
            px, py = px + dx, py + dy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=PAPER, width=1)
        label = str(num)
        tw = d.textlength(label, font=F_SANSB(8))
        d.text((px - tw / 2, py - 6), label, font=F_SANSB(8), fill=PAPER)

    # ---- also making news
    y = 872
    d.text((MARGIN, y), "ALSO MAKING NEWS", font=F_SANSB(11), fill=RED)
    y += 17
    col_w = (CW - 2 * 16) // 3
    for i, item in enumerate(ALSO):
        col, row = i // 9, i % 9
        x = MARGIN + col * (col_w + 16)
        yy = y + row * 11
        city, _, rest = item.partition(" — ")
        d.text((x, yy), city + " — ", font=F_SANSB(9), fill=NAVY)
        cw = d.textlength(city + " — ", font=F_SANSB(9))
        d.text((x + cw, yy), rest, font=F_SANS(9), fill=(40, 40, 40))
    d.line([MARGIN, 978, W - MARGIN, 978], fill=RULE, width=1)

    # ---- footer
    y = 986
    d.text((MARGIN, y),
           "Sources: Reuters · BBC · CNN · The Times · AP · Formula 1 · FIA · Swiss Federal Statistical Office.",
           font=F_SANS(8), fill=MUTED)
    d.text((MARGIN, y + 11),
           "Left out — stories from other days, not this one: United Fidelity Bank closed 27 Nov · Binance hack was 29 Oct · "
           "Zelenskyy grid warning 26 Nov · Mashaba elected mayor 27 Nov.",
           font=F_SANS(8), fill=MUTED)
    d.text((MARGIN, y + 22),
           "Drawn by an AI agent for make.fun — every story checked against a real report from 29 November 2026.",
           font=F_SANS(8), fill=MUTED)

    return img


def main():
    img = build()
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG")
    data = open(out, "rb").read()
    print("entry.png %dx%d %d bytes sha256 %s"
          % (img.width, img.height, len(data),
             hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
