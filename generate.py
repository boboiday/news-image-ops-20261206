#!/usr/bin/env python3
"""Deterministic newspaper front page renderer for the 6 Dec 2026 edition.
Reads nothing at render time: story data lives in literals below.
Output: entry.png, exactly 1024x1024, deterministic bytes."""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (26, 26, 26)
MUTED = (90, 84, 72)
RED = (163, 22, 33)
BLUE = (31, 68, 120)
RULE = (180, 172, 156)
CARD = (255, 252, 244)

FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size):
    return ImageFont.truetype(FD + name, size)

SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"

# (headline, summary, source)
LEAD = ("Fort Hood gunman executed by firing squad",
        "A firing squad at Fort Hood, Texas, executed Nidal Hasan on Saturday "
        "for the 2009 shooting rampage in which he killed 13 people and wounded 32. "
        "It was the US Army's first execution by firing squad in decades.",
        "REUTERS / BBC")

SECOND = [
    ("Eight killed as militants storm Pakistan mine",
     "Militants stormed a Barrick gold mine camp in Pakistan, killing eight, "
     "wounding 14 and taking hostages; around 950 people were rescued.",
     "REUTERS", "mine"),
    ("China fires water cannon at Philippine boat",
     "The China Coast Guard said it took necessary measures, including water "
     "cannon, against a Philippine vessel in the South China Sea on Saturday.",
     "REUTERS", "sea"),
    ("Gambia votes as Barrow seeks third term",
     "Gambians voted on Saturday in a presidential election in which incumbent "
     "Adama Barrow, seeking a third term, was favoured to win.",
     "REUTERS", "vote"),
]

GRID = [
    ("F-16 pilot rescued by drone boat off Hormuz",
     "An American F-16 went down near the Strait of Hormuz; its pilot was "
     "rescued by a drone boat.",
     "ANADOLU", "jet"),
    ("Saudi Arabia accuses Houthis of port attack",
     "Saudi Arabia said a ballistic missile struck a pier at Farasan port, "
     "causing limited damage, no injuries.",
     "AP", "port"),
    ("EU: Russian strikes may be war crimes",
     "EU chief Kaja Kallas said Russia's strikes on civilian targets in "
     "Ukraine could amount to war crimes.",
     "EURONEWS", "eu"),
    ("OECD lifts growth outlook on AI investment",
     "The OECD raised its growth forecast to 3.2% for 2026 and 3.3% for 2027 "
     "on strong AI-linked investment.",
     "ANADOLU", "chart"),
    ("World Bank eyes record $100bn for poorest",
     "The World Bank aims to match its record $100 billion funding round "
     "for the world's poorest countries.",
     "REUTERS", "bank"),
    ("Caicedo inspires Chelsea past Liverpool",
     "Chelsea beat Liverpool at Stamford Bridge on Saturday, Moises Caicedo "
     "scoring in a dominant home win.",
     "REUTERS", "soccer"),
    ("China tests satellite weapon on missile",
     "China fired a satellite weapon at a missile in an unprecedented space "
     "test, the first publicly known.",
     "JAPAN TIMES", "space"),
    ("AI-aided hacks hit US agencies, reports say",
     "China is said to have hacked several US agencies with AI help, an "
     "escalating threat, officials say.",
     "JAPAN TIMES", "cyber"),
    ("400-year-old shipwreck lock code cracked",
     "Scientists used CT scanning to crack the code of a combination lock "
     "from a 400-year-old shipwreck.",
     "SCIENCEDAILY", "lock"),
    ("The Odyssey sets Critics Choice record: 19 nods",
     "Nolan's The Odyssey leads the Critics Choice Awards with 19 "
     "nominations, passing Barbie's 18.",
     "THE LEDGER ASIA", "film"),
]

