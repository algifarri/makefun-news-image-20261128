#!/usr/bin/env python3
"""News-image entry for Saturday 28 November 2026.

Draws a one-page newspaper front page that sums up the day's world news
and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Pure standard library: the picture is rasterised into an RGB buffer and
encoded as PNG with zlib. No network, no files read, no fonts on disk:
lettering comes from a small 5x7 bitmap font stored as integer bitmasks.
Every word and number on the page is fixed in this file, so two runs
produce byte-identical output.

Stories (all reported on 28 Nov 2026):
- Kunar, Afghanistan: blast at a mining-explosives depot beside a middle
  school kills 7 students, injures ~99 (AP / Reuters).
- Taiwan: local elections in 22 cities and counties; KMT holds Taipei,
  DPP wins 9 of 22; nuclear-power referendum passes; China sends
  33 warplanes and 8 warships around the island (AP).
- Victoria, Australia: Labor loses state election after 12 years;
  Liberal Jess Wilson becomes first popularly elected female premier.
- Russia-Ukraine: Moscow claims 1,246 Ukrainian drones downed
  overnight; Kyiv offers a Black Sea ceasefire.
- In brief: Spain votes Sunday in a snap election; Houthi missile
  intercepted over Riyadh; Israeli strike kills 2 MSF staff in Gaza;
  Kenyan cult leader convicted over 123 deaths; markets rebound.
"""

import os
import struct
import zlib

PW, PH = 1024, 1024

# --- palette ---------------------------------------------------------------
C = {
    "paper": (247, 242, 230),
    "ink": (24, 24, 24),
    "navy": (18, 34, 66),
    "night": (12, 20, 44),
    "night2": (20, 34, 66),
    "red": (178, 34, 26),
    "amber": (232, 122, 20),
    "gold": (238, 178, 32),
    "smoke": (126, 126, 122),
    "grey": (96, 96, 94),
    "pale": (206, 204, 196),
    "steel": (148, 156, 168),
    "teal": (22, 118, 108),
    "white": (255, 255, 255),
    "dusk": (122, 62, 92),
    "sky": (176, 196, 214),
    "dark": (14, 14, 16),
    "green": (46, 110, 62),
    "cream": (233, 229, 219),
}

# --- 5x7 bitmap font -------------------------------------------------------
# Each glyph is 7 rows; each row is a 5-bit integer, bit 4 = leftmost pixel.
GLYPHS = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31),
    "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 12, 2, 4),
    ":": (0, 12, 12, 0, 12, 12, 0),
    "-": (0, 0, 0, 14, 0, 0, 0),
    "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 6, 4, 0, 4),
    "'": (4, 4, 8, 0, 0, 0, 0),
    "/": (1, 2, 2, 4, 8, 8, 16),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "%": (25, 26, 2, 4, 8, 11, 19),
    "+": (0, 4, 4, 14, 4, 4, 0),
    "&": (12, 18, 20, 8, 21, 18, 13),
    "=": (0, 0, 31, 0, 31, 0, 0),
    '"': (10, 10, 0, 0, 0, 0, 0),
    "$": (4, 15, 20, 14, 5, 30, 4),
    "*": (0, 4, 21, 14, 21, 4, 0),
}

# --- raster buffer -----------------------------------------------------------
PIX = bytearray(PW * PH * 3)
_CLIP = [0, 0, PW - 1, PH - 1]


def set_clip(x0, y0, x1, y1):
    _CLIP[0], _CLIP[1], _CLIP[2], _CLIP[3] = x0, y0, x1, y1


def clear_clip():
    _CLIP[0], _CLIP[1], _CLIP[2], _CLIP[3] = 0, 0, PW - 1, PH - 1


def dot(x, y, colour):
    if _CLIP[0] <= x <= _CLIP[2] and _CLIP[1] <= y <= _CLIP[3]:
        if 0 <= x < PW and 0 <= y < PH:
            i = (y * PW + x) * 3
            PIX[i], PIX[i + 1], PIX[i + 2] = colour


def box(x, y, w, h, colour):
    for yy in range(y, y + h):
        base = (yy * PW + x) * 3
        for xx in range(w):
            i = base + xx * 3
            PIX[i], PIX[i + 1], PIX[i + 2] = colour


def hline(x0, x1, y, colour):
    for x in range(x0, x1 + 1):
        dot(x, y, colour)


