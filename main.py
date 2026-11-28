"""Draw the front page of Saturday 28 November 2026 as a PNG.

Stdlib only (os, struct, zlib). No network, no files read at run time.
Everything is drawn from scratch: a hand-rolled 5x7 bitmap font and a
hand-rolled PNG encoder. Output is byte-identical across runs.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes: <output dir>/entry.png  (1024x1024, under 1 MiB)
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 229)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
RED = (179, 38, 30)
GOLD = (201, 162, 39)
GREEN = (30, 125, 50)
LGREEN = (226, 240, 226)
GREY = (110, 108, 100)
SKY = (214, 228, 240)
GROUND = (203, 184, 154)
SCHOOL = (232, 220, 200)
ROOF = (150, 60, 50)
ORANGE = (230, 120, 20)
YELLOW = (240, 200, 40)
SMOKE = (150, 148, 142)
WHITE = (250, 250, 248)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs. "#" is ink, "." is blank. Every glyph is 7 rows
# of 5 characters. Lowercase is folded to uppercase when drawing.

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ";": (".....", "..#..", ".....", ".....", ".....", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".###.", "#...#", "#..#.", ".#.#.", "#..#.", "#.#..", ".##.#"),
    "%": ("#...#", "#..#.", "....#", "...#.", "..#..", ".#...", "#...#"),
    "~": (".....", ".....", ".##.#", "#.#.#", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", ".....", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
}

BLANK = (".....", ".....", ".....", ".....", ".....", ".....", ".....")


def glyph(ch):
    return FONT.get(ch.upper(), BLANK)


# ---------------------------------------------------------------- canvas
px = bytearray(bytes(PAPER) * (W * H))


def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        px[o] = color[0]
        px[o + 1] = color[1]
        px[o + 2] = color[2]


def fill_rect(x, y, w, h, color):
    if w <= 0 or h <= 0:
        return
    x0 = max(x, 0)
    y0 = max(y, 0)
    x1 = min(x + w, W)
    y1 = min(y + h, H)
    if x0 >= x1 or y0 >= y1:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        px[o:o + len(row)] = row


def hline(x, y, w, color):
    fill_rect(x, y, w, 1, color)


def vline(x, y, h, color):
    fill_rect(x, y, 1, h, color)


def rect(x, y, w, h, color, t=1):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def line(x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_pixel(x0, y0, color)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def filled_circle(cx, cy, r, color):
    r2 = r * r
    for dy in range(-r, r + 1):
        dx = int((r2 - dy * dy) ** 0.5)
        hline(cx - dx, cy + dy, 2 * dx + 1, color)


def filled_triangle(x0, y0, x1, y1, x2, y2, color):
    pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    if ay == cy:
        return
    for y in range(ay, cy + 1):
        if y < by:
            t1 = (y - ay) / (by - ay) if by != ay else 0.0
            xa = ax + (bx - ax) * t1
        else:
            t1 = (y - by) / (cy - by) if cy != by else 0.0
            xa = bx + (cx - bx) * t1
        t2 = (y - ay) / (cy - ay)
        xb = ax + (cx - ax) * t2
        if xa > xb:
            xa, xb = xb, xa
        hline(int(xa), y, int(xb) - int(xa) + 1, color)


# fixed spike directions (dx, dy) of length ~100, so no trig is needed
SPIKES = ((100, 0), (92, 38), (71, 71), (38, 92), (0, 100), (-38, 92),
          (-71, 71), (-92, 38), (-100, 0), (-92, -38), (-71, -71),
          (-38, -92), (0, -100), (38, -92), (71, -71), (92, -38))


def starburst(cx, cy, r, color):
    n = len(SPIKES)
    for i in range(n):
        dx, dy = SPIKES[i]
        qx, qy = SPIKES[(i + 1) % n]
        mx = (dx + qx) // 2
        my = (dy + qy) // 2
        filled_triangle(cx + mx * r // 220, cy + my * r // 220,
                        cx + dx * r // 100, cy + dy * r // 100,
                        cx + qx * r // 220, cy + qy * r // 220, color)
    filled_circle(cx, cy, r // 2, color)


# ---------------------------------------------------------------- text
def draw_char(ch, x, y, s, color):
    g = glyph(ch)
    for r in range(7):
        row = g[r]
        for c in range(5):
            if row[c] == "#":
                fill_rect(x + c * s, y + r * s, s, s, color)


def draw_text(text, x, y, s, color):
    cx = x
    for ch in text:
        draw_char(ch, cx, y, s, color)
        cx += 6 * s
    return cx


def text_w(text, s):
    return len(text) * 6 * s


def wrap(text, max_w, s):
    per = max(1, max_w // (6 * s))
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= per:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(text, x, y, max_w, s, color, pitch=None):
    if pitch is None:
        pitch = 7 * s + 6
    for ln in wrap(text, max_w, s):
        draw_text(ln, x, y, s, color)
        y += pitch
    return y


def centered(text, y, s, color):
    x = (W - text_w(text, s)) // 2
    draw_text(text, x, y, s, color)
    return x


# ---------------------------------------------------------------- scenes
def draw_school_scene(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    rect(x, y, w, h, INK, 3)
    fill_rect(x + 3, y + h - 38, w - 6, 35, GROUND)
    # school building
    bx = x + 70
    by = y + h - 108
    fill_rect(bx, by, 190, 70, SCHOOL)
    rect(bx, by, 190, 70, INK, 2)
    filled_triangle(bx - 12, by, bx + 95, by - 34, bx + 202, by, ROOF)
    fill_rect(bx + 84, by + 38, 24, 32, INK)
    for wx in (bx + 18, bx + 78, bx + 138):
        fill_rect(wx, by + 14, 26, 20, NAVY)
    # flag pole and flag
    vline(bx + 95, by - 62, 30, INK)
    filled_triangle(bx + 95, by - 62, bx + 95, by - 48, bx + 122, by - 55, RED)
    # explosion burst over the roof, right side
    ex = x + w - 110
    ey = y + 58
    starburst(ex, ey, 52, ORANGE)
    starburst(ex, ey, 34, YELLOW)
    filled_circle(ex - 52, ey - 30, 14, SMOKE)
    filled_circle(ex + 44, ey - 38, 11, SMOKE)
    filled_circle(ex + 58, ey + 6, 9, SMOKE)
    # scattered debris
    for dx, dy in ((-70, -58), (-44, -70), (30, -64), (66, -52), (-84, -20)):
        fill_rect(ex + dx, ey + dy, 5, 5, INK)


def draw_ballot_box(x, y, s):
    # ballot box with a paper slip going in
    fill_rect(x + 8, y + 26, 84, 52, WHITE)
    rect(x + 8, y + 26, 84, 52, INK, 2)
    fill_rect(x + 30, y + 22, 40, 6, INK)
    fill_rect(x + 34, y - 6, 32, 28, PAPER)
    rect(x + 34, y - 6, 32, 28, INK, 2)
    line(x + 40, y + 4, x + 48, y + 12, RED)
    line(x + 48, y + 12, x + 62, y - 2, RED)
    draw_text("VOTE", x + 28, y + 44, 2, NAVY)


def draw_check_seal(x, y):
    filled_circle(x + 42, y + 34, 34, LGREEN)
    line(x + 20, y + 36, x + 36, y + 52, GREEN)
    line(x + 36, y + 52, x + 66, y + 16, GREEN)
    line(x + 21, y + 34, x + 37, y + 50, GREEN)
    line(x + 37, y + 50, x + 65, y + 14, GREEN)


def draw_drone(x, y):
    # simple quadcopter seen from the side
    fill_rect(x + 40, y + 30, 60, 18, INK)
    fill_rect(x + 62, y + 34, 16, 10, RED)
    for ax, ay in ((x + 8, y + 18), (x + 132, y + 18),
                   (x + 8, y + 48), (x + 132, y + 48)):
        line(x + 40, y + 39, ax, ay, INK)
        line(x + 100, y + 39, ax, ay, INK)
        filled_circle(ax, ay, 5, INK)
        hline(ax - 16, ay - 4, 32, GREY)
    line(x + 70, y + 48, x + 70, y + 62, INK)
    filled_circle(x + 70, y + 64, 4, RED)


# ---------------------------------------------------------------- page
def draw_page():
    fill_rect(0, 0, W, H, PAPER)
    fill_rect(0, 0, W, 7, NAVY)

    # masthead
    fill_rect(0, 8, W, 112, NAVY)
    draw_text("THE WORLD TODAY", 287, 24, 5, WHITE)
    centered("SATURDAY, 28 NOVEMBER 2026", 72, 3, GOLD)
    centered("ONE DAY'S WORLD NEWS IN ONE PICTURE", 98, 2, (216, 216, 216))
    fill_rect(0, 122, W, 4, GOLD)

    # ---- lead story: Kunar school blast
    draw_text("KUNAR, AFGHANISTAN", 24, 140, 2, RED)
    draw_text("SCHOOL BLAST KILLS 10 IN KUNAR", 24, 164, 4, INK)
    draw_text("MOST OF THEM PUPILS AS DEPOT BESIDE SCHOOL BLOWS UP",
              24, 196, 2, INK)
    draw_school_scene(24, 220, 472, 172)
    para("A depot storing mining explosives blew up beside a primary "
         "and middle school in Asadabad on Saturday morning. Officials "
         "blame negligence at the depot.",
         520, 224, 480, 2, INK)
    draw_text("10 KILLED, 110 HURT", 520, 352, 3, RED)

    hline(24, 404, 976, INK)

    # ---- row two: Taiwan and Victoria
    draw_text("TAIPEI, TAIWAN", 24, 416, 2, RED)
    draw_text("TAIWAN VOTES: KMT HOLDS", 24, 440, 3, INK)
    draw_text("NUCLEAR VOTE PASSES", 24, 467, 3, INK)
    para("KMT takes 11 of 22 mayoral races, DPP 10. Nuclear vote "
         "passes, 7.4m yes to 4.6m no.",
         24, 496, 472, 2, INK, pitch=18)
    draw_ballot_box(24, 552, 1)

    draw_text("MELBOURNE, AUSTRALIA", 528, 416, 2, RED)
    draw_text("LABOR OUT IN VICTORIA", 528, 440, 3, INK)
    draw_text("AFTER 12 YEARS", 528, 467, 3, INK)
    para("Jess Wilson, 36, is the first elected female premier. "
         "Ben Carroll loses his seat.",
         528, 496, 472, 2, INK, pitch=18)
    draw_check_seal(528, 552)

    hline(24, 632, 976, INK)

    # ---- row three: Ukraine
    draw_text("KYIV AND MOSCOW", 24, 644, 2, RED)
    para("DRONE WAR RAGES AS KYIV OFFERS BLACK SEA TRUCE",
         24, 668, 700, 3, INK)
    para("Russia says it downed 1,246 Ukrainian drones overnight; "
         "Ukraine hit oil sites deep inside Russia. Kyiv's Black Sea "
         "ceasefire offer, to keep grain moving, awaits Moscow's reply.",
         24, 720, 700, 2, INK, pitch=18)
    draw_drone(800, 672)

    # ---- markets strip
    fill_rect(16, 800, 992, 68, LGREEN)
    rect(16, 800, 992, 68, GREEN, 2)
    draw_text("MARKETS REBOUND", 32, 812, 3, GREEN)
    nums = ["S&P 500 +1.6%", "NASDAQ +2.3%", "SHANGHAI +3.7%",
            "BRENT ~$91"]
    nx = 32
    for item in nums:
        filled_triangle(nx, 850, nx + 6, 838, nx + 12, 850, GREEN)
        draw_text(item, nx + 18, 838, 2, INK)
        nx += 18 + text_w(item, 2) + 56

    # ---- in brief
    rect(16, 880, 992, 104, INK, 2)
    draw_text("IN BRIEF", 32, 888, 2, RED)
    briefs = [
        "SPAIN votes on Sunday in a snap general election.",
        "RIYADH: Saudi defences down a Houthi cruise missile.",
        "GAZA: Israeli strike kills two MSF clinic guards.",
        "KENYA: Cult leader guilty over 123 follower deaths.",
    ]
    by = 912
    for b in briefs:
        draw_text("- " + b, 32, by, 2, INK)
        by += 18

    # ---- footer
    centered("AS REPORTED ON 28 NOVEMBER 2026. SOURCES: AP, REUTERS, "
             "AFP, TAIWAN CEC, ABC.", 992, 2, GREY)


# ---------------------------------------------------------------- png
def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw_page()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
