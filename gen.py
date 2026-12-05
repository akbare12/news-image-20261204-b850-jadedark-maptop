#!/usr/bin/env python3
"""Render the b850 jadedark maptop news edition (1024x1024) with Pillow."""
from PIL import Image, ImageDraw, ImageFont
import os, textwrap

W = H = 1024
BG = (5, 34, 28)
PANEL = (11, 58, 47)
PANEL2 = (16, 74, 59)
MAPBG = (7, 46, 38)
LAND = (24, 102, 82)
LAND2 = (31, 122, 96)
CREAM = (244, 241, 222)
MINT = (127, 227, 192)
GOLD = (232, 199, 102)
CORAL = (255, 138, 101)
MUTED = (178, 205, 190)
LINE = (46, 130, 108)

FD = "/usr/share/fonts/truetype/dejavu/"
def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(FD + name, size)
    except Exception:
        return ImageFont.load_default()

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def wrap(text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def text_block(x, y, text, fnt, fill, width, leading=None, max_lines=9):
    leading = leading or int(fnt.size * 1.22)
    for ln in wrap(text, fnt, width)[:max_lines]:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y

def card(x, y, w, h, num, kicker, head, body, src, accent=GOLD, big=False, light=False):
    panel = (233, 226, 196) if light else PANEL
    head_c = (8, 44, 36) if light else CREAM
    body_c = (20, 58, 48) if light else (226, 238, 228)
    kick_c = (10, 92, 70) if light else MINT
    src_c = (122, 84, 10) if light else GOLD
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=panel, outline=LINE, width=2)
    d.rectangle([x, y, x + 6, y + h], fill=accent)
    # number badge
    r = 15 if big else 12
    d.ellipse([x + 12, y + 10, x + 12 + 2 * r, y + 10 + 2 * r], fill=accent)
    nf = font(17 if big else 14, True)
    tw = d.textlength(str(num), font=nf)
    d.text((x + 12 + r - tw / 2, y + 10 + r - nf.size / 2 - 1), str(num), font=nf, fill=(6, 32, 26))
    d.text((x + 16 + 2 * r, y + 12), kicker, font=font(13 if big else 11, True), fill=kick_c)
    hy = y + (44 if big else 34)
    hy = text_block(x + 14, hy, head, font(23 if big else 15, True), head_c, w - 26, leading=27 if big else 18, max_lines=2)
    by = text_block(x + 14, hy + 3, body, font(14 if big else 11), body_c, w - 26, leading=18 if big else 14, max_lines=4 if big else 3)
    d.text((x + 14, y + h - 20), src, font=font(11 if big else 10, True), fill=src_c)

# ---- Masthead ----
d.rectangle([0, 0, W, 62], fill=(233, 226, 196))
d.text((18, 8), "THE JADE LEDGER", font=font(30, True), fill=(6, 44, 36))
d.text((18, 42), "World news in one page", font=font(13, True), fill=(10, 92, 70))
date_s = "Friday 4 December 2026"
df = font(25, True)
d.text((W - 18 - d.textlength(date_s, font=df), 10), date_s, font=df, fill=(122, 84, 10))
sub = "31 stories  ·  13 pinned scenes  ·  map on top"
sf = font(13, True)
d.text((W - 18 - d.textlength(sub, font=sf), 42), sub, font=sf, fill=(20, 58, 48))

# ---- Map strip (top) ----
MY0, MY1 = 62, 238
d.rectangle([0, MY0, W, MY1], fill=MAPBG)
for gx in range(0, W + 1, 64):
    d.line([gx, MY0, gx, MY1], fill=(13, 66, 54), width=1)
for gy in range(MY0, MY1 + 1, 39):
    d.line([0, gy, W, gy], fill=(13, 66, 54), width=1)

def xy(lon, lat):
    return ((lon + 180) / 360 * W, MY0 + (78 - lat) / 138 * (MY1 - MY0))

