#!/usr/bin/env python3
"""news-image-20261206 V3 — flat-vector one-day front page, drawn fresh in-session.
Renders 15 candidate variants (palette x layout x lead order x density) to PNG.
Repo entrypoint (main.ts) only copies the chosen entry.png; this script is the
provenance of the image, authored in this session. Stdlib + Pillow at build time.
"""
import sys, textwrap
from PIL import Image, ImageDraw, ImageFont

W = 1024
FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size):
    return ImageFont.truetype(FD + name, size)

# ---------------------------------------------------------------- stories
# n, region, status, headline, body, why, source, art key
LEADS = [
 (1, "MIDDLE EAST · STRAIT OF HORMUZ", "CLAIM",
  "Iran claims five oil tankers are on fire in Hormuz",
  "The IRGC navy says five tankers were struck by explosions and fires on “unauthorised routes” moving crude. Unverified; UKMTO logged three vessels struck.",
  "A fifth of the world’s oil moves through the strait.",
  "IRGC via IRNA, Al Jazeera", "tanker"),
 (2, "MIDDLE EAST · ISRAEL", "SCHEDULED",
  "Eisenkot’s deadline to oust Netanyahu ends tonight",
  "Eisenkot’s mandate to form a government expires at midnight. His bloc holds 48 of 120 seats and needs 61; six MKs just joined.",
  "Netanyahu’s rule is on the line.",
  "Reuters, Dec 6", "knesset"),
 (3, "AFRICA · THE GAMBIA", "REPORTED",
  "Gambia counts its marbles: Barrow stretches lead",
  "1.15m voters cast a marble each on Saturday; the count runs Sunday. At 03:00 GMT, 18.9% reported: Barrow 49.0%, Darboe 29.8%, Bensouda 15.1%.",
  "Barrow seeks a third term, a decade after Jammeh.",
  "Alkamba Times, AP", "marbles"),
]
SMALL = [
 (4, "EUROPE · AZORES", "REPORTED", "Floods sweep cars through Azores streets",
  "Overnight rain on São Miguel: 102 incidents, 13 hurt.", "RTP, Lusa", "flood"),
 (5, "N. AMERICA · MARKETS", "SCHEDULED", "Wall Street goes 23 hours a day",
  "US shares trade 23 hours a day from 9pm ET Sunday.", "Nasdaq", "clock"),
 (6, "SPORT · ABU DHABI", "SCHEDULED", "F1 finale: Hadjar on pole",
  "Hadjar takes his first pole; lights out 13:00 UTC, 58 laps.", "F1", "f1"),
 (7, "E. ASIA · JAPAN", "CONFIRMED", "M4.6 quake near Amami islands",
  "05:28 JST, 103 km NNE of Tatsugō, depth 74 km; no tsunami.", "USGS", "quake"),
 (8, "E. ASIA · CHINA", "REPORTED", "China tested a satellite weapon",
  "China fired a satellite at a missile in an October test.", "Reuters", "space"),
 (9, "MIDDLE EAST · LEBANON", "REPORTED", "Hezbollah backers protest in Beirut",
  "Weapons case goes to top court; roads blocked in Beirut.", "Reuters", "crowd"),
 (10, "OCEANIA · AUSTRALIA", "CONFIRMED", "Australia bakes above 40°C",
  "Heat tops 40°C; Tasmania back-burns before severe winds.", "ABC Australia", "sun"),
 (11, "ASIA · INDIA", "SCHEDULED", "India: 7 states ratify women’s quota",
  "132nd Amendment links delimitation to a women’s quota.", "Times of India", "dome"),
 (12, "DIPLOMACY · DOHA", "REPORTED", "Doha Forum wraps up on Sunday",
  "24th forum closes; Araghchi wants “new collective security”.", "Al Jazeera", "skyline"),
 (13, "MIDDLE EAST · GAZA", "REPORTED", "Gaza braces for a new storm",
  "Storm threatens 220,000 displaced people, 103,000 tents.", "TRT World", "tents"),
]
ALSO = [
 (14, "Ukraine", "Drones hit Tver fuel plant", "Kyiv Independent"),
 (15, "Russia", "600,000+ Russian troops killed", "MI6"),
 (16, "India–UK", "Scotch tariff fix sought", "Times of India"),
 (17, "Singapore", "StanChart banking still down", "CNA"),
 (18, "Nigeria", "30+ killed in Plateau attacks", "Reuters"),
 (19, "Sudan", "Army to protect UN sites", "Sudan Tribune"),
 (20, "Venezuela", "Machado convoy pelted, unhurt", "Reuters"),
 (21, "US", "Mangione asks for 25 years", "Reuters"),
 (22, "Bitcoin", "Near $43,168 early Sunday", "Market data"),
 (23, "Chess", "Sindarov leads Gukesh 5½–3½", "FIDE"),
 (24, "US football", "Georgia beats Texas 34–17", "AP"),
 (25, "N. Cyprus", "227,642 vote for parliament", "CNA"),
 (26, "Spain", "Constitution Day, 48 years on", "El País"),
 (27, "Finland", "109 years of independence", "Helsinki Times"),
 (28, "UK", "MI6 warns of AI-fuelled lies", "BBC"),
 (29, "US weather", "Tornado threat, Level 3 risk", "NWS"),
 (30, "France", "Halve Russian visas in 2027", "Reports"),
 (31, "Ethiopia", "Secession-clause reform passed", "ENA"),
 (32, "Brazil", "Bolsonaro out of hospital", "Reports"),
 (33, "Uganda", "Bus-taxi crash kills 10", "AP"),
]
EXTRA40 = [
 (34, "Indonesia", "Jakarta floods close 40 roads after overnight rain", "Antara"),
 (35, "Kenya", "Solar plant opens; 55% of Chinese solar imports", "Reports"),
 (36, "Germany", "FM Wadephul in talks in Pakistan", "DPA"),
 (37, "Italy", "Venice flood barriers raised for high tide", "ANSA"),
 (38, "Canada", "Ottawa offers India a trade deal, “close”", "Reports"),
 (39, "Mexico", "Peso steadies as US tariffs pause extended", "Reports"),
 (40, "Egypt", "Cairo hosts Arab League talks on Gaza aid", "Al Ahram"),
]
DATECHECK = ("Fort Hood firing-squad execution (Sat) · Reko Diq mine attack, 8 killed (Sat) · "
 "US F-16 lost near Hormuz, pilot rescued (Fri–Sat) · Jikeng tunnel fire, 26 dead (Fri) · "
 "Waltz named press secretary (Fri) · Bolton jailed 6 months (Fri) · Buffett buried (4 Dec) · "
 "Henna UNESCO listing (3 Dec)")
