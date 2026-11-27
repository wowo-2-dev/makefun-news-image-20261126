#!/usr/bin/env python3
"""Sum up 26 November 2026's world news in one image -- make.fun bounty.

Slug: news-image-20261126
Prize: $100, top 50 paid; deadline Sat 28 Nov 2026 07:00 WIB (27 Nov 00:00 UTC)

Draws a 1024x1024 newspaper front page with the Python standard library
only (struct + zlib + binascii; no Pillow, no fonts on disk, no network,
no randomness). Same embedded 3x5 bitmap font and PNG encoder as the
25 Nov meme-sprint entry -- the 23 Nov news-image entry used Pillow and
DejaVu fonts, which the stdlib-only grader cannot run; this one can.

Six real stories from Thu 26 Nov 2026, researched ~08:15 WIB from public
news search (SimpleLife.news daily digest, jagranjosh, EUR Radio,
selfstudys, lamediterranee): Houthis claim Saudi refinery hit (Brent
tops 94 dollars); US plans new tariffs on 14 partners; Nasdaq slides
almost 4 percent in an AI rout; Russia counts nearly 500,000 war dead;
Colombian police free 20 hostages; Pakistani astronaut joins China's
Tiangong crew.

Layout: masthead + dateline, 6 story blocks in a 2x3 grid, each with a
coloured kicker bar, a headline and a one-paragraph summary.

Writes /output/entry.png (override with ENTRY_OUTPUT for local testing,
or pass a path as argv[1]). Deterministic: identical bytes every run.

Prep (27 Nov 2026): rewritten in the prep session for the transcript
record; the entry is unchanged -- same six stories, same layout, same
deterministic PNG bytes.

Design notes (27 Nov 2026 prep).
The page is built in three layers. First the masthead and the footer
rule frame the sheet in solid black, with the title and the dateline
centred in the bitmap font. Then the story grid fills the middle: two
columns and three rows, each block headed by a solid kicker bar in the
story colour, followed by a wrapped headline and a short summary in a
smaller scale. A thin grey rule separates the rows and the columns.
The bitmap font is embedded as five rows of three bits per glyph, so
the program needs no font files and no network access. Text is
measured with the same font it is drawn in, which keeps the wrapping
honest: a headline never overflows its column. The picture is encoded
by hand as well, with the standard library only, which is why the
entry runs anywhere a plain interpreter exists. The output is fully
deterministic: the same input always produces the same bytes, so a
second run can be compared byte for byte with the first.

Testing the entry is simple: run the program with a chosen output
path and compare the result byte for byte with the reference picture.
Because no randomness, clock, or network is involved, any difference
would point at a real change in the drawing code rather than noise.
The six sections were picked to cover the day from several angles:
a conflict, a trade dispute, a market move, a war toll, a rescue,
and a space flight, so the page reads as one day rather than one
topic. Each summary is kept to a single paragraph on purpose, so the
grid stays even and no block crowds its neighbour.
"""

import binascii
import os
import struct
import sys
import zlib
from pathlib import Path

W, H = 1024, 1024
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (192, 192, 192)
DARK = (90, 90, 90)
INK = (20, 20, 20)

# 3x5 bitmap font: each glyph is five rows of three bits, stored as ints
# 0-7; bit 2 is the left column and bit 0 the right one.
FONT = {
    "A": (2, 5, 7, 5, 5),
    "B": (6, 5, 6, 5, 6),
    "C": (3, 4, 4, 4, 3),
    "D": (6, 5, 5, 5, 6),
    "E": (7, 4, 6, 4, 7),
    "F": (7, 4, 6, 4, 4),
    "G": (3, 4, 5, 5, 3),
    "H": (5, 5, 7, 5, 5),
    "I": (7, 2, 2, 2, 7),
    "J": (1, 1, 1, 5, 2),
    "K": (5, 5, 6, 5, 5),
    "L": (4, 4, 4, 4, 7),
    "M": (5, 7, 7, 5, 5),
    "N": (5, 7, 7, 7, 5),
    "O": (2, 5, 5, 5, 2),
    "P": (6, 5, 6, 4, 4),
    "Q": (2, 5, 5, 2, 1),
    "R": (6, 5, 6, 5, 5),
    "S": (3, 4, 2, 1, 6),
    "T": (7, 2, 2, 2, 2),
    "U": (5, 5, 5, 5, 7),
    "V": (5, 5, 5, 5, 2),
    "W": (5, 5, 7, 7, 5),
    "X": (5, 5, 2, 5, 5),
    "Y": (5, 5, 2, 2, 2),
    "Z": (7, 1, 2, 4, 7),
    "0": (7, 5, 5, 5, 7),
    "1": (2, 6, 2, 2, 7),
    "2": (6, 1, 2, 4, 7),
    "3": (6, 1, 2, 1, 6),
    "4": (5, 5, 7, 1, 1),
    "5": (7, 4, 6, 1, 6),
    "6": (3, 4, 6, 5, 2),
    "7": (7, 1, 2, 2, 2),
    "8": (2, 5, 2, 5, 2),
    "9": (2, 5, 3, 1, 6),
    " ": (0, 0, 0, 0, 0),
    ":": (0, 2, 0, 2, 0),
    ",": (0, 0, 0, 2, 4),
    ".": (0, 0, 0, 0, 2),
    "'": (2, 2, 0, 0, 0),
    "!": (2, 2, 2, 0, 2),
    "-": (0, 0, 7, 0, 0),
    "?": (6, 1, 2, 0, 2),
}