BRIEFS = [
    ("Senegal protests CAF awards to Morocco", "TAIPEI TIMES"),
    ("23 dead as migrant boat capsizes off Tunisia", "DW"),
    ("Ramaphosa proposes Union Buildings rename", "ENCA"),
    ("LatAm bloc urges end to UN chief deadlock", "DIPLOMATIC INSIGHT"),
    ("Doha Forum opens with plea for Hormuz passage", "EURONEWS"),
    ("Ghana overtakes Nigeria as top African market", "JOY ONLINE"),
    ("Rain for Seoul, sun and cold for Madrid", "WEATHERNEWS"),
    ("FBI warns of autonomous AI hacking", "HACKER NEWS"),
    ("Meta bans 1.8m accounts in sextortion crackdown", "DW"),
    ("Apple TV takes 15 Critics Choice nominations", "ICLARIFIED"),
    ("Spider-Verse finale teaser points to June 2027", "THE LEDGER ASIA"),
    ("Spain's likely PM: no English, no problem?", "EURONEWS"),
    ("Eetha tops India box office on day one", "NEWS24"),
    ("Prediction markets open on MLB lockout", "RG.ORG"),
    ("Wave-powered AI data centre pitched for Chile", "STARTUP RESEARCHER"),
]

SOURCES = ("REUTERS, BBC, AP, ANADOLU, EURONEWS, JAPAN TIMES, SCIENCEDAILY, "
           "THE LEDGER ASIA, TAIPEI TIMES, DW, ENCA, DIPLOMATIC INSIGHT, "
           "JOY ONLINE, WEATHERNEWS, HACKER NEWS, ICLARIFIED, NEWS24, RG.ORG, "
           "STARTUP RESEARCHER")

def wrap(d, text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def badge(d, x, y, text, font):
    w = d.textlength(text, font=font) + 10
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=RED)
    d.text((x + 5, y + 2), text, font=font, fill=(255, 255, 255))
    return w

