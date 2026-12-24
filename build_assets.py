"""Generate original pixel-art assets for only1nn's GitHub profile."""
import os
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
W, H = 160, 40
UNIT = 8

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    " ": ["00000"] * 7,
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
}

PALETTES = {
    "light": {
        "sky": "#DFF3FF", "sky2": "#EDF8FF", "ink": "#2B2340", "panel": "#FFFDF8",
        "border": "#2B2340", "shadow": "#FF7EB6", "pink": "#FF7EB6", "mint": "#5EEAD4",
        "lemon": "#FFD166", "blue": "#74C0FC", "purple": "#B197FC", "coral": "#FF9F7A",
        "cloud": "#FFFFFF", "cloud_shade": "#FFE2EF", "cat": "#FFF6E8",
        "cat_line": "#3A2E4E", "ear": "#FFB3D1", "scarf": "#5EEAD4",
        "blush": "#FF9EC4", "eye": "#2B2340", "coffee": "#B5745E",
        "mug": "#FFFFFF", "desk": "#D79B7A", "desk_line": "#7A4E44",
        "star": "#B197FC", "ground_dark": "#2B2340",
    },
    "dark": {
        "sky": "#1A1530", "sky2": "#241D3D", "ink": "#F7F0FF", "panel": "#2A2245",
        "border": "#B197FC", "shadow": "#FF7EB6", "pink": "#FF7EB6", "mint": "#5EEAD4",
        "lemon": "#FFD166", "blue": "#74C0FC", "purple": "#B197FC", "coral": "#FF9F7A",
        "cloud": "#3C3159", "cloud_shade": "#4B3A6B", "cat": "#FFF6E8",
        "cat_line": "#1A1530", "ear": "#FFB3D1", "scarf": "#5EEAD4",
        "blush": "#FF9EC4", "eye": "#1A1530", "coffee": "#B5745E",
        "mug": "#FFF6E8", "desk": "#A06D63", "desk_line": "#1A1530",
        "star": "#FFD166", "ground_dark": "#120E24",
    },
}

EYE_CELLS = [(126, 20), (127, 20), (126, 21), (127, 21), (133, 20), (134, 20), (133, 21), (134, 21)]


class Canvas:
    def __init__(self, colors):
        self.c = colors
        self.grid = [[None] * W for _ in range(H)]

    def rect(self, x, y, w, h, color):
        for j in range(max(0, y), min(H, y + h)):
            for i in range(max(0, x), min(W, x + w)):
                self.grid[j][i] = color

    def frame(self, x, y, w, h, color):
        self.rect(x, y, w, 1, color)
        self.rect(x, y + h - 1, w, 1, color)
        self.rect(x, y, 1, h, color)
        self.rect(x + w - 1, y, 1, h, color)

    def text(self, x, y, s, color, scale=1, shadow=None):
        for idx, ch in enumerate(s.upper()):
            glyph = FONT.get(ch, FONT[" "])
            gx = x + idx * 6 * scale
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        if shadow:
                            self.rect(gx + col * scale + 1, y + row * scale + 1, scale, scale, shadow)
                        self.rect(gx + col * scale, y + row * scale, scale, scale, color)


