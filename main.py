# Melody in Frame — SYMPHONY Prelude No. 636 (make.fun entry).
#
# Renders the entrant's "Your Melody" section as one 1024x1024 PNG:
# the eight notes of the Prelude melody (D5 A5 G4 D4 D5 C4 E5 E4) on a
# treble staff, the Melody No. 636, and one tile per note with its beat.
# Pure Python standard library only (zlib + struct): no fonts, no image
# libraries, no network, no clock, no randomness — two runs are
# byte-identical.
#
# The melody itself is derived off-chain by the SYMPHONY site's public
# recipe (melody.js): keccak-256 of the 20 wallet bytes, SCALE[b[i] % 10],
# rhythm 0.5 beat when b[8+i] is even else 1 beat. The on-chain Prelude
# Pass (tokenId 636) was verified before this build; the numbers below
# are that verified melody, hard-coded so the render is deterministic.
#
# Local run:
#   mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# out/entry.png is then the graded artifact (1024x1024, <= 1 MiB).

import hashlib
import os
import struct
import sys
import zlib

W = 1024
H = 1024

MELODY_NO = 636
NOTES = ["D5", "A5", "G4", "D4", "D5", "C4", "E5", "E4"]
BEATS = [0.5, 1, 1, 1, 0.5, 1, 1, 0.5]  # even hash byte -> 0.5, odd -> 1
WALLET_SHORT = "0X9187...16B0"