NUMBERS = [("5", "tankers ablaze, Iran claims"), ("48 of 61", "seats, Eisenkot’s bloc"),
           ("49.0%", "Barrow, Gambia count so far"), ("102", "Azores flood incidents"),
           ("227,642", "N. Cyprus voters"), ("$43,168", "Bitcoin, Sun 00:10 UTC")]
RAIL = [("00:01", "IRGC tanker claim"), ("00:21", "Azores flood videos"),
        ("03:00", "Gambia 18.9% counted"), ("05:28", "Amami quake"),
        ("13:00", "F1 lights out"), ("16:30", "Spurs v Arsenal"),
        ("21:00 ET", "Wall St opens"), ("midnight", "Eisenkot deadline")]
REGIONS = [("N. AMERICA", 5), ("EUROPE", 6), ("MIDDLE EAST", 6), ("AFRICA", 3),
           ("E. ASIA", 4), ("S. ASIA", 2), ("SE ASIA", 1), ("S. AMERICA", 1),
           ("OCEANIA", 2), ("GLOBAL", 3)]

# ---------------------------------------------------------------- palettes
PALETTES = {
 "P1": dict(bg="#f7f2e7", ink="#14213d", navy="#0f2a4a", red="#b3271e", gold="#c9a227",
             teal="#0e6b6b", cream="#fff8e6", line="#14213d", mapland="#d9c9a3", mapsea="#cfe0ea"),
 "P2": dict(bg="#f4f1ea", ink="#1a1a1a", navy="#111111", red="#a31621", gold="#8a6d1b",
             teal="#14524a", cream="#ffffff", line="#1a1a1a", mapland="#cfc4ae", mapsea="#d3dde3"),
 "P3": dict(bg="#f2f6f3", ink="#0d2b26", navy="#0d3b34", red="#9e2b25", gold="#a67c00",
             teal="#0d6e5f", cream="#fdfdf6", line="#0d2b26", mapland="#c3d2bd", mapsea="#c9dde6"),
 "P4": dict(bg="#faf3e3", ink="#2b1d16", navy="#3d1f1f", red="#8c2f1b", gold="#b8860b",
             teal="#5b3a1a", cream="#fffaf0", line="#2b1d16", mapland="#d8c49a", mapsea="#d2dee8"),
 "P5": dict(bg="#eef2f7", ink="#10233d", navy="#10233d", red="#b3271e", gold="#7a5c00",
             teal="#14506e", cream="#ffffff", line="#10233d", mapland="#c2cdd8", mapsea="#d7e5ee"),
}
TAGC = {"CLAIM": "#b3271e", "REPORTED": "#8a6d1b", "CONFIRMED": "#0e6b3a",
        "OFFICIAL": "#14506e", "SCHEDULED": "#5b4a8a", "TODAY": "#b3271e"}

def wrap(d, text, font, width):
    out = []
    for para in text.split("\n"):
        line, w = "", 0
        for word in para.split(" "):
            ww = d.textlength(word + " ", font=font)
            if w + ww > width and line:
                out.append(line.rstrip()); line, w = "", 0
            line += word + " "; w += ww
        if line: out.append(line.rstrip())
    return out