# stylised continents (lon/lat polygons)
continents = [
    [(-168,66),(-140,70),(-125,72),(-110,68),(-95,70),(-85,66),(-80,62),(-78,58),(-85,55),(-92,50),(-95,49),(-89,48),(-84,46),(-76,44),(-70,42),(-74,39),(-76,35),(-80,32),(-81,26),(-84,30),(-89,30),(-94,29),(-97,26),(-97,22),(-94,18),(-90,21),(-87,21),(-88,16),(-83,9),(-79,9),(-83,15),(-90,14),(-95,16),(-105,20),(-110,24),(-114,29),(-117,33),(-122,37),(-124,46),(-130,55),(-150,60),(-165,60)],
    [(-79,9),(-72,12),(-64,10),(-52,5),(-44,-3),(-35,-8),(-39,-13),(-40,-22),(-48,-26),(-52,-33),(-58,-39),(-65,-41),(-65,-45),(-68,-50),(-68,-55),(-71,-54),(-74,-48),(-73,-40),(-72,-30),(-70,-20),(-70,-18),(-75,-15),(-80,-5),(-80,1)],
    [(-10,36),(-2,37),(3,42),(0,46),(-2,49),(0,51),(5,53),(8,55),(8,57),(12,56),(18,56),(21,60),(25,66),(30,70),(45,68),(60,69),(75,72),(95,76),(110,74),(130,72),(150,70),(170,66),(178,65),(162,60),(156,52),(142,50),(140,40),(135,35),(129,33),(122,31),(120,25),(110,20),(108,12),(104,8),(100,6),(98,10),(94,17),(91,22),(88,22),(86,20),(80,15),(77,8),(72,20),(66,25),(61,25),(57,27),(52,29),(48,30),(43,12),(40,15),(38,21),(34,28),(36,36),(30,36),(27,37),(22,37),(19,40),(15,38),(12,44),(7,44),(3,43),(-2,37),(-9,37),(-9,43),(-2,44),(-5,48),(-2,50),(-5,50),(-3,53),(-5,55),(-8,55),(-6,58),(-3,58),(-5,60),(-8,57)],
    [(-17,15),(-16,21),(-13,27),(-9,31),(-6,35),(0,36),(10,37),(11,34),(20,32),(30,31),(32,31),(34,28),(38,22),(40,15),(43,12),(48,11),(51,12),(48,5),(42,-2),(40,-10),(39,-18),(36,-22),(33,-26),(28,-33),(20,-35),(17,-32),(14,-22),(12,-15),(13,-5),(9,4),(4,6),(-3,5),(-8,5),(-13,8),(-17,12)],
    [(113,-22),(114,-28),(115,-34),(118,-35),(124,-33),(130,-32),(136,-35),(140,-38),(145,-38),(150,-37),(153,-30),(153,-25),(150,-22),(146,-19),(143,-15),(142,-11),(140,-17),(136,-12),(132,-11),(126,-14),(122,-17),(117,-20)],
    [(95,5),(100,0),(104,-3),(110,-7),(115,-8),(120,-10),(125,-9),(131,-3),(136,-2),(141,-3),(146,-6),(150,-9),(147,-9),(142,-8),(137,-7),(132,-4),(126,-1),(120,1),(113,3),(105,6),(98,9)],
]
for poly in continents:
    pts = [xy(lon, lat) for lon, lat in poly]
    d.polygon(pts, fill=LAND, outline=LAND2)

pins = [(1,138,-4),(2,43,57),(3,50,52),(4,34,31),(5,57,25),(6,2,49),(7,-98,39),
        (8,78,21),(9,-74,41),(10,-122,37),(11,127,34),(12,133,42),(13,47,21)]
for num, lon, lat in pins:
    px, py = xy(lon, lat)
    r = 13
    d.ellipse([px-r, py-r, px+r, py+r], fill=GOLD, outline=(6,32,26), width=2)
    nf = font(14, True)
    tw = d.textlength(str(num), font=nf)
    d.text((px - tw/2, py - 9), str(num), font=nf, fill=(6,32,26))
d.text((14, MY1 - 24), "MAP  ·  pins 1-13 match the scene cards below", font=font(13, True), fill=MINT)

# ---- Heroes (1, 2, 5) ----
heroes = [
    (1, "INDONESIA · PAPUA", "62 dead in Papua, 2 in Kendari",
     "Police Friday: 64 dead in series, 69 injured, 11,111 displaced; Wamena 39 dead. Unrest mainly 1-2 Dec.",
     "Reuters · AP — OFFICIAL", CORAL),
    (2, "RUSSIA · NUCLEAR SITE", "5 staff killed at Sarov",
     "Thu-night blast disclosed Fri: gunpowder self-detonated at conventional ammo site. Radiation normal.",
     "Reuters · AP — OFFICIAL", GOLD),
    (5, "IRAN · HORMUZ — CLAIM", "IRGC: 3 tankers hit mines, burned",
     "Fri claim: two north of Khasab, one near Musandam. No names/casualties; unverified.",
     "AP · Arab News — CLAIM", CORAL),
]
hw, gap = 330, 11
for i, (n, k, hd, bd, src, ac) in enumerate(heroes):
    card(12 + i * (hw + gap), 246, hw, 176, n, k, hd, bd, src, accent=ac, big=True, light=(i == 1))