# Treble-clef diatonic steps from E4 (bottom staff line). Each step is
# half the staff-line spacing (14 px). C4/D4 sit below the staff, A5
# above it; both need a short ledger line through the note head.
STEP = {"C4": -2, "D4": -1, "E4": 0, "F4": 1, "G4": 2, "A4": 3,
        "B4": 4, "C5": 5, "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}

# --- palette -----------------------------------------------------------
BG_TOP = (11, 16, 48)
BG_BOTTOM = (20, 27, 69)
GOLD = (201, 162, 39)
GOLD_DIM = (140, 113, 30)
IVORY = (245, 240, 220)
WHITE = (255, 255, 255)
STAFF = (170, 178, 205)
TILE_FILL = (26, 33, 72)
TILE_FILL2 = (16, 22, 56)
DIM = (160, 168, 200)

# --- 5x7 bitmap font ('#' = on, '.' = off) -----------------------------
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    "-": [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    "/": ["....#", "...#.", "...#.", "..#..", "..#..", ".#...", ".#..."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            self.fill_rect(x0, y + t, x1, y + t + 1, color)

    def vline(self, x, y0, y1, color, thick=1):
        for t in range(thick):
            self.fill_rect(x + t, y0, x + t + 1, y1, color)

    def border_rect(self, x0, y0, x1, y1, color, thick=1):
        self.fill_rect(x0, y0, x1, y0 + thick, color)
        self.fill_rect(x0, y1 - thick, x1, y1, color)
        self.fill_rect(x0, y0, x0 + thick, y1, color)
        self.fill_rect(x1 - thick, y0, x1, y1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            dx = int(rx * (1 - (dy / ry) ** 2) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def text(self, x, y, s, scale, color):
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                raise ValueError("no glyph for %r" % ch)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill_rect(x + col * scale, y + row * scale,
                                       x + (col + 1) * scale,
                                       y + (row + 1) * scale, color)
            x += 6 * scale

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)


def png_bytes(canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        i = y * canvas.w * 3
        raw += canvas.buf[i:i + canvas.w * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def draw(cv):
    # Background: vertical navy gradient, drawn row by row.
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[k] + (BG_BOTTOM[k] - BG_TOP[k]) * t)
                  for k in range(3))
        cv.fill_rect(0, y, W, y + 1, c)

    # Double gold frame.
    cv.border_rect(20, 20, W - 20, H - 20, GOLD, 3)
    cv.border_rect(30, 30, W - 30, H - 30, GOLD_DIM, 1)

    # Header.
    cv.text_center(W // 2, 62, "SYMPHONY", 4, GOLD)
    cv.text_center(W // 2, 106, "YOUR MELODY", 9, WHITE)
    # Thin divider with a centre diamond.
    cv.hline(212, 812, 196, GOLD_DIM, 2)
    cv.ellipse(W // 2, 197, 7, 7, GOLD)

    # Melody No. pill.
    pill_w = 520
    pill_x0 = (W - pill_w) // 2
    cv.fill_rect(pill_x0, 224, pill_x0 + pill_w, 294, TILE_FILL2)
    cv.border_rect(pill_x0, 224, pill_x0 + pill_w, 294, GOLD, 2)
    cv.text_center(W // 2, 241, "MELODY NO. %d" % MELODY_NO, 5, GOLD)

    # --- Treble staff ---------------------------------------------------
    staff_x0, staff_x1 = 96, 928
    line_ys = [420, 448, 476, 504, 532]
    for ly in line_ys:
        cv.hline(staff_x0, staff_x1, ly, STAFF, 2)
    e4_y = 532  # bottom line = E4
    step_px = 14

    for i, note in enumerate(NOTES):
        cx = 150 + i * 103
        cy = e4_y - STEP[note] * step_px
        # Ledger lines for notes outside the staff (C4 below, A5 above).
        if note in ("C4", "A5"):
            cv.hline(cx - 28, cx + 28, cy, STAFF, 2)
        # Note names sit in one fixed row above the staff, so no label
        # ever lands on a staff line or a note head.
        cv.text_center(cx, 340, note, 4, IVORY)
        # Note head (slightly tilted look via a wider ellipse).
        cv.ellipse(cx, cy, 17, 12, IVORY)
        # Stem: up on the right for notes on/below the middle line,
        # down on the left for notes above it.
        if STEP[note] > 4:
            cv.vline(cx - 16, cy + 4, cy + 56, IVORY, 3)
            stem_tip_y = cy + 56
            stem_x = cx - 16
        else:
            cv.vline(cx + 14, cy - 56, cy - 4, IVORY, 3)
            stem_tip_y = cy - 56
            stem_x = cx + 14
        # Flag for half-beat notes: a small slim triangle at the stem tip.
        if BEATS[i] == 0.5:
            if STEP[note] > 4:
                for k in range(16):
                    cv.fill_rect(stem_x, stem_tip_y + k,
                                 stem_x + 3 + int(12 * (1 - k / 16)),
                                 stem_tip_y + k + 1, IVORY)
            else:
                for k in range(16):
                    cv.fill_rect(stem_x, stem_tip_y - k - 1,
                                 stem_x + 3 + int(12 * (1 - k / 16)),
                                 stem_tip_y - k, IVORY)
        # Beat value below the staff (the word BEAT is spelled out in
        # the tiles; here only the value, so labels cannot collide).
        beat_txt = "1/2" if BEATS[i] == 0.5 else "1"
        cv.text_center(cx, 584, beat_txt, 4, IVORY)

    # --- One tile per note ----------------------------------------------
    cv.text_center(W // 2, 636, "YOUR EIGHT NOTES", 3, GOLD_DIM)
    for i, note in enumerate(NOTES):
        tx0 = 98 + i * 104
        ty0 = 668
        cv.fill_rect(tx0, ty0, tx0 + 100, ty0 + 116, TILE_FILL)
        cv.border_rect(tx0, ty0, tx0 + 100, ty0 + 116, GOLD_DIM, 2)
        cv.text_center(tx0 + 50, ty0 + 24, note, 6, WHITE)
        beat_txt = "1/2 BEAT" if BEATS[i] == 0.5 else "1 BEAT"
        cv.text_center(tx0 + 50, ty0 + 76, beat_txt, 2, DIM)

    # Hairline above the footer.
    cv.hline(212, 812, 812, GOLD_DIM, 1)

    # Footer.
    cv.text_center(W // 2, 834, "PRELUDE PASS #%d - SOULBOUND" % MELODY_NO,
                   4, GOLD)
    cv.text_center(W // 2, 880, "WALLET %s - BNB CHAIN" % WALLET_SHORT,
                   3, DIM)
    cv.text_center(W // 2, 916,
                   "TEMPO 0.45 S PER BEAT - TOTAL 6.5 BEATS", 3, DIM)
    cv.text_center(W // 2, 962, "SYMPHONY-OPUS.PAGES.DEV", 2, DIM)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H)
    draw(cv)
    data = png_bytes(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))
    print("sha256 %s" % hashlib.sha256(data).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