# ---------------------------------------------------------------- art
def art(d, key, x, y, w, h, P):
    """Flat-vector original drawings, one per story. All shapes drawn in code."""
    d.rectangle([x, y, x + w, y + h], fill=P["cream"], outline=P["line"], width=1)
    if key == "tanker":
        d.rectangle([x, y, x + w, y + int(h * 0.62)], fill="#23395d")
        d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill="#1d4e6b")
        for i, tx in enumerate([0.06, 0.38, 0.68]):
            bx, bw = x + int(w * tx), int(w * 0.24)
            d.rectangle([bx, y + int(h * 0.52), bx + bw, y + int(h * 0.66)], fill="#3a3a3a")
            d.rectangle([bx + 4, y + int(h * 0.44), bx + bw - 4, y + int(h * 0.52)], fill="#3a3a3a")
            fx, fy = bx + bw // 2, y + int(h * 0.40)
            d.polygon([(fx - 9, fy), (fx, fy - 16), (fx + 9, fy)], fill="#f4841f")
            d.polygon([(fx - 6, fy), (fx, fy - 10), (fx + 6, fy)], fill="#f7c948")
        d.rectangle([x, y + int(h * 0.66), x + w, y + int(h * 0.70)], fill="#f4841f")
    elif key == "knesset":
        d.rectangle([x, y, x + w, y + h], fill="#e8e0c8")
        d.polygon([(x + int(w * 0.12), y + int(h * 0.42)), (x + int(w * 0.5), y + int(h * 0.14)),
                   (x + int(w * 0.88), y + int(h * 0.42))], fill=P["navy"])
        d.rectangle([x + int(w * 0.12), y + int(h * 0.42), x + int(w * 0.88), y + int(h * 0.86)], fill="#f2ead2")
        for i in range(6):
            cx = x + int(w * (0.17 + i * 0.132))
            d.rectangle([cx, y + int(h * 0.48), cx + 7, y + int(h * 0.82)], fill=P["navy"])
        d.rectangle([x + int(w * 0.12), y + int(h * 0.86), x + int(w * 0.88), y + int(h * 0.92)], fill=P["navy"])
        d.rectangle([x + int(w * 0.84), y + int(h * 0.10), x + int(w * 0.86), y + int(h * 0.42)], fill="#666")
        d.polygon([(x + int(w * 0.86), y + int(h * 0.10)), (x + w - 4, y + int(h * 0.16)),
                   (x + int(w * 0.86), y + int(h * 0.22))], fill="#3a6fd8")
    elif key == "marbles":
        d.rectangle([x, y, x + w, y + h], fill="#e6d9b8")
        for i, col in enumerate(["#b3271e", "#0e6b3a", "#14506e"]):
            dx = x + int(w * (0.10 + i * 0.32))
            d.rectangle([dx, y + int(h * 0.34), dx + int(w * 0.22), y + int(h * 0.94)], fill=col)
            d.ellipse([dx + 4, y + int(h * 0.22), dx + int(w * 0.22) - 4, y + int(h * 0.40)], fill="#f7f2e7",
                      outline=P["line"])
            for j, mx in enumerate([0.06, 0.12, 0.05]):
                d.ellipse([dx + int(w * mx), y + int(h * (0.28 + j * 0.05)),
                           dx + int(w * mx) + 9, y + int(h * (0.28 + j * 0.05)) + 9], fill="#f7c948")
        d.text((x + 6, y + 4), "1 MARBLE = 1 VOTE", font=F("DejaVuSans-Bold.ttf", 11), fill=P["ink"])
    elif key == "flood":
        d.rectangle([x, y, x + w, y + int(h * 0.45)], fill="#b8d0de")
        for i, hx in enumerate([0.05, 0.38, 0.68]):
            hx0 = x + int(w * hx)
            d.rectangle([hx0, y + int(h * 0.22), hx0 + int(w * 0.26), y + int(h * 0.48)], fill="#f2ead2",
                        outline=P["line"])
            d.polygon([(hx0 - 3, y + int(h * 0.22)), (hx0 + int(w * 0.13), y + int(h * 0.10)),
                       (hx0 + int(w * 0.26) + 3, y + int(h * 0.22))], fill="#a33d2a")
        d.rectangle([x, y + int(h * 0.48), x + w, y + h], fill="#4a7a96")
        d.ellipse([x + int(w * 0.30), y + int(h * 0.60), x + int(w * 0.52), y + int(h * 0.78)], fill="#c0392b")
        d.rectangle([x + int(w * 0.36), y + int(h * 0.56), x + int(w * 0.46), y + int(h * 0.62)], fill="#2c3e50")
    elif key == "clock":
        d.rectangle([x, y, x + w, y + h], fill="#14213d")
        d.ellipse([x + int(w * 0.30), y + int(h * 0.10), x + int(w * 0.70), y + int(h * 0.78)], fill="#f7f2e7",
                  outline=P["gold"], width=3)
        d.line([x + int(w * 0.5), y + int(h * 0.44), x + int(w * 0.5), y + int(h * 0.18)], fill=P["ink"], width=3)
        d.line([x + int(w * 0.5), y + int(h * 0.44), x + int(w * 0.64), y + int(h * 0.52)], fill=P["ink"], width=3)
        d.text((x + int(w * 0.08), y + int(h * 0.80)), "21:00 – 04:00 ET", font=F("DejaVuSans-Bold.ttf", 12),
               fill="#f7c948")
    elif key == "f1":
        d.rectangle([x, y, x + w, y + h], fill="#dfe8ee")
        for i in range(4):
            for j in range(2):
                if (i + j) % 2 == 0:
                    d.rectangle([x + 4 + i * 10, y + 4 + j * 10, x + 14 + i * 10, y + 14 + j * 10], fill="#111")
        d.polygon([(x + int(w * 0.18), y + int(h * 0.62)), (x + int(w * 0.30), y + int(h * 0.42)),
                   (x + int(w * 0.72), y + int(h * 0.42)), (x + int(w * 0.86), y + int(h * 0.62)),
                   (x + int(w * 0.80), y + int(h * 0.70)), (x + int(w * 0.24), y + int(h * 0.70))], fill="#b3271e")
        d.ellipse([x + int(w * 0.30), y + int(h * 0.62), x + int(w * 0.40), y + int(h * 0.78)], fill="#111")
        d.ellipse([x + int(w * 0.66), y + int(h * 0.62), x + int(w * 0.76), y + int(h * 0.78)], fill="#111")
        d.text((x + int(w * 0.60), y + int(h * 0.10)), "P1", font=F("DejaVuSans-Bold.ttf", 20), fill=P["ink"])
    elif key == "quake":
        d.rectangle([x, y, x + w, y + h], fill="#f2ead2")
        for i, bx in enumerate([0.08, 0.40, 0.70]):
            d.rectangle([x + int(w * bx), y + int(h * 0.30), x + int(w * (bx + 0.22)), y + int(h * 0.72)],
                        fill="#8a7a5a", outline=P["line"])
        pts = [(x + 4, y + int(h * 0.55)), (x + int(w * 0.25), y + int(h * 0.55)),
               (x + int(w * 0.32), y + int(h * 0.25)), (x + int(w * 0.42), y + int(h * 0.75)),
               (x + int(w * 0.55), y + int(h * 0.40)), (x + int(w * 0.68), y + int(h * 0.60)),
               (x + w - 4, y + int(h * 0.55))]
        d.line(pts, fill="#b3271e", width=3)
        d.text((x + 6, y + 4), "M4.6", font=F("DejaVuSans-Bold.ttf", 16), fill="#b3271e")
    elif key == "space":
        d.rectangle([x, y, x + w, y + h], fill="#0d1b2e")
        for sx, sy in [(0.15, 0.2), (0.5, 0.12), (0.8, 0.3), (0.3, 0.45), (0.65, 0.6)]:
            d.ellipse([x + int(w * sx), y + int(h * sy), x + int(w * sx) + 3, y + int(h * sy) + 3], fill="#fff")
        d.rectangle([x + int(w * 0.42), y + int(h * 0.42), x + int(w * 0.58), y + int(h * 0.58)], fill="#c9a227")
        d.rectangle([x + int(w * 0.30), y + int(h * 0.46), x + int(w * 0.42), y + int(h * 0.54)], fill="#3a6fd8")
        d.rectangle([x + int(w * 0.58), y + int(h * 0.46), x + int(w * 0.70), y + int(h * 0.54)], fill="#3a6fd8")
        d.line([x + int(w * 0.58), y + int(h * 0.50), x + int(w * 0.92), y + int(h * 0.80)], fill="#f4841f", width=3)
        d.polygon([(x + int(w * 0.88), y + int(h * 0.72)), (x + int(w * 0.98), y + int(h * 0.82)),
                   (x + int(w * 0.86), y + int(h * 0.88))], fill="#f7f2e7")
    elif key == "crowd":
        d.rectangle([x, y, x + w, y + h], fill="#e8ddc0")
        for i in range(5):
            cx = x + int(w * (0.12 + i * 0.18))
            d.ellipse([cx, y + int(h * 0.30), cx + 16, y + int(h * 0.30) + 16], fill="#3a3a3a")
            d.rectangle([cx - 4, y + int(h * 0.52), cx + 20, y + int(h * 0.92)], fill="#3a3a3a")
            d.rectangle([cx + 2, y + int(h * 0.08), cx + 4, y + int(h * 0.34)], fill="#7a5c00")
            d.rectangle([cx + 4, y + int(h * 0.08), cx + 22, y + int(h * 0.20)],
                        fill="#b3271e" if i % 2 == 0 else "#f7c948")
    elif key == "sun":
        d.rectangle([x, y, x + w, y + h], fill="#fbe3b8")
        d.ellipse([x + int(w * 0.55), y + int(h * 0.08), x + int(w * 0.92), y + int(h * 0.62)], fill="#f4841f")
        d.rectangle([x + int(w * 0.08), y + int(h * 0.62), x + int(w * 0.92), y + int(h * 0.70)], fill="#8a5a2a")
        d.polygon([(x + int(w * 0.08), y + int(h * 0.62)), (x + int(w * 0.20), y + int(h * 0.50)),
                   (x + int(w * 0.30), y + int(h * 0.62))], fill="#5a7a3a")
        d.text((x + 6, y + int(h * 0.72)), "40°C+", font=F("DejaVuSans-Bold.ttf", 18), fill="#b3271e")
    elif key == "dome":
        d.rectangle([x, y, x + w, y + h], fill="#e8e0c8")
        d.pieslice([x + int(w * 0.30), y + int(h * 0.05), x + int(w * 0.70), y + int(h * 0.55)], 180, 360,
                   fill=P["navy"])
        d.rectangle([x + int(w * 0.22), y + int(h * 0.50), x + int(w * 0.78), y + int(h * 0.88)], fill="#f2ead2",
                    outline=P["line"])
        for i in range(4):
            cx = x + int(w * (0.28 + i * 0.15))
            d.rectangle([cx, y + int(h * 0.56), cx + 6, y + int(h * 0.84)], fill=P["navy"])
        d.text((x + int(w * 0.30), y + int(h * 0.88)), "7 / 28", font=F("DejaVuSans-Bold.ttf", 14), fill=P["ink"])
    elif key == "skyline":
        d.rectangle([x, y, x + w, y + h], fill="#dfe8ee")
        for i, (bx, bh) in enumerate([(0.05, 0.5), (0.25, 0.7), (0.48, 0.45), (0.66, 0.62), (0.84, 0.4)]):
            d.rectangle([x + int(w * bx), y + int(h * (0.9 - bh)), x + int(w * (bx + 0.13)), y + int(h * 0.9)],
                        fill="#5a6a7a")
        d.rectangle([x + int(w * 0.25), y + int(h * 0.12), x + int(w * 0.38), y + int(h * 0.22)], fill="#b3271e")
        d.text((x + 6, y + int(h * 0.90)), "24TH FORUM", font=F("DejaVuSans-Bold.ttf", 12), fill=P["ink"])
    elif key == "tents":
        d.rectangle([x, y, x + w, y + h], fill="#cfd8dc")
        for i, tx in enumerate([0.06, 0.36, 0.66]):
            tx0 = x + int(w * tx)
            d.polygon([(tx0, y + int(h * 0.78)), (tx0 + int(w * 0.13), y + int(h * 0.42)),
                       (tx0 + int(w * 0.26), y + int(h * 0.78))], fill="#f2ead2", outline=P["line"])
        for i in range(8):
            rx = x + int(w * (0.05 + i * 0.12))
            d.line([rx, y + int(h * 0.10), rx - 3, y + int(h * 0.28)], fill="#4a7a96", width=2)
        d.text((x + 6, y + int(h * 0.80)), "103,000 TENTS", font=F("DejaVuSans-Bold.ttf", 12), fill=P["ink"])