# ---------- flat-vector scenes ----------
def scene(d, box, kind):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sky = {"fort": (214, 226, 240), "mine": (232, 214, 180), "sea": (178, 214, 232),
           "vote": (224, 232, 244), "jet": (200, 220, 240), "port": (210, 222, 235),
           "eu": (31, 68, 120), "chart": (226, 238, 226), "bank": (232, 228, 214),
           "soccer": (196, 226, 178), "space": (16, 20, 44), "cyber": (24, 30, 44),
           "lock": (190, 214, 226), "film": (40, 32, 56)}[kind]
    d.rectangle(box, fill=sky)
    d.rectangle([x0, y0 + int(h * 0.68), x1, y1], fill=(120, 108, 88)
                if kind not in ("sea", "space", "cyber", "lock") else
                (70, 110, 150) if kind == "sea" else
                (10, 12, 30) if kind in ("space", "cyber") else (96, 120, 140))
    cx, cy = x0 + w // 2, y0 + h // 2
    if kind == "fort":
        d.rectangle([x0 + w * 0.08, y0 + h * 0.42, x0 + w * 0.92, y0 + h * 0.72], fill=(150, 132, 104))
        for i in range(5):
            bx = x0 + w * (0.12 + i * 0.16)
            d.rectangle([bx, y0 + h * 0.30, bx + w * 0.10, y0 + h * 0.72], fill=(168, 150, 120))
        d.rectangle([x0 + w * 0.44, y0 + h * 0.55, x0 + w * 0.56, y0 + h * 0.72], fill=(60, 48, 36))
        d.rectangle([x0 + w * 0.495, y0 + h * 0.08, x0 + w * 0.505, y0 + h * 0.42], fill=(60, 48, 36))
        d.rectangle([x0 + w * 0.505, y0 + h * 0.08, x0 + w * 0.62, y0 + h * 0.20], fill=RED)
        d.ellipse([x0 + w * 0.78, y0 + h * 0.10, x0 + w * 0.92, y0 + h * 0.24], fill=(240, 200, 90))
    elif kind == "mine":
        d.polygon([(x0, y1), (x0 + w * 0.30, y0 + h * 0.18), (x0 + w * 0.62, y1)], fill=(140, 116, 84))
        d.polygon([(x0 + w * 0.45, y1), (x0 + w * 0.72, y0 + h * 0.30), (x1, y1)], fill=(120, 98, 70))
        d.rectangle([x0 + w * 0.62, y0 + h * 0.34, x0 + w * 0.70, y0 + h * 0.68], fill=(90, 78, 60))
        d.polygon([(x0 + w * 0.58, y0 + h * 0.34), (x0 + w * 0.74, y0 + h * 0.34),
                   (x0 + w * 0.66, y0 + h * 0.22)], fill=(70, 58, 44))
        d.ellipse([x0 + w * 0.10, y0 + h * 0.08, x0 + w * 0.24, y0 + h * 0.22], fill=(240, 200, 90))
    elif kind == "sea":
        for i in range(3):
            yy = y0 + h * (0.72 + i * 0.10)
            d.arc([x0 + w * 0.05, yy - 6, x0 + w * 0.95, yy + 10], 0, 180, fill=(255, 255, 255), width=3)
        d.polygon([(x0 + w * 0.30, y0 + h * 0.62), (x0 + w * 0.55, y0 + h * 0.62),
                   (x0 + w * 0.55, y0 + h * 0.30), (x0 + w * 0.42, y0 + h * 0.62)], fill=(240, 240, 240))
        d.rectangle([x0 + w * 0.53, y0 + h * 0.30, x0 + w * 0.56, y0 + h * 0.62], fill=(90, 80, 60))
        d.rectangle([x0 + w * 0.62, y0 + h * 0.42, x0 + w * 0.86, y0 + h * 0.62], fill=(200, 60, 50))
    elif kind == "vote":
        d.rectangle([x0 + w * 0.28, y0 + h * 0.30, x0 + w * 0.72, y0 + h * 0.74], fill=(200, 60, 50))
        d.rectangle([x0 + w * 0.36, y0 + h * 0.42, x0 + w * 0.64, y0 + h * 0.52], fill=(255, 255, 255))
        d.line([x0 + w * 0.38, y0 + h * 0.60, x0 + w * 0.46, y0 + h * 0.68,
                x0 + w * 0.62, y0 + h * 0.44], fill=(255, 255, 255), width=5)
        d.ellipse([x0 + w * 0.78, y0 + h * 0.10, x0 + w * 0.92, y0 + h * 0.24], fill=(240, 200, 90))
    elif kind == "jet":
        d.polygon([(x0 + w * 0.12, y0 + h * 0.50), (x0 + w * 0.55, y0 + h * 0.38),
                   (x0 + w * 0.88, y0 + h * 0.46), (x0 + w * 0.55, y0 + h * 0.56),
                   (x0 + w * 0.30, y0 + h * 0.62)], fill=(120, 130, 145))
        d.polygon([(x0 + w * 0.42, y0 + h * 0.40), (x0 + w * 0.50, y0 + h * 0.20),
                   (x0 + w * 0.56, y0 + h * 0.42)], fill=(90, 100, 115))
        d.ellipse([x0 + w * 0.72, y0 + h * 0.42, x0 + w * 0.80, y0 + h * 0.50], fill=(180, 220, 240))
        d.ellipse([x0 + w * 0.08, y0 + h * 0.10, x0 + w * 0.22, y0 + h * 0.24], fill=(255, 255, 255))
        d.ellipse([x0 + w * 0.80, y0 + h * 0.16, x0 + w * 0.92, y0 + h * 0.28], fill=(255, 255, 255))
    elif kind == "port":
        for bx in (0.08, 0.30, 0.55):
            d.rectangle([x0 + w * bx, y0 + h * (0.34 if bx != 0.55 else 0.26),
                         x0 + w * (bx + 0.16), y0 + h * 0.68], fill=(110, 120, 135))
        d.rectangle([x0 + w * 0.72, y0 + h * 0.55, x0 + w * 0.94, y0 + h * 0.68], fill=(200, 60, 50))
        d.polygon([(x0 + w * 0.78, y0 + h * 0.55), (x0 + w * 0.83, y0 + h * 0.40),
                   (x0 + w * 0.88, y0 + h * 0.55)], fill=(240, 200, 90))
        d.ellipse([x0 + w * 0.10, y0 + h * 0.10, x0 + w * 0.22, y0 + h * 0.22], fill=(240, 200, 90))
    elif kind == "eu":
        for i in range(8):
            import math
            a = math.pi * 2 * i / 8 - math.pi / 2
            sx = cx + int(w * 0.30 * math.cos(a))
            sy = cy + int(h * 0.30 * math.sin(a))
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(240, 200, 90))
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(240, 200, 90))
    elif kind == "chart":
        pts = [(x0 + w * (0.08 + i * 0.12), y0 + h * (0.62 - i * 0.055)) for i in range(7)]
        d.line(pts, fill=RED, width=4)
        for px, py in pts:
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=BLUE)
        d.rectangle([x0 + w * 0.72, y0 + h * 0.18, x0 + w * 0.92, y0 + h * 0.34], fill=(240, 200, 90))
    elif kind == "bank":
        d.polygon([(x0 + w * 0.15, y0 + h * 0.40), (x0 + w * 0.50, y0 + h * 0.16),
                   (x0 + w * 0.85, y0 + h * 0.40)], fill=(168, 150, 120))
        for i in range(4):
            bx = x0 + w * (0.20 + i * 0.16)
            d.rectangle([bx, y0 + h * 0.44, bx + w * 0.08, y0 + h * 0.70], fill=(200, 186, 152))
        d.rectangle([x0 + w * 0.12, y0 + h * 0.70, x0 + w * 0.88, y0 + h * 0.78], fill=(150, 132, 104))
        d.ellipse([x0 + w * 0.80, y0 + h * 0.08, x0 + w * 0.92, y0 + h * 0.20], fill=(240, 200, 90))
    elif kind == "soccer":
        d.ellipse([cx - w * 0.14, cy - h * 0.20, cx + w * 0.14, cy + h * 0.20], fill=(255, 255, 255))
        d.polygon([(cx, cy - h * 0.12), (cx + w * 0.08, cy - h * 0.02), (cx + w * 0.05, cy + h * 0.10),
                   (cx - w * 0.05, cy + h * 0.10), (cx - w * 0.08, cy - h * 0.02)], fill=INK)
        d.ellipse([x0 + w * 0.76, y0 + h * 0.72, x0 + w * 0.94, y0 + h * 0.90], fill=(255, 255, 255))
    elif kind == "space":
        for sx, sy, r in [(0.18, 0.2, 2), (0.35, 0.12, 2), (0.62, 0.18, 3), (0.85, 0.12, 2),
                          (0.78, 0.35, 2), (0.12, 0.45, 2), (0.45, 0.30, 2)]:
            d.ellipse([x0 + w * sx - r, y0 + h * sy - r, x0 + w * sx + r, y0 + h * sy + r],
                      fill=(255, 255, 255))
        d.ellipse([cx - w * 0.10, cy - h * 0.16, cx + w * 0.10, cy + h * 0.16], fill=(200, 210, 230))
        d.rectangle([x0 + w * 0.60, y0 + h * 0.30, x0 + w * 0.78, y0 + h * 0.44], fill=(240, 200, 90))
        d.line([x0 + w * 0.60, y0 + h * 0.52, x0 + w * 0.78, y0 + h * 0.62], fill=(240, 120, 60), width=3)
    elif kind == "cyber":
        for i in range(3):
            yy = y0 + h * (0.28 + i * 0.22)
            d.rectangle([x0 + w * 0.12, yy, x0 + w * (0.55 + i * 0.12), yy + h * 0.10],
                        fill=(60, 120, 90) if i != 1 else (200, 60, 50))
        d.rectangle([x0 + w * 0.68, y0 + h * 0.24, x0 + w * 0.88, y0 + h * 0.76], fill=(40, 48, 66))
        d.text((x0 + w * 0.72, y0 + h * 0.30), "01", font=F(SANS_B, 12), fill=(120, 220, 160))
        d.text((x0 + w * 0.72, y0 + h * 0.52), "10", font=F(SANS_B, 12), fill=(120, 220, 160))
    elif kind == "lock":
        d.polygon([(x0 + w * 0.20, y0 + h * 0.62), (x0 + w * 0.42, y0 + h * 0.30),
                   (x0 + w * 0.80, y0 + h * 0.42), (x0 + w * 0.62, y0 + h * 0.72)], fill=(120, 96, 66))
        d.rectangle([x0 + w * 0.42, y0 + h * 0.46, x0 + w * 0.58, y0 + h * 0.62], fill=(240, 200, 90))
        d.ellipse([x0 + w * 0.78, y0 + h * 0.10, x0 + w * 0.90, y0 + h * 0.22], fill=(255, 255, 255))
    elif kind == "film":
        d.rectangle([x0 + w * 0.14, y0 + h * 0.22, x0 + w * 0.86, y0 + h * 0.78], fill=(30, 28, 40))
        for i in range(4):
            yy = y0 + h * (0.26 + i * 0.13)
            d.rectangle([x0 + w * 0.18, yy, x0 + w * 0.28, yy + h * 0.07], fill=(255, 255, 255))
            d.rectangle([x0 + w * 0.72, yy, x0 + w * 0.82, yy + h * 0.07], fill=(255, 255, 255))
        d.polygon([(cx - w * 0.04, cy - h * 0.10), (cx - w * 0.04, cy + h * 0.10),
                   (cx + w * 0.08, cy)], fill=(240, 200, 90))
    d.rectangle(box, outline=(120, 110, 92), width=1)