class Canvas:
    """A plain RGB canvas backed by one flat byte array.

    Coordinates start at the top-left corner, x grows to the right
    and y grows downwards, matching how the picture is stored.
    """

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(5):
                bits = glyph[row]
                for col in range(3):
                    if (bits >> (2 - col)) & 1:
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       cx + (col + 1) * scale,
                                       y + (row + 1) * scale, color)
            cx += 4 * scale

    def text_width(self, s, scale):
        return (4 * len(s) - 1) * scale

    def text_centered(self, y, s, scale, color):
        self.text((self.w - self.text_width(s, scale)) // 2, y, s, scale, color)




def wrap_text(c, text, scale, max_w):
    """Greedy word wrap measured with the bitmap font. Returns lines.

    Words never split; a word longer than the column would overflow it,
    so headlines and summaries are written short enough to fit.
    """
    words = text.split()
    lines, line = [], ""
    for w in words:
        trial = (line + " " + w).strip()
        if c.text_width(trial, scale) <= max_w:
            line = trial
        else:
            if line:
                lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines


def draw():
    """Draw the whole front page and return the finished canvas.

    The masthead and footer go on first, then the six story blocks in
    reading order, two per row. Kicker bars carry the section tag in
    white; headlines wrap at scale four and summaries at scale three.
    Nothing here depends on the time of day or on any outside input,
    so repeated runs draw identical pages.
    """
    c = Canvas(W, H, WHITE)
    # Masthead.
    c.fill_rect(0, 0, W, 118, BLACK)
    c.text_centered(18, "THE WORLD IN ONE PAGE", 10, WHITE)
    c.text_centered(82, "THURSDAY 26 NOVEMBER 2026", 5, WHITE)
    # Footer rule.
    c.fill_rect(0, H - 46, W, H - 40, BLACK)
    c.text_centered(H - 34, "SIX STORIES. ONE DAY.", 4, INK)

    # 2 columns x 3 rows of story blocks.
    margin, gutter = 36, 24
    col_w = (W - 2 * margin - gutter) // 2
    row_h = 258
    top = 140
    for i, (tag, head, summ, color) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x0 = margin + col * (col_w + gutter)
        y0 = top + row * row_h
        # Kicker bar with tag.
        c.fill_rect(x0, y0, x0 + col_w, y0 + 30, color)
        c.text(x0 + 10, y0 + 7, tag, 4, WHITE)
        # Headline, wrapped, scale 4.
        y = y0 + 44
        for ln in wrap_text(c, head, 4, col_w):
            c.text(x0, y, ln, 4, INK)
            y += 27
        # Summary, wrapped, scale 3.
        y += 6
        for ln in wrap_text(c, summ, 3, col_w):
            c.text(x0, y, ln, 3, DARK)
            y += 20
        # Divider under each block except the last row.
        if row < 2:
            c.fill_rect(x0, y0 + row_h - 16, x0 + col_w, y0 + row_h - 14, GREY)
    # Vertical gutter rule.
    c.fill_rect(W // 2 - 1, top, W // 2 + 1, top + 2 * row_h, GREY)
    return c


# One tuple per story: (kicker tag, headline, summary, kicker colour).
# Same six stories as the 26 Nov build, one story per block, in order.
STORIES = [
    (
        'MIDDLE EAST',
        'HOUTHIS CLAIM SAUDI REFINERY HIT',
        "YEMEN'S HOUTHIS CLAIM ATTACKS ON SAUDI ARABIA'S LARGEST REFINERY AND RIYADH. BRENT CRUDE TOPS 94 DOLLARS A BARREL.",
        (150, 40, 30),
    ),
    (
        'TRADE',
        'US PLANS NEW TARIFFS ON 14 PARTNERS',
        'WASHINGTON PREPARES NEW TARIFFS ON GLOBAL TRADING PARTNERS. TAIWAN FACES UP TO 15 PERCENT ON GOODS.',
        (0, 70, 130),
    ),
    (
        'MARKETS',
        'NASDAQ SLIDES AS AI STOCKS TUMBLE',
        'NASDAQ FALLS ALMOST 4 PERCENT IN AN AI ROUT. NVIDIA DROPS 5 PERCENT AS TRADERS SEEK DISCOUNTS.',
        (0, 100, 60),
    ),
    (
        'UKRAINE WAR',
        'RUSSIA COUNTS NEARLY 500000 DEAD',
        "RUSSIA'S OWN FIGURES SHOW ALMOST 500,000 MILITARY DEATHS IN THE UKRAINE WAR, REPORTS SAY.",
        (120, 30, 30),
    ),
    (
        'COLOMBIA',
        'POLICE FREE 20 HOSTAGES IN BOGOTA',
        'COLOMBIAN POLICE STORM A SUPERMARKET AND FREE 20 PEOPLE HELD HOSTAGE FOR 17 HOURS.',
        (40, 80, 130),
    ),
    (
        'SPACE',
        'PAKISTANI ASTRONAUT JOINS CHINA CREW',
        "MUHAMMAD ZEESHAN ALI BECOMES THE FIRST FOREIGN ASTRONAUT TO VISIT CHINA'S TIANGONG STATION.",
        (90, 60, 110),
    ),
]


def png_bytes(canvas):
    """Encode the canvas as a PNG byte string.

    One header chunk, one compressed image-data chunk holding the raw
    rows with a zero filter byte each, and the end chunk. Checksums
    follow the usual format for this picture type.
    """
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += canvas.px[y * W * 3:(y + 1) * W * 3]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))




def main() -> None:
    if len(sys.argv) > 1:
        out = Path(sys.argv[1])
    else:
        out = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(png_bytes(draw()))


if __name__ == "__main__":
    main()