# ---- Scene cards (remaining 10) ----
scenes = [
    (3, "UKRAINE · WAR", "Sverdlov plant hit", "Ukraine: overnight strike, Dzerzhinsk; Arsenal No.53 targeted. Governor: 2 sites damaged.", "Reuters · UA General Staff"),
    (4, "GAZA · AID", "Sites are 'disaster zones'", "Committee Fri urged higher ground. 22,500 tents flooded/damaged (Thu figure).", "Anadolu · ANTARA"),
    (6, "RUSSIA · UK/FRANCE", "Transcript row escalates", "UK envoy Casey in Moscow: transcript fake. France summoned senior Russian official.", "Reuters · AP"),
    (7, "UNITED STATES · JOBS", "Payrolls -6,000 in Nov", "Vs forecast +90,000. Jobless 4.1% to 4.0%, labour force shrank; Oct +144,000.", "Reuters · BLS — OFFICIAL"),
    (8, "INDIA · RATES", "RBI hikes 50bp to 6.00%", "From 5.50%, MPC 5-1. Oct inflation 6.09% above 6% cap; tightening stays.", "RBI · Reuters — OFFICIAL"),
    (9, "MARKETS · CRYPTO", "Bitcoin tests $50,000", "About $51,100 Fri, lowest since Aug 2024. US spot ETFs lost $715.6m Thu.", "CoinDesk · Reuters"),
    (10, "TECH · OPENAI", "Revenue about $50bn a year", "WSJ: year to Nov, flat 2 months, near 20% below Q4 target. Nvidia -4% early.", "WSJ · Investopedia"),
    (11, "SOUTH KOREA · COURTS", "Yoon term cut 30 to 23 yrs", "Seoul appeals court, drone case. Kim Yong-hyun 23 yrs, Yeo In-hyung 10.", "Reuters · Yonhap"),
    (12, "NORTH KOREA · SUB", "Nuclear sub exterior near done", "S. Korean intel: 8,700-ton sub in final construction; reactor timing unclear.", "Reuters · Yonhap"),
    (13, "SAUDI ARABIA · HOUTHI", "Cruise missile intercepted", "Houthi missile toward Riyadh stopped Fri, 2nd night. Thu debris injured 4.", "Al Jazeera · Gulf News/SPA"),
]
sw, sh = 196, 138
for i, (n, k, hd, bd, src) in enumerate(scenes):
    cx = 12 + (i % 5) * (sw + 7)
    cy = 430 + (i // 5) * (sh + 8)
    card(cx, cy, sw, sh, n, k, hd, bd, src, accent=MINT if i % 2 else GOLD, light=(i >= 5))

# ---- ALSO strip (18 more = 31 total) ----
also = [
    "14 OECD growth 3.2% 2026, 3.3% 2027-28 — OECD",
    "15 EU: tyres 23.89-24.01%, paper 28.8-70.5% — Reuters",
    "16 Mercosur Montevideo, Milei-Lula row — Reuters",
    "17 Abby Choi ex + 2 ex-in-laws guilty, life — AP · BBC",
    "19 Paris: ~40 nations on Russia shadow fleet — Reuters",
    "21 Kyiv mourning; power 700MW of 1,600MW — Reuters",
    "23 Trump: Putin not expected Florida G20 — AP",
    "25 Japan weighs 70tn yen defence budget — Reuters",
    "27 EU banks plan 500m euro defence funds — Reuters",
    "30 AirAsia carbon fee RM2-RM15 from 15 Jan — Reuters",
    "31 Sensex +0.52% 83,796.94 — Hindu BusinessLine",
    "33 Brent ~$93, gold ~$3,735/oz Fri — Moneycontrol",
    "34 Verstappen FP1 fastest 1:26.381 Abu Dhabi — BBC",
    "35 Valverde extends Real Madrid to 2031 — Reuters",
    "36 Andhra chase 204/5, first Syed Mushtaq final — IANS",
    "39 Muthoni back in Kenya with baby Fri — People Daily",
    "40 M5.3 quake NW of Lata, Solomon Is — USGS",
    "41 Baroda beat Vidarbha by 7 wkts — Hollywoodbets",
]
AY = 722
d.rounded_rectangle([12, AY, W - 12, AY + 150], 10, fill=(233, 226, 196), outline=LINE, width=2)
d.text((24, AY + 7), "ALSO ON FRIDAY  ·  18 more stories", font=font(14, True), fill=(122, 84, 10))
colw = 326
for i, line in enumerate(also):
    cx = 24 + (i % 3) * colw
    cy = AY + 30 + (i // 3) * 20
    # single line, shrink-safe: truncate by pixel width
    fnt = font(11)
    s = line
    while d.textlength(s, font=fnt) > colw - 10 and len(s) > 10:
        s = s[:-2]
    if s != line:
        s = s.rstrip() + "…"
    d.text((cx, cy), s, font=fnt, fill=(16, 52, 42))

# ---- DATE CHECK (2 lines) + ticker ----
DY = 880
d.rectangle([0, DY, W, DY + 46], fill=(62, 44, 8))
dc1 = "DATE CHECK — not Friday news: Gonzalez back in Venezuela Thu 3 Dec · Kyiv mall attack killing 4 was Thu 3 Dec · WMO El Nino warning 3 Dec"
dc2 = "22,500 Gaza tents figure announced Thu 3 Dec · Houthi debris injuring 4 in Riyadh Thu 3 Dec · one-tanker Hormuz claim Thu 3 Dec"
d.text((14, DY + 5), dc1, font=font(12, True), fill=(255, 230, 170))
d.text((14, DY + 25), dc2, font=font(12, True), fill=(255, 230, 170))
d.rectangle([0, 926, W, H], fill=GOLD)
tick = "Hormuz = CLAIM, unverified · Sarov Thu night, disclosed Fri · Papua unrest 1-2 Dec"
d.text((14, 942), tick, font=font(14, True), fill=(6, 44, 36))
d.text((14, 972), "Dark jade map-top edition · pins match cards · every number keeps its date", font=font(13, True), fill=(60, 48, 10))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
print("wrote", out, os.path.getsize(out))
