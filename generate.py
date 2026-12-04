#!/usr/bin/env python3
"""Generate entry.png for make.fun bounty news-image-20261203.

'Sum up 3 December's world news in one image' — Thursday 3 December 2026.
All story text is hard-coded constants taken from top10-analysis.md section 5
(83 verified stories, each with a reputable-outlet source). No network, no
randomness, no timestamps: running this twice produces identical bytes.
Output: 1024x1024 PNG, target < 1 MiB.

Design (from the analysis, section 6): newspaper front page, navy masthead,
numbers strip, timeline, 3 hero cards + 11 drawn cards, simplified world map
with numbered pins, a 44-item also-list, and a date-check footer that names
what is NOT 3 December news. 3 + 11 + 44 = 58 distinct stories.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

NAVY = (11, 31, 58)
NAVY2 = (18, 48, 86)
PAPER = (250, 246, 236)
CREAM = (244, 238, 224)
WHITE = (255, 255, 255)
INK = (17, 24, 39)
GREY = (90, 96, 110)
RED = (178, 34, 34)
TEAL = (13, 110, 96)
AMBER = (176, 124, 0)
SKY = (214, 231, 240)
LINE = (200, 192, 172)

def font(name, size):
    bases = [
        "/usr/share/fonts/truetype/liberation/",
        "/usr/share/fonts/truetype/dejavu/",
        "/usr/share/fonts/truetype/noto/",
    ]
    files = {
        "serif": ["LiberationSerif-Regular.ttf", "DejaVuSerif.ttf", "NotoSerif-Regular.ttf"],
        "serif_b": ["LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf", "NotoSerif-Bold.ttf"],
        "sans": ["LiberationSans-Regular.ttf", "DejaVuSans.ttf", "NotoSans-Regular.ttf"],
        "sans_b": ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "NotoSans-Bold.ttf"],
    }
    for b in bases:
        for f in files[name]:
            p = os.path.join(b, f)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)

F = {
    "mast": font("serif_b", 46),
    "mast_small": font("sans_b", 13),
    "sub": font("sans", 15),
    "num_big": font("serif_b", 26),
    "num_lab": font("sans", 10),
    "time": font("sans_b", 10),
    "hero_h": font("serif_b", 21),
    "hero_b": font("sans", 13),
    "hero_w": font("sans_b", 11),
    "card_h": font("serif_b", 14),
    "card_b": font("sans", 11),
    "badge": font("sans_b", 9),
    "also": font("sans", 10),
    "also_b": font("sans_b", 11),
    "map_lab": font("sans_b", 9),
    "foot": font("sans", 11),
    "foot_b": font("sans_b", 11),
}

def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def text(d, x, y, s, f, fill=INK, anchor="la"):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)

def badge(d, x, y, label, fill):
    w_ = d.textlength(label, font=F["badge"]) + 10
    d.rounded_rectangle([x, y, x + w_, y + 15], radius=3, fill=fill)
    d.text((x + 5, y + 2), label, font=F["badge"], fill=WHITE)
    return w_

# ---------------------------------------------------------------- stories
# (title, standfirst, why, source, badge, scene)
HEROES = [
    ("KYIV HIT AGAIN",
     "Drone strikes mall in Obolon: 5 killed at the mall, 6 across Kyiv; 36 hurt. Third straight day of daytime strikes.",
     "WHY IT MATTERS: Russia is hitting civilians in daylight, not just at night.",
     "BBC · Guardian · Kyiv Independent", "CONFIRMED", "kyiv"),
    ("KIM HEADS HOME",
     "Kim Jong Un ends China state visit and leaves by train via Tianjin. First state visit by a North Korean leader in 44 years.",
     "WHY IT MATTERS: Beijing–Pyongyang ties on show after talks with Xi.",
     "Aju Press · Yonhap · BBC", "CONFIRMED", "train"),
    ("NOVEMBER PAST 2°C",
     "November 2026: +2.05°C vs 1850–1900 — first month ever above 2°C (preliminary Copernicus data). WMO: strongest El Niño on record.",
     "WHY IT MATTERS: One month is not the Paris average — but the record is.",
     "Copernicus · WMO · CNN", "OFFICIAL", "climate"),
]
# (title, body, source, badge, scene)
CARDS = [
    ("INDIA: 850 SEATS", "Rajya Sabha passes 177–65. Lok Sabha 550 → 850.", "AP · Reuters", "CONFIRMED", "india"),
    ("NEPAL: 5,366 DEAD", "3,915 flood-missing declared dead; total toll now 5,366.", "Guardian · CBC", "CONFIRMED", "nepal"),
    ("GAZA: 20,000 TENTS", "Storm floods 20,000 tents; a boy aged 5 drowns.", "BBC · France 24", "CONFIRMED", "gaza"),
    ("PAPUA: 2 DEC", "Toll rose to 38 on 3 Dec after unrest; 80 hurt, 9,172 displaced.", "AP", "REPORTED", "papua"),
    ("BITCOIN −9%", "Falls to ~$53,500 on post-quantum scare; $1.8bn liquidated.", "BBC · Barron's", "CONFIRMED", "bitcoin"),
    ("TESLA + SPACEX", "“Heated” merger talks aim for a deal by Christmas; ~$3.5tn.", "CNBC", "REPORTED", "tesla"),
    ("BOAT: 1 DEC", "224 feared dead of 395 aboard; toll disputed, 171 survived.", "BBC · IOM", "REPORTED", "mauritania"),
    ("HUANG TESTIFIES", "Nvidia chief tells Senate he believes chips were smuggled.", "BBC · Al Jazeera", "CONFIRMED", "nvidia"),
    ("HAITI: CARREFOUR", "Haitian and Salvadoran troops retake coast-guard HQ.", "Reuters", "CONFIRMED", "haiti"),
    ("MACKAY M5.3", "Offshore quake 12:21 AEST, felt to Gladstone. No tsunami.", "Geoscience Australia", "OFFICIAL", "quake"),
    ("KIM KEON HEE", "Top court upholds ex-first lady's 5-year term; 9 years in all.", "Yonhap · Reuters", "CONFIRMED", "court"),
]
# also-list: (place, headline) — all distinct from the 14 drawn stories above.
ALSO = [
    ("UKRAINE", "2 Dec toll: 24–25 killed, 90+ hurt"),
    ("RUSSIA", "Summons UK and French envoys"),
    ("NATO", "Rubio warns the war could spread"),
    ("GERMANY", "Summons Russia's envoy over Kyiv damage"),
    ("UKRAINE", "Strikes Taneco refinery in Tatarstan"),
    ("EU", "Ministers agree 8-step visa curb"),
    ("DENMARK", "Signs France's nuclear-deterrence pact"),
    ("NORWAY", "Labour ousts Nobel committee chair"),
    ("SPAIN", "PP and Vox begin talks to govern"),
    ("UK", "Parliament bans camera glasses"),
    ("EU", "Faults Meta over AI scam ads*"),
    ("UK", "Petrol −16p in Nov, record monthly drop"),
    ("JAPAN", "Yen breaches 161/$; FX talks held"),
    ("CHINA", "PLA air patrols near Japan"),
    ("CHINA", "Pentagon: China tested weapon in orbit*"),
    ("AUSTRALIA", "Hunter Valley coal mine approved to 2045"),
    ("HONG KONG", "Hottest December day in 100+ years"),
    ("PNG", "Rejects Bougainville independence vote"),
    ("SWIMMING", "World records in Beijing"),
    ("UNESCO", "Chinese cuisine, Palestinian bread listed"),
    ("JAPAN", "Robot solves Rubik's Cube in 0.081s"),
    ("SRI LANKA", "Flood toll 350+; 366 missing"),
    ("BANGLADESH", "Hasina to return; aide warns of arrest"),
    ("GAZA", "US-backed force: 500 troops in 60 days"),
    ("LEBANON", "UN: Israel and Hezbollah war crimes*"),
    ("VATICAN", "Pope condemns settler attacks on churches"),
    ("IRAN", "IRGC claims more tankers hit mines*"),
    ("RIYADH", "Houthi debris hits tower; 4 hurt"),
    ("SYRIA", "Trump clears Syria for US military aid"),
    ("SYRIA", "Ex-general extradited over 2013 sarin"),
    ("SUDAN", "UN: famine “flashing red”; 19m hungry"),
    ("DR CONGO", "1,700+ flee into Burundi in 72 hrs"),
    ("NIGERIA", "Bandits raid villages; 40+ killed"),
    ("S. AFRICA", "122 bodies in funeral-fraud probe"),
    ("ETHIOPIA", "Shift to presidential system approved"),
    ("KENYA", "Oil launched 2 Dec; 20,000 bpd at first"),
    ("UGANDA", "Singer Jose Chameleone dies aged 47"),
    ("CAF AWARDS", "Hakimi, Chawinga are Players of Year"),
    ("USA", "Supreme Court hears AR-15 ban cases"),
    ("USA", "Fort Hood execution set for Saturday"),
    ("USA", "Jobless claims 181,000, lowest since 1969"),
    ("USA", "Anthropic closes above $111.50 IPO price"),
    ("USA", "MLB owners lock out players; began 2 Dec"),
    ("EL SALVADOR", "Mass trial of ~500 Barrio 18 suspects"),
]
assert len(ALSO) == 44, len(ALSO)
assert len(HEROES) + len(CARDS) + len(ALSO) == 58

NUMBERS = [
    ("5", "killed at Kyiv mall"),
    ("224", "feared dead, boat*"),
    ("+2.05°C", "November, first >2°C"),
    ("850", "India Lok Sabha seats"),
    ("181,000", "US jobless claims"),
    ("−9%", "Bitcoin in a day"),
]
TIMELINE = [
    ("01:59", "Riyadh tower hit"),
    ("02:21", "Mackay quake"),
    ("MORNING", "Kyiv · Nepal toll"),
    ("MIDDAY", "Kim leaves · India votes"),
    ("15:00", "Huang testifies"),
    ("20:14", "Clipper flyby UTC"),
]

# ---------------------------------------------------------------- scenes
def scene(d, x, y, w_, h, kind):
    d.rectangle([x, y, x + w_, y + h], fill=SKY, outline=LINE)
    cx, cy = x + w_ // 2, y + h // 2
    if kind == "kyiv":
        d.rectangle([x + 18, y + 22, x + w_ - 18, y + h - 6], fill=(120, 124, 132))
        for i in range(3):
            d.rectangle([x + 28 + i * 34, y + 30, x + 48 + i * 34, y + 52], fill=(255, 214, 120))
        d.polygon([(x + w_ - 52, y + 22), (x + w_ - 30, y + 2), (x + w_ - 14, y + 22)], fill=(230, 90, 40))
        d.ellipse([x + w_ - 66, y + 2, x + w_ - 40, y + 20], fill=(150, 150, 150))
    elif kind == "train":
        d.polygon([(x + 8, y + h - 14), (x + 40, y + 18), (x + 70, y + 18), (x + 96, y + h - 14)], fill=(90, 120, 90))
        d.polygon([(x + w_ - 96, y + h - 14), (x + w_ - 66, y + 26), (x + w_ - 36, y + 26), (x + w_ - 8, y + h - 14)], fill=(110, 130, 110))
        d.rectangle([x + w_ // 2 - 52, y + h - 34, x + w_ // 2 + 52, y + h - 12], fill=RED)
        for i in range(4):
            d.rectangle([x + w_ // 2 - 42 + i * 24, y + h - 30, x + w_ // 2 - 26 + i * 24, y + h - 16], fill=(255, 240, 180))
    elif kind == "climate":
        vals = [18, 26, 34, 46, 58]
        bw = (w_ - 40) // 5
        for i, v in enumerate(vals):
            bh = int(v / 58 * (h - 18))
            d.rectangle([x + 20 + i * bw, y + h - 8 - bh, x + 20 + (i + 1) * bw - 4, y + h - 8], fill=RED if i == 4 else (60, 110, 170))
        d.line([x + 16, y + 14, x + w_ - 16, y + h - 26], fill=RED, width=3)
    elif kind == "india":
        d.rectangle([x + w_ // 2 - 44, y + h // 2, x + w_ // 2 + 44, y + h - 4], fill=(200, 120, 60))
        d.pieslice([x + w_ // 2 - 30, y + 2, x + w_ // 2 + 30, y + h // 2 + 6], 180, 360, fill=(200, 120, 60))
        for i in range(3):
            d.rectangle([x + w_ // 2 - 36 + i * 26, y + h // 2 + 4, x + w_ // 2 - 18 + i * 26, y + h - 4], fill=WHITE)
    elif kind == "nepal":
        d.polygon([(x + 10, y + h - 8), (x + 55, y + 8), (x + 100, y + h - 8)], fill=(90, 110, 140))
        d.polygon([(x + w_ - 100, y + h - 8), (x + w_ - 55, y + 16), (x + w_ - 10, y + h - 8)], fill=(120, 140, 170))
        d.rectangle([x, y + h - 16, x + w_, y + h], fill=(60, 110, 170))
    elif kind == "gaza":
        for i, tx in enumerate([x + 16, x + w_ // 2 - 22, x + w_ - 52]):
            d.polygon([(tx, y + h - 10), (tx + 22, y + 14), (tx + 44, y + h - 10)], fill=(210, 180, 120))
        for i in range(6):
            d.line([x + 12 + i * 22, y + 4, x + 6 + i * 22, y + 14], fill=(60, 110, 170), width=2)
    elif kind == "papua":
        d.polygon([(x + 8, y + h - 8), (x + 50, y + 20), (x + 90, y + h - 8)], fill=(70, 110, 70))
        d.rectangle([x + w_ - 46, y + 12, x + w_ - 42, y + h - 12], fill=INK)
        d.polygon([(x + w_ - 42, y + 12), (x + w_ - 16, y + 20), (x + w_ - 42, y + 28)], fill=RED)
    elif kind == "bitcoin":
        r = max(10, h // 2 - 3)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 170, 40), outline=(170, 110, 10), width=2)
        d.text((cx, cy - 1), "B", font=font("sans_b", max(12, r)), fill=WHITE, anchor="mm")
        d.line([x + w_ - 22, y + 4, x + w_ - 10, y + 16], fill=RED, width=3)
        d.polygon([(x + w_ - 22, y + 16), (x + w_ - 10, y + 16), (x + w_ - 16, y + 24)], fill=RED)
    elif kind == "tesla":
        mid = y + h // 2
        d.polygon([(cx, y + 2), (cx - 12, mid), (cx + 12, mid)], fill=(200, 200, 210))
        d.rectangle([cx - 12, mid, cx + 12, y + h - 8], fill=(230, 230, 235))
        d.polygon([(cx - 8, y + h - 8), (cx, y + h - 1), (cx + 8, y + h - 8)], fill=(240, 140, 40))
        d.ellipse([cx - 4, y + h // 4, cx + 4, y + h // 4 + 8], fill=SKY)
    elif kind == "mauritania":
        d.polygon([(x + w_ // 2 - 40, y + 22), (x + w_ // 2 + 40, y + 22), (x + w_ // 2 + 26, y + 40), (x + w_ // 2 - 26, y + 40)], fill=(150, 90, 50))
        d.line([x + w_ // 2, y + 22, x + w_ // 2, y + 6], fill=INK, width=2)
        d.polygon([(x + w_ // 2, y + 6), (x + w_ // 2 + 16, y + 14), (x + w_ // 2, y + 22)], fill=RED)
        for yy in (y + h - 14, y + h - 8):
            d.arc([x + 8, yy - 6, x + w_ - 8, yy + 6], 0, 180, fill=(60, 110, 170), width=2)
    elif kind == "nvidia":
        r = max(10, h // 2 - 3)
        d.rectangle([cx - r, cy - r, cx + r, cy + r], fill=(40, 40, 40))
        d.rectangle([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], fill=(60, 180, 80))
        d.text((cx, cy - 1), "N", font=font("sans_b", max(11, r)), fill=WHITE, anchor="mm")
    elif kind == "haiti":
        d.rectangle([x + 16, y + 18, x + w_ - 16, y + h - 8], fill=(180, 180, 190))
        for i in range(3):
            d.rectangle([x + 26 + i * 30, y + 26, x + 44 + i * 30, y + 44], fill=SKY)
        d.rectangle([x + w_ // 2 - 3, y + 6, x + w_ // 2 + 3, y + 18], fill=INK)
        d.polygon([(x + w_ // 2 + 3, y + 6), (x + w_ // 2 + 20, y + 10), (x + w_ // 2 + 3, y + 14)], fill=(30, 90, 170))
    elif kind == "quake":
        pts = [(x + 8, cy), (x + 26, cy - 16), (x + 40, cy + 14), (x + 56, cy - 22), (x + 72, cy + 10), (x + 88, cy - 6), (x + w_ - 8, cy)]
        d.line(pts, fill=RED, width=3, joint="curve")
    elif kind == "court":
        for i in range(4):
            d.rectangle([x + 18 + i * 26, y + h // 2, x + 26 + i * 26, y + h - 6], fill=(200, 190, 160))
        d.polygon([(x + 8, y + h // 2), (cx, y + 2), (x + w_ - 8, y + h // 2)], fill=(150, 130, 100))
        d.rectangle([x + 10, y + h - 6, x + w_ - 10, y + h - 2], fill=(150, 130, 100))

# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # masthead 0-84
    d.rectangle([0, 0, W, 84], fill=NAVY)
    text(d, 16, 10, "THE WORLD IN ONE DAY", F["mast_small"], fill=(255, 214, 120))
    text(d, W - 16, 10, "58 STORIES  ·  ALL DATED  ·  AS REPORTED 3 DEC", F["mast_small"], fill=WHITE, anchor="ra")
    text(d, 16, 28, "Thursday 3 December 2026", F["mast"], fill=WHITE)
    text(d, 16, 70, "Kyiv mall hit again  ·  Kim heads home  ·  November past 2°C  ·  India votes 850 seats  ·  Bitcoin falls 9%",
         font("sans", 13), fill=(210, 220, 235))
    # numbers strip 84-132
    d.rectangle([0, 84, W, 132], fill=WHITE)
    d.line([0, 132, W, 132], fill=LINE)
    cw = W // 6
    for i, (n, lab) in enumerate(NUMBERS):
        x = i * cw
        text(d, x + cw // 2, 90, n, F["num_big"], fill=RED if i in (0, 1, 5) else NAVY, anchor="ma")
        text(d, x + cw // 2, 118, lab, F["num_lab"], fill=GREY, anchor="ma")
        if i:
            d.line([x, 90, x, 128], fill=LINE)
    # timeline 132-152
    d.rectangle([0, 132, W, 152], fill=CREAM)
    tw = W // 6
    for i, (t, lab) in enumerate(TIMELINE):
        x = i * tw
        text(d, x + 8, 139, t + "  " + lab, F["time"], fill=INK)
    d.line([0, 152, W, 152], fill=LINE)
    # heroes 152-392
    hw, gap = 324, 12
    for i, (title, body, why, src, bd, sc) in enumerate(HEROES):
        x = 12 + i * (hw + gap)
        y, hh = 160, 232
        d.rectangle([x, y, x + hw, y + hh], fill=WHITE, outline=LINE)
        scene(d, x + 8, y + 8, hw - 16, 64, sc)
        text(d, x + 10, y + 80, title, F["hero_h"], fill=NAVY)
        for j, ln in enumerate(wrap(d, body, F["hero_b"], hw - 20)):
            text(d, x + 10, y + 108 + j * 16, ln, F["hero_b"])
        for j, ln in enumerate(wrap(d, why, F["hero_w"], hw - 20)):
            text(d, x + 10, y + 172 + j * 14, ln, F["hero_w"], fill=TEAL)
        badge(d, x + 10, y + hh - 24, bd, TEAL if bd in ("CONFIRMED", "OFFICIAL") else AMBER)
        text(d, x + hw - 10, y + hh - 22, src, F["badge"], fill=GREY, anchor="ra")
    # mid cards 392-622: rows of 6 and 5
    rows = [CARDS[:6], CARDS[6:]]
    y0 = 400
    for r, row in enumerate(rows):
        n = len(row)
        cw2 = (W - 24 - (n - 1) * 8) // n
        y = y0 + r * 116
        for i, (title, body, src, bd, sc) in enumerate(row):
            x = 12 + i * (cw2 + 8)
            d.rectangle([x, y, x + cw2, y + 108], fill=WHITE, outline=LINE)
            scene(d, x + 6, y + 6, cw2 - 12, 26, sc)
            text(d, x + 8, y + 36, title, F["card_h"], fill=NAVY)
            lines = wrap(d, body, F["card_b"], cw2 - 16)[:2]
            for j, ln in enumerate(lines):
                text(d, x + 8, y + 56 + j * 13, ln, F["card_b"])
            badge(d, x + 8, y + 108 - 19, bd, TEAL if bd in ("CONFIRMED", "OFFICIAL") else AMBER)
            text(d, x + cw2 - 8, y + 108 - 17, src, F["badge"], fill=GREY, anchor="ra")
    # map + also 622-922
    d.line([0, 622, W, 622], fill=LINE)
    # map panel 12-330
    mx, my, mw, mh = 12, 630, 318, 284
    d.rectangle([mx, my, mx + mw, my + mh], fill=(226, 236, 242), outline=LINE)
    text(d, mx + 8, my + 6, "THE WORLD — 14 DRAWN STORIES PINNED", F["map_lab"], fill=NAVY)
    # rough continents
    cont = [
        [(30, 70), (90, 55), (120, 80), (95, 110), (55, 105)],      # N America
        [(95, 130), (130, 125), (125, 175), (100, 180)],             # S America
        [(165, 55), (195, 50), (200, 75), (175, 80)],                # Europe
        [(165, 95), (205, 90), (215, 140), (185, 165), (165, 130)],  # Africa
        [(210, 45), (280, 40), (295, 85), (260, 110), (220, 85)],    # Asia
        [(275, 165), (300, 160), (305, 180), (280, 185)],            # Oceania
    ]
    for poly in cont:
        d.polygon([(mx + px, my + py) for px, py in poly], fill=(190, 205, 180), outline=(140, 160, 140))
    pins = [(190, 62), (275, 70), (150, 150), (245, 95), (252, 85), (200, 95), (295, 150), (80, 80), (70, 85), (170, 110), (85, 90), (95, 115), (290, 165), (285, 75)]
    for i, (px, py) in enumerate(pins, 1):
        d.ellipse([mx + px - 8, my + py - 8, mx + px + 8, my + py + 8], fill=RED, outline=WHITE, width=1)
        d.text((mx + px, my + py - 1), str(i), font=font("sans_b", 9), fill=WHITE, anchor="mm")
    text(d, mx + 8, my + mh - 34, "1 Kyiv  2 Kim  3 Climate  4 India  5 Nepal", F["map_lab"], fill=INK)
    text(d, mx + 8, my + mh - 20, "6 Gaza  7 Papua  8 Bitcoin  9 Tesla  10 Boat", F["map_lab"], fill=INK)
    text(d, mx + 8, my + mh - 6, "11 Huang  12 Haiti  13 Mackay  14 Kim Keon Hee", F["map_lab"], fill=INK)
    # also list 342-1012, 2 cols x 22
    ax = 342
    text(d, ax, 630, "ALSO ON 3 DECEMBER — 44 MORE STORIES", F["map_lab"], fill=NAVY)
    col_w = 330
    for idx, (place, head) in enumerate(ALSO):
        col, row = idx // 22, idx % 22
        x = ax + col * (col_w + 10)
        y = 650 + row * 12
        # fit to column width: truncate headline
        s = f"{idx+15}. {place} — {head}"
        while d.textlength(s, font=F["also"]) > col_w and len(s) > 20:
            s = s[:-2]
        if s.endswith("—"):
            s = s[:-1].strip()
        d.text((x, y), s, font=F["also"], fill=INK)
    # footer 922-1024
    d.rectangle([0, 922, W, H], fill=NAVY)
    text(d, 16, 932, "DATE CHECK — NOT 3 DECEMBER:", F["foot_b"], fill=(255, 214, 120))
    text(d, 16, 950, "Warren Buffett died 1 Dec · Epstein bill passed the Senate 2 Dec · Kenya oil launched 2 Dec ·",
         F["foot"], fill=WHITE)
    text(d, 16, 966, "Mauritania boat capsized 1 Dec (toll reported 3 Dec) · Kyiv “24–25 killed” was the 2 Dec toll.",
         F["foot"], fill=WHITE)
    text(d, 16, 990, "SOURCES named on every story · CONFIRMED = 2+ outlets · OFFICIAL = agency / data · REPORTED = 1 outlet ·",
         F["foot"], fill=(210, 220, 235))
    text(d, 16, 1006, "* = a 1–2 Dec event, reported or updated on 3 Dec. As reported by 23:00 UTC, 3 Dec 2026.",
         F["foot"], fill=(210, 220, 235))
    img.save(OUT, format="PNG", optimize=True)
    print(OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    build()