def tagchip(d, x, y, text, P):
    f = F("DejaVuSans-Bold.ttf", 10)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 12, y + 16], radius=3, fill=TAGC.get(text, "#555"))
    d.text((x + 6, y + 3), text, font=f, fill="white")
    return tw + 12

def draw_map(d, x, y, w, h, P, pins):
    d.rectangle([x, y, x + w, y + h], fill=P["mapsea"], outline=P["line"], width=1)
    land = P["mapland"]
    # rough continent blobs (stylised, not geographic precision)
    d.polygon([(x + 8, y + 30), (x + 70, y + 18), (x + 95, y + 40), (x + 80, y + 85), (x + 40, y + 95),
               (x + 12, y + 70)], fill=land)  # N America
    d.polygon([(x + 78, y + 92), (x + 105, y + 88), (x + 112, y + 115), (x + 88, y + 128)], fill=land)  # S America
    d.polygon([(x + 165, y + 28), (x + 195, y + 22), (x + 205, y + 48), (x + 185, y + 62),
               (x + 168, y + 52)], fill=land)  # Europe
    d.polygon([(x + 178, y + 62), (x + 205, y + 60), (x + 218, y + 90), (x + 200, y + 122),
               (x + 182, y + 100)], fill=land)  # Africa
    d.polygon([(x + 225, y + 25), (x + 300, y + 15), (x + 330, y + 45), (x + 300, y + 85),
               (x + 250, y + 80), (x + 228, y + 55)], fill=land)  # Asia
    d.polygon([(x + 315, y + 105), (x + 340, y + 100), (x + 348, y + 125), (x + 322, y + 130)], fill=land)  # Oceania
    f = F("DejaVuSans-Bold.ttf", 11)
    for n, px, py in pins:
        cx, cy = x + int(w * px), y + int(h * py)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill="#b3271e", outline="white", width=2)
        d.text((cx - 3, cy - 7), str(n), font=f, fill="white")

