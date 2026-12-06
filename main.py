#!/usr/bin/env python3
"""news-image-20261206: draw one 1024x1024 infographic of the world news of
Sunday, 6 December 2026, and write it to /output/entry.png.

Pure Python 3 standard library only (no network, no fonts on disk): the PNG
is encoded by hand with zlib, and all text is drawn with a small 5x7 bitmap
font embedded below. The news data is embedded in STORIES, so both runs
produce byte-identical output.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 characters ('#' = ink, '.' = empty).
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "#  ##", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": (" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "a": ("     ", "     ", " ####", "    #", " ####", "#   #", " ####"),
    "b": ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#### "),
    "c": ("     ", "     ", " ####", "#    ", "#    ", "#    ", " ####"),
    "d": ("    #", "    #", " ####", "#   #", "#   #", "#   #", " ####"),
    "e": ("     ", "     ", " ### ", "#   #", "#####", "#    ", " ### "),
    "f": ("  ## ", " #   ", " #   ", "#### ", " #   ", " #   ", " #   "),
    "g": ("     ", " ####", "#   #", "#   #", " ####", "    #", " ### "),
    "h": ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    "i": ("     ", "  #  ", "     ", " ##  ", "  #  ", "  #  ", " ### "),
    "j": ("   # ", "     ", "  ## ", "   # ", "   # ", "   # ", " ##  "),
    "k": ("#    ", "#    ", "#  # ", "# #  ", "##   ", "# #  ", "#  # "),
    "l": (" ##  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "m": ("     ", "     ", "## # ", "# # #", "# # #", "# # #", "# # #"),
    "n": ("     ", "     ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    "o": ("     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "),
    "p": ("     ", "#### ", "#   #", "#   #", "#### ", "#    ", "#    "),
    "q": ("     ", " ####", "#   #", "#   #", " ####", "    #", "    #"),
    "r": ("     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "),
    "s": ("     ", "     ", " ####", "#    ", " ### ", "    #", "#### "),
    "t": (" #   ", " #   ", "#### ", " #   ", " #   ", " #   ", "  ## "),
    "u": ("     ", "     ", "#   #", "#   #", "#   #", "#  ##", " ## #"),
    "v": ("     ", "     ", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "w": ("     ", "     ", "#   #", "#   #", "# # #", "# # #", " # # "),
    "x": ("     ", "     ", "#   #", " # # ", "  #  ", " # # ", "#   #"),
    "y": ("     ", "     ", "#   #", "#   #", "#  ##", " ## #", "   # "),
    "z": ("     ", "     ", "#####", "   # ", "  #  ", " #   ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ":": ("     ", "     ", " ##  ", " ##  ", "     ", " ##  ", " ##  "),
    ";": ("     ", "     ", " ##  ", " ##  ", "     ", " ##  ", " #   "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "/": ("    #", "    #", "   # ", "   # ", "  #  ", " #   ", "#    "),
    "%": ("#   #", "#  # ", "   # ", "  #  ", " #   ", "#  # ", "#   #"),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    "&": (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    "*": ("     ", " # # ", "  #  ", "#####", "  #  ", " # # ", "     "),
    "#": ("# # #", "# # #", "#####", "# # #", "#####", "# # #", "# # #"),
    "@": (" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "),
    "_": ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    "[": (" ### ", " #   ", " #   ", " #   ", " #   ", " #   ", " ### "),
    "]": (" ### ", "   # ", "   # ", "   # ", "   # ", "   # ", " ### "),
    ">": ("#    ", " #   ", "  #  ", "   # ", "  #  ", " #   ", "#    "),
    "<": ("    #", "   # ", "  #  ", " #   ", "  #  ", "   # ", "    #"),
}


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = rgb

    def rect(self, x, y, w, h, rgb):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[base + (xx - x0) * 3: base + (xx - x0) * 3 + 3] = rgb

    def hline(self, x, y, w, rgb, t=1):
        self.rect(x, y, w, t, rgb)

    def vline(self, x, y, h, rgb, t=1):
        self.rect(x, y, t, h, rgb)

    def line(self, x0, y0, x1, y1, rgb, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, rgb)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, rgb):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, rgb)

    def ring(self, cx, cy, r, rgb, t=3):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d2 <= (r + t) ** 2:
                    self.set(xx, yy, rgb)

    def triangle(self, pts, rgb):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)), ((x1, y1), (x2, y2)), ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                self.rect(int(min(xs)), yy, int(max(xs)) - int(min(xs)) + 1, 1, rgb)


def text_w(s, scale):
    return len(s) * 6 * scale


def draw_text(cv, x, y, s, scale, rgb):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT["?"])
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == "#":
                    cv.rect(cx + c * scale, y + r * scale, scale, scale, rgb)
        cx += 6 * scale
    return cx


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def png_bytes(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    out = bytearray(b"\x89PNG\r\n\x1a\n")
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    comp = zlib.compress(bytes(raw), 9)
    out += chunk(b"IDAT", comp)
    out += chunk(b"IEND", b"")
    return bytes(out)


# ------------------------------------------------------------------ palette
PAPER = bytes((247, 243, 234))
NAVY = bytes((20, 33, 61))
GOLD = bytes((233, 196, 106))
INK = bytes((26, 26, 26))
BODY = bytes((68, 64, 58))
MUTED = bytes((120, 113, 100))
CARD = bytes((255, 255, 255))
BORDER = bytes((216, 210, 196))
TINT = bytes((240, 237, 230))
PALE_NUM = bytes((227, 222, 210))

# Six stories of Sunday 6 December 2026, each verified against news reports
# published that day (Reuters/AP via TBS News, Xinhua, The New York Times,
# ABC News via Meta's compliance report). Headlines are short on purpose:
# at scale 3 they must fit two lines inside a 344 px column.
STORIES = [
    {
        "num": "01", "kicker": "PAKISTAN - SECURITY", "color": (192, 86, 33),
        "icon": "mine",
        "headline": "8 HOSTAGES KILLED AT REKO DIQ MINE",
        "body": "Militants stormed Barrick's copper and gold mine. All seven "
                "attackers were killed, 1,300 staff evacuated, and work was suspended.",
    },
    {
        "num": "02", "kicker": "STRAIT OF HORMUZ - ENERGY", "color": (14, 116, 144),
        "icon": "tanker",
        "headline": "TANKERS ABLAZE IN STRAIT OF HORMUZ",
        "body": "Iran says five oil tankers caught fire after blasts in the vital "
                "waterway. A US F-16 went down nearby and its pilot was rescued.",
    },
    {
        "num": "03", "kicker": "GAZA - CONFLICT", "color": (155, 34, 38),
        "icon": "city",
        "headline": "ISRAEL SAYS HAMAS CHIEF KILLED",
        "body": "Israel says it targeted Hamas's military chief in Gaza. A strike "
                "on a Gaza City home killed four people and wounded nine.",
    },
    {
        "num": "04", "kicker": "UKRAINE - WAR", "color": (29, 78, 216),
        "icon": "dam",
        "headline": "12 KILLED AS RUSSIA HITS KANIV DAM",
        "body": "Russian drones and missiles killed 12 people and targeted the "
                "Kaniv dam, Kyiv says, in the latest barrage on power sites.",
    },
    {
        "num": "05", "kicker": "UNITED STATES - POLITICS", "color": (30, 58, 95),
        "icon": "capitol",
        "headline": "SCHUMER RETIRING IN 2028 AFTER 50 YEARS",
        "body": "The Senate's top Democrat will not seek re-election in 2028, "
                "closing a career in Congress of nearly half a century.",
    },
    {
        "num": "06", "kicker": "AUSTRALIA - TECHNOLOGY", "color": (45, 106, 79),
        "icon": "phone",
        "headline": "1.5M TEEN ACCOUNTS CUT IN AUSTRALIA",
        "body": "Meta says it barred 1,536,000 under-16 accounts in year one of "
                "the world's first teen social-media ban. Accounts, not children.",
    },
]


def b(rgb):
    return bytes(rgb)


def draw_icon(cv, kind, ix, iy, color):
    c = b(color)
    if kind == "mine":  # mountain with a mine entrance
        cv.triangle([(ix + 6, iy + 76), (ix + 42, iy + 12), (ix + 78, iy + 76)], c)
        cv.triangle([(ix + 34, iy + 26), (ix + 42, iy + 12), (ix + 50, iy + 26)], bytes((255, 255, 255)))
        cv.rect(ix + 32, iy + 58, 20, 18, bytes((20, 20, 20)))
        cv.circle(ix + 22, iy + 60, 3, GOLD)
        cv.circle(ix + 62, iy + 52, 3, GOLD)
        cv.circle(ix + 58, iy + 68, 3, GOLD)
    elif kind == "tanker":  # ship with containers, flame, waves
        cv.rect(ix + 10, iy + 46, 64, 20, c)
        cv.triangle([(ix + 74, iy + 46), (ix + 74, iy + 66), (ix + 58, iy + 66)], c)
        cv.rect(ix + 18, iy + 28, 13, 18, bytes((11, 80, 100)))
        cv.rect(ix + 33, iy + 28, 13, 18, bytes((11, 80, 100)))
        cv.rect(ix + 48, iy + 34, 13, 12, bytes((11, 80, 100)))
        cv.triangle([(ix + 38, iy + 28), (ix + 46, iy + 12), (ix + 54, iy + 28)], bytes((234, 88, 12)))
        cv.hline(ix + 6, iy + 72, 72, bytes((125, 180, 200)), 3)
        cv.hline(ix + 14, iy + 79, 56, bytes((125, 180, 200)), 3)
    elif kind == "city":  # two buildings, one damaged
        cv.rect(ix + 10, iy + 34, 24, 42, bytes((107, 114, 128)))
        cv.rect(ix + 40, iy + 18, 26, 58, c)
        cv.triangle([(ix + 40, iy + 18), (ix + 53, iy + 6), (ix + 66, iy + 18)], bytes((107, 114, 128)))
        for wy in (iy + 42, iy + 54, iy + 66):
            cv.rect(ix + 16, wy, 5, 5, GOLD)
            cv.rect(ix + 47, wy, 5, 5, GOLD)
        cv.circle(ix + 56, iy + 12, 3, bytes((180, 180, 180)))
        cv.circle(ix + 64, iy + 8, 2, bytes((180, 180, 180)))
    elif kind == "dam":  # dam wall, spillways, water
        cv.rect(ix + 8, iy + 36, 68, 26, c)
        for sx in (ix + 20, ix + 34, ix + 48, ix + 62):
            cv.vline(sx, iy + 36, 26, bytes((255, 255, 255)), 2)
        cv.hline(ix + 8, iy + 70, 68, bytes((125, 180, 200)), 3)
        cv.hline(ix + 16, iy + 77, 52, bytes((125, 180, 200)), 3)
        cv.circle(ix + 66, iy + 20, 7, GOLD)
    elif kind == "capitol":  # dome on columns
        cv.circle(ix + 42, iy + 46, 18, c)
        cv.rect(ix + 24, iy + 46, 36, 30, c)
        cv.rect(ix + 40, iy + 22, 4, 8, c)
        cv.circle(ix + 42, iy + 20, 3, c)
        for cx in (ix + 30, ix + 40, ix + 50):
            cv.vline(cx, iy + 52, 24, bytes((255, 255, 255)), 3)
        cv.rect(ix + 14, iy + 76, 56, 5, c)
    elif kind == "phone":  # phone crossed out
        cv.rect(ix + 26, iy + 10, 32, 62, c)
        cv.rect(ix + 31, iy + 16, 22, 44, bytes((255, 255, 255)))
        cv.rect(ix + 38, iy + 64, 8, 3, bytes((255, 255, 255)))
        cv.line(ix + 16, iy + 78, ix + 68, iy + 6, bytes((220, 38, 38)), 5)


def draw_card(cv, x, y, w, h, st):
    cv.rect(x, y, w, h, CARD)
    cv.rect(x, y, w, 1, BORDER)
    cv.rect(x, y + h - 1, w, 1, BORDER)
    cv.rect(x, y, 1, h, BORDER)
    cv.rect(x + w - 1, y, 1, h, BORDER)
    cv.rect(x, y, w, 6, b(st["color"]))
    # icon
    ix, iy = x + 18, y + 24
    cv.rect(ix, iy, 84, 84, TINT)
    draw_icon(cv, st["icon"], ix, iy, st["color"])
    # pale big number, bottom right (clear of the kicker and body text)
    draw_text(cv, x + w - 62, y + h - 54, st["num"], 3, PALE_NUM)
    # kicker
    draw_text(cv, x + 118, y + 28, st["kicker"], 2, b(st["color"]))
    # headline, up to 2 lines
    lines = wrap(st["headline"], 3, w - 118 - 18)
    hy = y + 54
    for ln in lines[:2]:
        draw_text(cv, x + 118, hy, ln, 3, INK)
        hy += 27
    # divider
    cv.hline(x + 118, y + 112, w - 118 - 18, BORDER, 1)
    # body
    by = y + 126
    for ln in wrap(st["body"], 2, w - 36)[:4]:
        draw_text(cv, x + 18, by, ln, 2, BODY)
        by += 20


def build():
    cv = Canvas(W, H, PAPER)
    # header
    cv.rect(0, 0, W, 150, NAVY)
    kicker = "THE WORLD IN ONE DAY"
    draw_text(cv, (W - text_w(kicker, 2)) // 2, 24, kicker, 2, GOLD)
    date = "SUNDAY, 6 DECEMBER 2026"
    draw_text(cv, (W - text_w(date, 5)) // 2, 50, date, 5, bytes((255, 255, 255)))
    sub = "Six stories that defined the day - from Balochistan to Canberra"
    draw_text(cv, (W - text_w(sub, 2)) // 2, 112, sub, 2, bytes((180, 190, 205)))
    cv.rect(0, 147, W, 3, GOLD)
    # cards: 2 columns x 3 rows
    cw, ch, gx, gy = 480, 262, 16, 16
    ox, oy = 24, 166
    for i, st in enumerate(STORIES):
        cx = ox + (i % 2) * (cw + gx)
        cy = oy + (i // 2) * (ch + gy)
        draw_card(cv, cx, cy, cw, ch, st)
    # footer
    foot = "Sources: Reuters - AP - The New York Times - Xinhua - ABC News"
    draw_text(cv, (W - text_w(foot, 2)) // 2, 998, foot, 2, MUTED)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