def vline(x, y0, y1, colour):
    for y in range(y0, y1 + 1):
        dot(x, y, colour)


def seg(x0, y0, x1, y1, colour):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        dot(x0, y0, colour)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def disc(cx, cy, r, colour):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                dot(x, y, colour)


def circ(cx, cy, r, colour, thick=3):
    for y in range(cy - r - thick, cy + r + thick + 1):
        for x in range(cx - r - thick, cx + r + thick + 1):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if r - thick <= d <= r:
                dot(x, y, colour)


def ellipse(cx, cy, rx, ry, colour):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if v <= 1.0:
                dot(x, y, colour)


def tri(x0, y0, x1, y1, x2, y2, colour):
    pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    for y in range(ay, cy + 1):
        if y < by:
            t = (y - ay) / max(1, by - ay)
            xa = ax + (bx - ax) * t
        else:
            xa = bx
        t = (y - ay) / max(1, cy - ay)
        xb = ax + (cx - ax) * t
        for x in range(int(min(xa, xb)), int(max(xa, xb)) + 1):
            dot(x, y, colour)


# --- lettering ----------------------------------------------------------------
def glyph_rows(ch):
    return GLYPHS.get(ch.upper(), GLYPHS[" "])


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def write_text(s, x, y, scale, colour):
    cx = x
    for ch in s:
        rows = glyph_rows(ch)
        for r in range(7):
            bits = rows[r]
            for col in range(5):
                if bits & (16 >> col):
                    box(cx + col * scale, y + r * scale, scale, scale, colour)
        cx += 6 * scale
    return cx