# ---------------------------------------------------------------- layouts
def masthead(d, P, count, regions, fields):
    d.rectangle([0, 0, W, 108], fill=P["navy"])
    d.text((16, 6), "THE WORLD ON ONE PAGE  ·  EVERY ITEM DATED  ·  NEWS OF SUNDAY, IN ANY TIME ZONE",
           font=F("DejaVuSans-Bold.ttf", 12), fill=P["gold"])
    d.text((16, 22), "Sunday 6 December 2026", font=F("DejaVuSerif-Bold.ttf", 48), fill="#f7f2e7")
    c1 = f"{count} DATED STORIES"
    c2 = f"6 CONTINENTS  ·  {regions} REGIONS  ·  {fields} FIELDS"
    d.text((W - 16 - d.textlength(c1, font=F("DejaVuSans-Bold.ttf", 14)), 26),
           c1, font=F("DejaVuSans-Bold.ttf", 14), fill="white")
    d.text((W - 16 - d.textlength(c2, font=F("DejaVuSans-Bold.ttf", 11)), 46),
           c2, font=F("DejaVuSans-Bold.ttf", 11), fill=P["gold"])
    d.text((16, 82), "Iran claims five tankers ablaze in Hormuz  ·  Eisenkot’s government deadline  ·  Gambia counts its marbles",
           font=F("DejaVuSans.ttf", 13), fill="#f7f2e7")