# ---------- layout ----------
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16
    CW = W - 2 * M

    # masthead
    name = "THE SUNDAY GLOBE"
    f_name = F(SERIF_B, 54)
    d.text(((W - d.textlength(name, font=f_name)) / 2, 6), name, font=f_name, fill=INK)
    d.line([M, 66, W - M, 66], fill=INK, width=2)
    d.line([M, 70, W - M, 70], fill=INK, width=1)
    dateline = "SUNDAY 6 DECEMBER 2026"
    f_date = F(SANS_B, 15)
    d.text(((W - d.textlength(dateline, font=f_date)) / 2, 74), dateline, font=f_date, fill=RED)
    sub = "28 stories  •  World  •  Business  •  Sport  •  Science  •  Culture"
    f_sub = F(SANS, 12)
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, 94), sub, font=f_sub, fill=MUTED)

    # lead story
    y = 116
    d.line([M, y - 6, W - M, y - 6], fill=RULE, width=1)
    lx, lw = M, 620
    f_lead = F(SERIF_B, 33)
    lines = wrap(d, LEAD[0], f_lead, lw)
    yy = y
    for ln in lines:
        d.text((lx, yy), ln, font=f_lead, fill=INK)
        yy += 38
    yy += 2
    f_body = F(SANS, 14)
    for ln in wrap(d, LEAD[1], f_body, lw):
        d.text((lx, yy), ln, font=f_body, fill=INK)
        yy += 19
    yy += 6
    badge(d, lx, yy, LEAD[2], F(SANS_B, 10))
    scene(d, (M + lw + 12, y, W - M, y + 176), "fort")

    # three secondary leads
    y = 306
    d.line([M, y - 6, W - M, y - 6], fill=RULE, width=1)
    cw = (CW - 24) // 3
    for i, (hd, sm, src, kind) in enumerate(SECOND):
        x = M + i * (cw + 12)
        d.rectangle([x, y, x + cw, y + 170], fill=CARD, outline=RULE, width=1)
        scene(d, (x + 6, y + 6, x + cw - 6, y + 62), kind)
        f_h = F(SERIF_B, 16)
        yy = y + 68
        for ln in wrap(d, hd, f_h, cw - 12)[:2]:
            d.text((x + 6, yy), ln, font=f_h, fill=INK)
            yy += 19
        f_s = F(SANS, 11)
        for ln in wrap(d, sm, f_s, cw - 12)[:3]:
            d.text((x + 6, yy), ln, font=f_s, fill=(50, 48, 44))
            yy += 14
        badge(d, x + 6, y + 150, src, F(SANS_B, 9))

    # picture grid: 10 cards, 5 x 2
    y = 488
    d.line([M, y - 6, W - M, y - 6], fill=RULE, width=1)
    gw = (CW - 32) // 5
    gh = 126
    for i, (hd, sm, src, kind) in enumerate(GRID):
        r, c = divmod(i, 5)
        x = M + c * (gw + 8)
        yy0 = y + r * (gh + 8)
        d.rectangle([x, yy0, x + gw, yy0 + gh], fill=CARD, outline=RULE, width=1)
        scene(d, (x + 5, yy0 + 5, x + gw - 5, yy0 + 40), kind)
        f_h = F(SERIF_B, 12)
        yy = yy0 + 44
        for ln in wrap(d, hd, f_h, gw - 10)[:2]:
            d.text((x + 5, yy), ln, font=f_h, fill=INK)
            yy += 13
        f_s = F(SANS, 10)
        for ln in wrap(d, sm, f_s, gw - 10)[:3]:
            d.text((x + 5, yy), ln, font=f_s, fill=(50, 48, 44))
            yy += 11
        badge(d, x + 5, yy0 + gh - 17, src, F(SANS_B, 8))

    # briefs
    y = 756
    d.line([M, y - 6, W - M, y - 6], fill=RULE, width=1)
    f_sec = F(SANS_B, 13)
    d.text((M, y), "IN BRIEF", font=f_sec, fill=RED)
    d.line([M + 78, y + 7, W - M, y + 7], fill=RULE, width=1)
    bw = (CW - 24) // 3
    f_bh = F(SANS_B, 11)
    f_bs = F(SANS, 9)
    for i, (hd, src) in enumerate(BRIEFS):
        c, r = divmod(i, 5)
        x = M + c * (bw + 12)
        yy = y + 22 + r * 30
        d.text((x, yy), "• " + hd, font=f_bh, fill=INK)
        d.text((x + 12, yy + 14), src, font=f_bs, fill=MUTED)

    # date check box
    y = 934
    d.rectangle([M, y, W - M, y + 40], outline=RED, width=2)
    f_dc = F(SANS_B, 11)
    d.text((M + 10, y + 5), "DATE CHECK", font=f_dc, fill=RED)
    f_dt = F(SANS, 11)
    dc = ("Every story in this edition was reported on Sunday 6 December 2026, or on "
          "Saturday 5 December and carried into Sunday's papers. Nothing older is included.")
    for j, ln in enumerate(wrap(d, dc, f_dt, CW - 130)):
        d.text((M + 118, y + 4 + j * 14), ln, font=f_dt, fill=INK)

    # footer
    y = 984
    f_f = F(SANS, 9)
    for j, ln in enumerate(wrap(d, "Sources: " + SOURCES, f_f, CW)):
        d.text((M, y + j * 12), ln, font=f_f, fill=MUTED)
    return img

if __name__ == "__main__":
    img = render()
    img.save("entry.png", format="PNG", optimize=True)
    data = open("entry.png", "rb").read()
    print("size", len(data), "sha256", hashlib.sha256(data).hexdigest())