def draw_banner(theme):
    c = PALETTES[theme]
    g = Canvas(c)

    g.rect(0, 0, W, 24, c["sky"])
    g.rect(0, 24, W, 9, c["sky2"])

    if theme == "dark":
        for sx, sy in [(12, 2), (30, 3), (58, 2), (99, 2), (116, 7), (150, 3), (154, 12), (102, 16)]:
            g.rect(sx, sy, 1, 1, c["star"])
        g.rect(29, 2, 1, 1, c["pink"])
        g.rect(117, 7, 1, 1, c["mint"])

    # Stepped pixel clouds
    def cloud(x, y, shade=False):
        col = c["cloud_shade"] if shade else c["cloud"]
        g.rect(x + 2, y, 8, 1, col)
        g.rect(x, y + 1, 14, 2, col)
        g.rect(x + 2, y + 3, 12, 1, col)
        g.rect(x + 4, y + 4, 7, 1, col)

    cloud(100, 5)
    cloud(132, 3, True)
    cloud(88, 17, True)

    # Floating candy pixels
    g.rect(112, 11, 2, 2, c["lemon"])
    g.rect(114, 13, 1, 1, c["pink"])
    g.rect(148, 13, 2, 2, c["mint"])
    g.rect(103, 22, 1, 2, c["purple"])
    g.rect(152, 22, 2, 1, c["coral"])

    # Left HUD panel
    g.rect(9, 6, 90, 27, c["shadow"])
    g.rect(6, 3, 90, 29, c["panel"])
    g.frame(6, 3, 90, 29, c["border"])
    g.rect(7, 4, 88, 1, c["pink"])
    g.rect(7, 4, 10, 1, c["mint"])
    g.rect(17, 4, 8, 1, c["lemon"])
    g.rect(25, 4, 8, 1, c["blue"])
    g.text(11, 8, "ONLY1NN", c["ink"], 2, c["pink"])
    g.text(10, 24, "JAVA DEV  2019", c["purple"] if theme == "dark" else c["ink"])

    # Desk
    g.rect(104, 30, 50, 2, c["desk"])
    g.rect(104, 30, 50, 1, c["desk_line"])
    g.rect(107, 32, 2, 2, c["desk_line"])
    g.rect(149, 32, 2, 2, c["desk_line"])

    # Coffee mug
    g.rect(117, 24, 3, 4, c["desk_line"])
    g.rect(118, 25, 2, 2, c["sky2"])
    g.rect(108, 23, 10, 7, c["desk_line"])
    g.rect(109, 24, 8, 5, c["mug"])
    g.rect(109, 24, 8, 1, c["coffee"])
    g.rect(110, 26, 6, 1, c["pink"])
    g.rect(110, 20, 1, 2, c["mint"])
    g.rect(112, 18, 1, 2, c["pink"])
    g.rect(114, 20, 1, 2, c["mint"])

    # Original pixel cat
    g.rect(123, 13, 4, 4, c["cat_line"])
    g.rect(124, 14, 2, 3, c["ear"])
    g.rect(134, 13, 4, 4, c["cat_line"])
    g.rect(135, 14, 2, 3, c["ear"])
    g.rect(122, 17, 17, 9, c["cat_line"])
    g.rect(123, 18, 15, 7, c["cat"])
    g.rect(120, 21, 2, 1, c["cat"])
    g.rect(139, 21, 2, 1, c["cat"])
    g.rect(123, 23, 2, 1, c["blush"])
    g.rect(136, 23, 2, 1, c["blush"])
    g.rect(130, 22, 1, 1, c["ear"])
    for ex, ey in EYE_CELLS:
        g.rect(ex, ey, 1, 1, c["eye"])
    # Scarf
    g.rect(124, 25, 13, 2, c["scarf"])
    g.rect(135, 27, 2, 3, c["scarf"])
    # Body
    g.rect(125, 27, 11, 4, c["cat_line"])
    g.rect(126, 27, 9, 3, c["cat"])
    g.rect(127, 29, 2, 1, c["blush"])
    g.rect(132, 29, 2, 1, c["blush"])
    # Curled tail
    g.rect(136, 28, 4, 1, c["cat_line"])
    g.rect(139, 26, 2, 3, c["cat_line"])
    g.rect(140, 26, 1, 2, c["cat"])

    # Ground candy checkerboard
    g.rect(0, 33, W, 7, c["ground_dark"])
    g.rect(0, 32, W, 1, c["border"])
    candy = [c["pink"], c["lemon"], c["mint"], c["blue"], c["purple"], c["coral"]]
    for row in range(33, 38):
        for bx in range(0, W, 4):
            idx = (bx // 4 + row) % len(candy)
            g.rect(bx, row, 4, 1, candy[idx])
    g.rect(0, 38, W, 2, c["ground_dark"])

    # Remove eyes from grid so SVG can animate them; keep for PNG
    png_grid = [row[:] for row in g.grid]
    for ex, ey in EYE_CELLS:
        g.grid[ey][ex] = None

    return g, png_grid, c


def svg_from_grid(grid, c, animated=False):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" shape-rendering="crispEdges" role="img" aria-label="only1nn pixel art banner">'
        % (W * UNIT, H * UNIT, W * UNIT, H * UNIT),
        "<title>only1nn - Java Developer pixel banner</title>",
    ]
    for y, row in enumerate(grid):
        x = 0
        while x < W:
            col = row[x]
            if col is None:
                x += 1
                continue
            end = x + 1
            while end < W and row[end] == col:
                end += 1
            parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x * UNIT, y * UNIT, (end - x) * UNIT, UNIT, col))
            x = end
    if animated:
        for ex, ey in EYE_CELLS:
            parts.append(
                '<rect x="%d" y="%d" width="%d" height="%d" fill="%s">'
                '<animate attributeName="height" values="%d;%d;%d" keyTimes="0;0.94;1" dur="4.5s" repeatCount="indefinite"/>'
                '</rect>' % (ex * UNIT, ey * UNIT, UNIT, UNIT, c["eye"], UNIT, 1, UNIT)
            )
    parts.append("</svg>")
    return "\n".join(parts)


def write_png(path, grid, c, scale=10):
    for ex, ey in EYE_CELLS:
        grid[ey][ex] = c["eye"]
    def to_rgb(val):
        hv = val if (isinstance(val, str) and val.startswith("#")) else (c.get(val) or "#000000")
        return tuple(int(hv[i:i + 2], 16) for i in (1, 3, 5))

    pw, ph = W * scale, H * scale
    rows = []
    for y in range(H):
        line = bytearray([0])
        for x in range(W):
            line.extend(to_rgb(grid[y][x]) * scale)
        for _ in range(scale):
            rows.append(bytes(line))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(rows)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", pw, ph, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)


def main():
    for theme in ("light", "dark"):
        g, png_grid, c = draw_banner(theme)
        with open(os.path.join(ASSETS, "banner-%s.svg" % theme), "w", encoding="utf-8") as f:
            f.write(svg_from_grid(g.grid, c, animated=True))
        if theme == "dark":
            write_png(os.path.join(ASSETS, "profile-banner.png"), png_grid, c, scale=10)

    divider = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 24" width="1100" height="24" shape-rendering="crispEdges" role="img" aria-label="pixel divider">',
        "<title>pixel candy divider</title>",
    ]
    candy = ["#FF7EB6", "#FFD166", "#5EEAD4", "#74C0FC", "#B197FC", "#FF9F7A"]
    for i in range(110):
        divider.append('<rect x="%d" y="%d" width="10" height="10" fill="%s"/>' % (i * 10, 2, candy[i % 6]))
        divider.append('<rect x="%d" y="%d" width="10" height="10" fill="%s"/>' % (i * 10 + 5, 12, candy[(i + 3) % 6]))
    divider.append("</svg>")
    with open(os.path.join(ASSETS, "pixel-divider.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(divider))
    print("assets generated")


if __name__ == "__main__":
    main()