RAIL_SHORT = [("00:01", "IRGC claim"), ("03:00", "Gambia count"), ("05:28", "Amami quake"),
              ("13:00", "F1 finale"), ("21:00 ET", "Wall St opens"), ("24:00", "Eisenkot deadline")]

def rail(d, P, y):
    d.rectangle([0, y, W, y + 22], fill=P["ink"])
    x = 16
    d.text((x, y + 4), "SUNDAY IN UTC", font=F("DejaVuSans-Bold.ttf", 11), fill=P["gold"])
    x += 118
    f = F("DejaVuSans.ttf", 11)
    for t, ev in RAIL_SHORT:
        s = f"{t}  {ev}    ·    "
        d.text((x, y + 4), s, font=f, fill="white")
        x += d.textlength(s, font=f)

def numbers(d, P, y, h=52):
    cw = (W - 32) / 6
    fb, fl = F("DejaVuSerif-Bold.ttf", 25), F("DejaVuSans.ttf", 10)
    for i, (num, lab) in enumerate(NUMBERS):
        x = 16 + i * cw
        d.rectangle([x + 2, y + 4, x + cw - 2, y + h - 4], outline=P["line"], width=1, fill=P["cream"])
        d.text((x + 8, y + 6), num, font=fb, fill=P["red"])
        for j, ln in enumerate(wrap(d, lab, fl, cw - 16)):
            d.text((x + 8, y + 33 + j * 11), ln, font=fl, fill=P["ink"])

def region_chips(d, P, y):
    x = 16
    d.text((x, y + 3), "REGIONS:", font=F("DejaVuSans-Bold.ttf", 11), fill=P["ink"])
    x += 72
    for name, n in REGIONS:
        f = F("DejaVuSans-Bold.ttf", 11)
        s = f"{name} {n}"
        tw = d.textlength(s, font=f)
        d.rounded_rectangle([x, y, x + tw + 12, y + 18], radius=9, fill=P["teal"])
        d.text((x + 6, y + 3), s, font=f, fill="white")
        x += tw + 18
    return y + 24

def lead_card(d, P, x, y, w, h, story):
    n, region, status, head, body, why, src, key = story
    d.rectangle([x, y, x + w, y + h], outline=P["line"], width=1, fill="white")
    art(d, key, x + 6, y + 6, w - 12, 108, P)
    yy = y + 120
    d.text((x + 8, yy), f"{n}", font=F("DejaVuSans-Bold.ttf", 13), fill=P["red"])
    d.text((x + 26, yy), region, font=F("DejaVuSans-Bold.ttf", 10), fill=P["teal"])
    yy += 16
    for ln in wrap(d, head, F("DejaVuSerif-Bold.ttf", 18), w - 16)[:2]:
        d.text((x + 8, yy), ln, font=F("DejaVuSerif-Bold.ttf", 18), fill=P["ink"]); yy += 21
    yy += 2
    for ln in wrap(d, body, F("DejaVuSans.ttf", 11), w - 16)[:3]:
        d.text((x + 8, yy), ln, font=F("DejaVuSans.ttf", 11), fill=P["ink"]); yy += 14
    yy += 3
    for ln in wrap(d, "WHY IT MATTERS: " + why, F("DejaVuSans-Bold.ttf", 11), w - 16)[:2]:
        d.text((x + 8, yy), ln, font=F("DejaVuSans-Bold.ttf", 11), fill=P["red"]); yy += 14
    d.text((x + 8, y + h - 18), src, font=F("DejaVuSans.ttf", 10), fill="#555")
    tagchip(d, x + w - 86, y + h - 20, status, P)