def centred_text(s, y, scale, colour, x0=0, x1=PW):
    write_text(s, x0 + (x1 - x0 - text_width(s, scale)) // 2, y, scale, colour)


def wrap_lines(s, scale, max_w):
    out, cur = [], ""
    for word in s.split(" "):
        trial = (cur + " " + word).strip()
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def paragraph(lines, x, y, scale, colour, leading=6):
    for ln in lines:
        write_text(ln, x, y, scale, colour)
        y += 7 * scale + leading
    return y


# --- the front page -----------------------------------------------------------

def masthead():
    box(0, 0, PW, 92, C["navy"])
    box(0, 92, PW, 5, C["red"])
    centred_text("THE WORLD IN ONE PICTURE", 20, 5, C["white"])
    centred_text("MARKETS REBOUND: S&P +1.6% - SHANGHAI +3.7% - BRENT $91",
                 66, 2, C["gold"])
    centred_text("SATURDAY, 28 NOVEMBER 2026", 108, 3, C["ink"])
    hline(32, 991, 140, C["ink"])
    hline(32, 991, 144, C["ink"])


def hero_kunar():
    x0, y0, x1, y1 = 32, 156, 992, 496
    box(x0, y0, x1 - x0, y1 - y0, C["night"])
    # stars
    for (sx, sy) in [(90, 180), (210, 205), (420, 178), (620, 196),
                     (760, 182), (920, 210), (540, 220), (330, 232),
                     (150, 250), (860, 240), (470, 190), (700, 230)]:
        dot(sx, sy, C["white"])
        dot(sx + 1, sy, C["white"])
    # moon
    disc(880, 210, 26, C["pale"])
    disc(872, 204, 22, C["night"])
    # mountain ridge
    for (mx, my) in [(60, 330), (140, 300), (220, 340), (320, 310),
                     (420, 345), (520, 315), (620, 340)]:
        tri(mx - 70, 380, mx, my, mx + 70, 380, C["night2"])
    set_clip(x0, y0, x1 - 1, y1 - 1)
    # blast glow over the depot beside the school
    disc(700, 420, 190, (96, 38, 14))
    disc(700, 420, 130, (150, 62, 16))
    disc(700, 420, 78, C["amber"])
    disc(700, 420, 42, C["gold"])
    disc(700, 420, 18, C["white"])
    clear_clip()
    # school building, left of the blast
    box(120, 330, 220, 130, C["cream"])
    box(120, 318, 220, 12, C["red"])
    box(230, 318, 10, 12, C["ink"])
    for wx in (140, 180, 220, 260, 300):
        box(wx, 348, 22, 26, C["gold"])
        box(wx, 388, 22, 26, C["night2"])
    box(212, 420, 36, 40, C["dark"])
    # depot shed beside the school, catching fire
    box(420, 390, 130, 70, C["dark"])
    tri(420, 390, 485, 356, 550, 390, C["red"])
    box(440, 408, 20, 18, C["amber"])
    box(500, 408, 20, 18, C["amber"])
    # blast rays
    for (rx, ry) in [(700, 290), (800, 350), (610, 330), (770, 450),
                     (630, 440), (700, 470)]:
        seg(700, 420, rx, ry, C["gold"])
    # smoke curling over the site
    for (sx, sy, sr) in [(620, 300, 30), (680, 268, 36), (750, 288, 28),
                         (580, 322, 22), (800, 330, 20)]:
        disc(sx, sy, sr, C["smoke"])
        disc(sx + 10, sy - 8, sr // 2, (158, 158, 154))
    # debris and sparks
    for (dx, dy) in [(560, 380), (830, 360), (760, 470), (600, 450),
                     (840, 420), (520, 340)]:
        disc(dx, dy, 4, C["gold"])
        disc(dx, dy, 2, C["white"])
    # ground line and caption strip
    hline(x0, x1 - 1, 460, C["dark"])
    box(x0, y1 - 34, x1 - x0, 34, C["dark"])
    write_text("KUNAR, AFGHANISTAN - BLAST BESIDE A SCHOOL",
               x0 + 14, y1 - 26, 2, C["white"])


def headline_block():
    write_text("BLAST BESIDE A SCHOOL", 32, 512, 7, C["ink"])
    write_text("7 STUDENTS KILLED", 32, 574, 7, C["red"])
    write_text("99 HURT AS MINING EXPLOSIVES DEPOT BLOWS UP",
               32, 636, 3, C["ink"])
    write_text("OFFICIALS BLAME NEGLIGENCE AT DEPOT NEAR ASADABAD",
               32, 668, 3, C["grey"])
    hline(32, 991, 700, C["ink"])


def panel_frame(x, y, w, h, accent):
    box(x, y, w, h, C["cream"])
    box(x, y, w, 6, accent)
    box(x, y, w, 2, C["ink"])


def panel_taiwan(x, y, w, h):
    panel_frame(x, y, w, h, C["teal"])
    # sky with two jets crossing over the island
    box(x + 8, y + 14, w - 16, 62, C["sky"])
    for (jx, jy, s) in [(x + 60, y + 34, 1), (x + 210, y + 26, -1)]:
        box(jx - 18, jy - 3, 36, 6, C["dark"])
        tri(jx + 18 * s, jy - 3, jx + 30 * s, jy, jx + 18 * s, jy + 3,
            C["dark"])
        box(jx - 4, jy - 12, 8, 24, C["dark"])
        seg(jx - 30, jy, jx - 52, jy + 6, C["steel"])
        seg(jx - 30, jy, jx - 52, jy - 6, C["steel"])
    # ballot box with a ballot going in
    box(x + 118, y + 40, 74, 40, C["navy"])
    box(x + 112, y + 32, 86, 10, C["red"])
    box(x + 148, y + 34, 14, 6, C["white"])
    box(x + 128, y + 52, 54, 22, C["white"])
    write_text("VOTE", x + 136, y + 56, 2, C["navy"])
    hline(x + 8, x + w - 9, y + 102, C["ink"])
    paragraph(wrap_lines("TAIWAN VOTES", 3, w - 24),
              x + 12, y + 108, 3, C["ink"], leading=3)
    paragraph(wrap_lines("KMT HOLDS TAIPEI; NUCLEAR VOTE PASSES",
                         2, w - 24), x + 12, y + 158, 2, C["grey"], leading=4)


def panel_victoria(x, y, w, h):
    panel_frame(x, y, w, h, C["red"])
    # parliament dome over a rising sun, ballot slip below
    box(x + 8, y + 14, w - 16, 62, C["gold"])
    disc(x + 150, y + 62, 18, C["amber"])
    tri(x + 90, y + 76, x + 150, y + 30, x + 210, y + 76, C["navy"])
    box(x + 96, y + 60, 108, 16, C["navy"])
    box(x + 130, y + 52, 8, 10, C["white"])
    box(x + 146, y + 52, 8, 10, C["white"])
    box(x + 162, y + 52, 8, 10, C["white"])
    # ballot slip with a tick
    box(x + 236, y + 24, 52, 34, C["white"])
    seg(x + 244, y + 42, x + 254, y + 52, C["green"])
    seg(x + 254, y + 52, x + 276, y + 30, C["green"])
    hline(x + 8, x + w - 9, y + 102, C["ink"])
    paragraph(wrap_lines("VICTORIA TURNS", 3, w - 24),
              x + 12, y + 108, 3, C["ink"], leading=3)
    paragraph(wrap_lines("LABOR OUT AFTER 12 YEARS; WILSON WINS",
                         2, w - 24), x + 12, y + 158, 2, C["grey"], leading=4)


def panel_drones(x, y, w, h):
    panel_frame(x, y, w, h, C["amber"])
    # night sky, radar dish and three drones with dotted trails
    box(x + 8, y + 14, w - 16, 62, C["night"])
    for (sx, sy) in [(x + 40, y + 26), (x + 120, y + 20), (x + 250, y + 30),
                     (x + 280, y + 22), (x + 180, y + 28)]:
        dot(sx, sy, C["white"])
    # radar dish
    seg(x + 60, y + 76, x + 60, y + 40, C["steel"])
    tri(x + 40, y + 44, x + 60, y + 30, x + 80, y + 44, C["steel"])
    disc(x + 60, y + 40, 8, C["steel"])
    for (dx, dy, tx, ty) in [(x + 150, y + 30, x + 120, y + 52),
                             (x + 210, y + 22, x + 180, y + 46),
                             (x + 260, y + 38, x + 230, y + 58)]:
        for k in range(6):
            dot(tx + (dx - tx) * k // 6, ty + (dy - ty) * k // 6, C["steel"])
        box(dx - 15, dy - 2, 30, 5, C["white"])
        box(dx - 3, dy - 8, 6, 16, C["white"])
        box(dx - 17, dy - 10, 3, 3, C["red"])
        box(dx + 14, dy - 10, 3, 3, C["red"])
        box(dx - 17, dy + 7, 3, 3, C["red"])
        box(dx + 14, dy + 7, 3, 3, C["red"])
    hline(x + 8, x + w - 9, y + 102, C["ink"])
    paragraph(wrap_lines("DRONE WAR", 3, w - 24),
              x + 12, y + 108, 3, C["ink"], leading=3)
    paragraph(wrap_lines("1,246 DRONES 'DOWNED' - KYIV OFFERS CEASEFIRE",
                         2, w - 24), x + 12, y + 158, 2, C["grey"], leading=4)


def brief_strip():
    y = 916
    write_text("IN BRIEF", 32, y, 4, C["red"])
    hline(32, 991, y + 34, C["ink"])
    items = [
        ("SPAIN -", "VOTES SUNDAY, RIGHT LEADS POLLS"),
        ("RIYADH -", "HOUTHI MISSILE SHOT DOWN"),
        ("GAZA -", "2 MSF STAFF KILLED IN STRIKE"),
        ("KENYA -", "CULT LEADER GUILTY, 123 DEAD"),
    ]
    for i, (kick, body) in enumerate(items):
        x = 32 + (i % 2) * 480
        yy = y + 44 + (i // 2) * 28
        write_text(kick, x, yy, 2, C["red"])
        write_text(body, x + text_width(kick + " ", 2), yy, 2, C["ink"])
    hline(32, 991, 1012, C["ink"])


# --- PNG encoding ---------------------------------------------------------------

def png_chunk(kind, payload):
    out = struct.pack(">I", len(payload)) + kind + payload
    out += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    return out


def save_png(path):
    raw = bytearray()
    for y in range(PH):
        raw.append(0)
        raw += PIX[y * PW * 3:(y + 1) * PW * 3]
    ihdr = struct.pack(">IIBBBBB", PW, PH, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += png_chunk(b"IHDR", ihdr)
    blob += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(blob)
    return len(blob)


def main():
    box(0, 0, PW, PH, C["paper"])
    masthead()
    hero_kunar()
    headline_block()
    panel_taiwan(32, 708, 309, 192)
    panel_victoria(357, 708, 309, 192)
    panel_drones(682, 708, 309, 192)
    brief_strip()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    size = save_png(os.path.join(out, "entry.png"))
    print(f"wrote {os.path.join(out, 'entry.png')} ({PW}x{PH}, {size} bytes)")


if __name__ == "__main__":
    main()