def small_card(d, P, x, y, w, h, story):
    n, region, status, head, body, src, key = story
    d.rectangle([x, y, x + w, y + h], outline=P["line"], width=1, fill="white")
    art(d, key, x + 5, y + 5, w - 10, 52, P)
    yy = y + 62
    d.text((x + 6, yy), f"{n}", font=F("DejaVuSans-Bold.ttf", 11), fill=P["red"])
    d.text((x + 24, yy), region, font=F("DejaVuSans-Bold.ttf", 8), fill=P["teal"])
    yy += 13
    for ln in wrap(d, head, F("DejaVuSans-Bold.ttf", 13), w - 12)[:2]:
        d.text((x + 6, yy), ln, font=F("DejaVuSans-Bold.ttf", 13), fill=P["ink"]); yy += 15
    for ln in wrap(d, body, F("DejaVuSans.ttf", 10), w - 12)[:2]:
        d.text((x + 6, yy), ln, font=F("DejaVuSans.ttf", 10), fill=P["ink"]); yy += 12
    d.text((x + 6, y + h - 13), src, font=F("DejaVuSans.ttf", 9), fill="#555")
    tagchip(d, x + w - 74, y + h - 15, status, P)

def also_list(d, P, x, y, w, h, stories, cols=3):
    d.text((x, y), f"ALSO ON SUNDAY 6 DECEMBER — {len(stories)} MORE",
           font=F("DejaVuSans-Bold.ttf", 12), fill=P["ink"])
    per = (len(stories) + cols - 1) // cols
    f, fs = F("DejaVuSans.ttf", 10), F("DejaVuSans-Bold.ttf", 10)
    cw = w / cols
    for c in range(cols):
        yy = y + 18
        for n, place, txt, src in stories[c * per:(c + 1) * per]:
            d.text((x + c * cw, yy), f"{n}", font=fs, fill=P["red"])
            line = f"{place} — {txt} ({src})"
            for ln in wrap(d, line, f, cw - 24)[:2]:
                d.text((x + c * cw + 22, yy), ln, font=f, fill=P["ink"]); yy += 12
            yy += 3
    return y + 18 + per * 27

def footer(d, P, y, count):
    d.rectangle([0, y, W, y + 58], fill=P["navy"])
    d.text((16, y + 5), "DATE CHECK — big stories of 4–5 Dec, NOT Sunday news, so left out:",
           font=F("DejaVuSans-Bold.ttf", 11), fill=P["gold"])
    for j, ln in enumerate(wrap(d, DATECHECK, F("DejaVuSans.ttf", 10), W - 32)):
        d.text((16, y + 21 + j * 12), ln, font=F("DejaVuSans.ttf", 10), fill="#f7f2e7")
    d.text((16, y + 46), f"Every story above happened, was first reported, or is scheduled on Sunday 6 December 2026 (any time zone). "
           f"Sources: Reuters, AP, Al Jazeera, BBC, USGS, FIDE, F1, Nasdaq. All drawings are original.",
           font=F("DejaVuSans.ttf", 9), fill="#c9c2b2")

def layout_classic(P, leads, small, also, count):
    img = Image.new("RGB", (W, 1024), P["bg"])
    d = ImageDraw.Draw(img)
    masthead(d, P, count, 13, 11)
    rail(d, P, 108)
    numbers(d, P, 132)
    y = region_chips(d, P, 188)
    lw = (W - 32 - 16) / 3
    for i, st in enumerate(leads):
        lead_card(d, P, 16 + i * (lw + 8), y, lw, 272, st)
    y += 280
    sw = (W - 32 - 32) / 5
    for r in range(2):
        for c in range(5):
            small_card(d, P, 16 + c * (sw + 8), y + r * 140, sw, 140, small[r * 5 + c])
    y += 2 * 140 + 8
    d.text((16, y), "WHERE SUNDAY HAPPENED — pins = story nos.",
           font=F("DejaVuSans-Bold.ttf", 11), fill=P["ink"])
    pins = [(4, 0.48, 0.18), (5, 0.14, 0.42), (6, 0.64, 0.44), (7, 0.83, 0.28),
            (8, 0.76, 0.38), (10, 0.92, 0.80), (11, 0.70, 0.48), (3, 0.50, 0.62)]
    draw_map(d, 16, y + 16, 360, 150, P, pins)
    d.rectangle([16 + 250, y + 16 + 98, 16 + 360, y + 16 + 150], outline=P["line"], width=1, fill="#f7f2e7")
    d.text((16 + 256, y + 16 + 100), "MIDDLE EAST ZOOM", font=F("DejaVuSans-Bold.ttf", 8), fill=P["ink"])
    fz = F("DejaVuSans-Bold.ttf", 10)
    for k, (n, zx, zy) in enumerate([(1, 0.15, 0.55), (2, 0.45, 0.35), (9, 0.30, 0.55),
                                     (12, 0.70, 0.60), (13, 0.55, 0.75)]):
        cx, cy = 16 + 250 + int(110 * zx), y + 16 + 98 + int(52 * zy)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill="#b3271e", outline="white", width=2)
        d.text((cx - 3, cy - 6), str(n), font=fz, fill="white")
    also_list(d, P, 392, y, W - 408, 150, also, cols=3)
    footer(d, P, 1024 - 58, count)
    return img

def layout_compact(P, leads, small, also, count):
    img = Image.new("RGB", (W, 1024), P["bg"])
    d = ImageDraw.Draw(img)
    masthead(d, P, count, 13, 11)
    rail(d, P, 108)
    y = 138
    lw = (W - 32 - 16) / 3
    for i, st in enumerate(leads):
        lead_card(d, P, 16 + i * (lw + 8), y, lw, 280, st)
    y += 288
    sw = (W - 32 - 32) / 5
    for r in range(2):
        for c in range(5):
            small_card(d, P, 16 + c * (sw + 8), y + r * 140, sw, 140, small[r * 5 + c])
    y += 2 * 140 + 8
    also_list(d, P, 16, y, W - 32, 200, also, cols=3)
    footer(d, P, 1024 - 58, count)
    return img

def layout_poster(P, leads, small, also, count):
    img = Image.new("RGB", (W, 1024), P["bg"])
    d = ImageDraw.Draw(img)
    masthead(d, P, count, 13, 11)
    st = leads[0]
    d.rectangle([0, 108, W, 420], fill=P["navy"])
    art(d, "tanker", 16, 118, W - 32, 186, P)
    d.text((16, 312), "1  MIDDLE EAST · STRAIT OF HORMUZ", font=F("DejaVuSans-Bold.ttf", 12), fill=P["gold"])
    for j, ln in enumerate(wrap(d, st[3], F("DejaVuSerif-Bold.ttf", 30), W - 32)):
        d.text((16, 330 + j * 34), ln, font=F("DejaVuSerif-Bold.ttf", 30), fill="white")
    d.text((16, 398), st[4][:150] + "…", font=F("DejaVuSans.ttf", 12), fill="#d8d2c2")
    rail(d, P, 420)
    numbers(d, P, 444)
    y = 502
    lw = (W - 32 - 8) / 2
    lead_card(d, P, 16, y, lw, 208, leads[1])
    lead_card(d, P, 16 + lw + 8, y, lw, 208, leads[2])
    y += 216
    sw = (W - 32 - 32) / 5
    for c in range(5):
        small_card(d, P, 16 + c * (sw + 8), y, sw, 132, small[c])
    y += 140
    also_list(d, P, 16, y, W - 32, 120, also, cols=3)
    footer(d, P, 1024 - 58, count)
    return img

# variant id -> (palette, layout, lead order, density)
VARIANTS = {
 1: ("P1", "classic", (0, 1, 2), 33), 2: ("P2", "classic", (0, 1, 2), 33),
 3: ("P3", "classic", (0, 1, 2), 33), 4: ("P4", "classic", (0, 1, 2), 33),
 5: ("P5", "classic", (0, 1, 2), 33), 6: ("P1", "classic", (1, 0, 2), 33),
 7: ("P1", "classic", (2, 0, 1), 33), 8: ("P3", "classic", (1, 2, 0), 33),
 9: ("P2", "classic", (0, 1, 2), 30), 10: ("P2", "classic", (0, 1, 2), 36),
 11: ("P1", "classic", (0, 1, 2), 40), 12: ("P1", "compact", (0, 1, 2), 33),
 13: ("P3", "compact", (0, 1, 2), 33), 14: ("P1", "poster", (0, 1, 2), 33),
 15: ("P4", "poster", (0, 1, 2), 33),
}

def render(vid):
    pal, layout, order, count = VARIANTS[vid]
    P = PALETTES[pal]
    leads = [LEADS[i] for i in order]
    also = ALSO[:18] if layout == "classic" else (ALSO[:20] if layout == "compact" else ALSO[:12])
    count = 13 + len(also)
    fn = {"classic": layout_classic, "compact": layout_compact, "poster": layout_poster}[layout]
    return fn(P, leads, SMALL, also, count)

if __name__ == "__main__":
    vid = int(sys.argv[1]); out = sys.argv[2]
    img = render(vid)
    img.save(out, "PNG", optimize=True)
    print(vid, out, img.size)
