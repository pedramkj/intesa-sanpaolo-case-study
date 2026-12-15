"""Build the Intesa Sanpaolo case study PDF in English and Italian.

Run:  python source/build_report.py          (both languages)
      python source/build_report.py it       (one language: en or it)
Every figure in the text and the charts is computed from the inputs below, so a
change to an input flows through both reports and the carousels.
"""
import os
import sys
from pathlib import Path

from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, KeepTogether, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)

HERE = Path(__file__).resolve().parent
OUT = {"en": HERE.parent / "Intesa_Sanpaolo_At_EUR_5_50_Pedram_Kojouri_EN.pdf",
       "it": HERE.parent / "Intesa_Sanpaolo_a_EUR_5_50_Pedram_Kojouri_IT.pdf"}
SIX_H_RAW = HERE / "isp_6h_chart_2026-12-15.png"
SIX_H_CLEAN = HERE / "isp_6h_chart_2026-12-15_clean.png"
# Intesa Sanpaolo logo, Wikimedia Commons "Intesa_Sanpaolo_logo.svg", rendered to PNG.
# Trademark of Intesa Sanpaolo S.p.A.; used small, on covers only, to identify the company.
LOGO = HERE / "brand" / "Intesa_Sanpaolo_logo.png"
LOGO_RATIO = 337 / 3000


def draw_logo(c, x_right, y, width):
    """Logo right-aligned at x_right, bottom at y. Skipped if the file is missing."""
    if LOGO.exists():
        c.drawImage(str(LOGO), x_right - width, y, width, width * LOGO_RATIO, mask="auto")
CHART_W, CHART_H = 2000, 1138


def prepare_chart():
    """Crop the header line that shows the TradingView account name."""
    from PIL import Image as PILImage
    global CHART_W, CHART_H
    if SIX_H_RAW.exists():
        im = PILImage.open(SIX_H_RAW).convert("RGB")
        w, h = im.size
        im = im.crop((0, int(h * 0.034), w, h))
        im.save(SIX_H_CLEAN)
    CHART_W, CHART_H = PILImage.open(SIX_H_CLEAN).size


# ---------------------------------------------------------------- inputs
PRICE = 5.487            # chart snapshot, 15 Dec 2026 14:21 UTC
PREV_CLOSE = 5.609       # reference close 14 Dec 2026 [9]
SHARES = 17.332          # bn shares
TBV = 2.90               # tangible book value per share, Sep 2026 [4]
Q4_2025 = 1.733          # bn profit [1]
NINE_M_2026 = 8.199      # bn profit [3]
TAX_ONE_OFF = 0.669      # bn tax benefit in Q4 2025 [1]
LOANS = 436.0            # bn customer loans, Sep 2026 [3]
COR_BASE, COR_STRESS = 0.0019, 0.0040
FV_IMPROVEMENT = 0.245   # bn, 9M 2026 market-valuation line improvement [3]
TAX_RATE = 0.30
GROWTH = 0.02
REQ = (0.10, 0.12, 0.14)
STRONG = 10.50           # bn, stronger case
FY = {2023: (7.72, 0.19), 2024: (8.67, 0.21), 2025: (9.32, 0.22)}
ROTE_2025_BANK = 0.22
DPS_2025 = 0.376
DPS_NOV_2026 = 0.22
CET1, CET1_FLOOR = 0.131, 0.125
NII_FALL, FEES_UP, INS_UP = 922, 594, 80   # €m, FY2025 vs FY2024 [1]
FV_2025, FV_Q2_26, FV_Q3_26 = 435, 400, -27  # €m [1][3]
MPS_NEW_SHARES = 5.05    # bn, full acceptance [7]
PEAK = 7.0               # approx. Aug-Sep 2026 high read from the chart
PRICE_6H = 5.494         # 6-hour chart close, 15 Dec 2026 15:00 UTC
ENTRIES = (5.495, 5.408)            # the two points marked on the 6-hour chart
TARGET_BAND = (8.758, 9.068)        # target zone on the 6-hour chart
SUPPORT_BAND = 4.962                # yellow support band
LOWER_LEVELS = (4.624, 4.962, 5.199)
UPPER_LEVELS = (6.000, 6.669, 7.254)
UPPER_BAND = (6.263, 6.363)

# ---------------------------------------------------------------- derived
reported = Q4_2025 + NINE_M_2026
underlying = reported - TAX_ONE_OFF
credit_hit = (COR_STRESS - COR_BASE) * LOANS * (1 - TAX_RATE)
fv_hit = FV_IMPROVEMENT * (1 - TAX_RATE)
stress = underlying - credit_hit - fv_hit
tang_eq = TBV * SHARES
mcap = PRICE * SHARES
p_tbv = PRICE / TBV


def rote(profit):
    return profit / tang_eq


def value(profit, r):
    return TBV * (rote(profit) - GROWTH) / (r - GROWTH)


need_rote = GROWTH + p_tbv * (0.12 - GROWTH)
need_profit = need_rote * tang_eq
implied_r = GROWTH + (rote(underlying) - GROWTH) / p_tbv
rote_2025_ex = ROTE_2025_BANK * (FY[2025][0] - TAX_ONE_OFF) / FY[2025][0]
dil = MPS_NEW_SHARES / SHARES
mps_need_u = underlying * dil
mps_need_r = reported * dil
avg_entry = sum(ENTRIES) / 2
t_pb = TARGET_BAND[1] / TBV
t_rote12 = GROWTH + t_pb * (0.12 - GROWTH)
t_rote10 = GROWTH + t_pb * (0.10 - GROWTH)
plan_ratio = (TARGET_BAND[1] - avg_entry) / (avg_entry - SUPPORT_BAND)

# ---------------------------------------------------------------- language
LANG = "en"


def L(en, it):
    return it if LANG == "it" else en


def num(x, d=2):
    s = f"{x:,.{d}f}"
    if LANG == "it":
        s = s.replace(",", "§").replace(".", ",").replace("§", ".")
    return s


def e(x, d=2):
    return "€" + num(x, d)


def bn(x, d=2):
    return "€" + num(x, d) + L("bn", " mld")


def bnw(x, d=1):
    """Billions in prose."""
    return "€" + num(x, d) + L(" billion", " miliardi")


def mn(x):
    return "€" + num(x, 0) + L("m", " milioni")


def pct(x, d=1):
    return num(x * 100, d) + "%"


def signed(x, d=2):
    return ("+" if x > 0 else "−") + num(abs(x), d)


def cases():
    return [(L("Stress test", "Stress test"), stress),
            (L("Underlying", "Ricorrente"), underlying),
            (L("Reported four quarters", "Contabile, 4 trimestri"), reported),
            (L("Stronger case", "Scenario migliore"), STRONG)]


# ---------------------------------------------------------------- theme: fonts & colours
# Default is "navy": Press fonts and layout with navy colours (chosen 15 Dec 2026). Pick another with the ISP_THEME environment variable. Each theme swaps fonts, colours and corner style;
# layout and numbers stay the same.
THEMES = {
    "classic": dict(
        fonts=("arial.ttf", "arialbd.ttf", "georgia.ttf"),
        page="#ffffff", head="#081f34", accent="#eabd70", label="#17466d", ink="#142a3d",
        grey="#5a6f80", rule="#e6ecf1", box="#f4f7fa",
        cover_bg="#081f34", cover_ink="#ffffff", cover_accent="#eabd70", cover_muted="#d6e4ef",
        cover_rule="#365067",
        marks=("#2a6aa6", "#cf5a3e", "#009483", "#c98f1f", "#a9b8c6", "#bfd2e5"),
        grid="#e3e9ef", axis="#c3ceda", ref="#4e6576", good="#e3f3ef", bad="#f8ebe7",
        radius=1.0, panel="box", kicker="bar"),
    "press": dict(
        fonts=("frabk.ttf", "fradm.ttf", "fradmcn.ttf"),
        page="#ffffff", head="#111111", accent="#cc1f2d", label="#cc1f2d", ink="#1a1a1a",
        grey="#626262", rule="#d4d4d4", box="#f2f2f2",
        cover_bg="#ffffff", cover_ink="#111111", cover_accent="#cc1f2d", cover_muted="#575757",
        cover_rule="#c9c9c9",
        marks=("#1f64b0", "#cc1f2d", "#008f72", "#d39012", "#bdbdbd", "#c6d7ea"),
        grid="#e4e4e4", axis="#9a9a9a", ref="#2b2b2b", good="#e4f1e8", bad="#f6e3e3",
        radius=0.0, panel="rule", kicker="none"),
    "paper": dict(
        fonts=("gil_____.ttf", "gilb____.ttf", "bod_r.ttf"),
        page="#f6f1e7", head="#1c1b19", accent="#8e2a1e", label="#8e2a1e", ink="#24221f",
        grey="#6b645a", rule="#dacfbd", box="#ece4d4",
        cover_bg="#f6f1e7", cover_ink="#1c1b19", cover_accent="#8e2a1e", cover_muted="#5f584f",
        cover_rule="#d0c4ae",
        marks=("#2f4f6f", "#a8392b", "#2a6f66", "#c08a2b", "#c7bdaa", "#cdd3d6"),
        grid="#e3dacb", axis="#b3a790", ref="#3a362f", good="#e2e8d6", bad="#efdbd1",
        radius=0.0, panel="rule", kicker="none"),
    "swiss": dict(
        fonts=("Aptos.ttf", "Aptos-Bold.ttf", "Aptos-Bold.ttf"),
        page="#ffffff", head="#0a0a0a", accent="#ff5a1f", label="#0a0a0a", ink="#0a0a0a",
        grey="#666666", rule="#e2e2e2", box="#f1f1f1",
        cover_bg="#0a0a0a", cover_ink="#ffffff", cover_accent="#ff5a1f", cover_muted="#a8a8a8",
        cover_rule="#3a3a3a",
        marks=("#2340c9", "#ff5a1f", "#0e8f6e", "#e0a800", "#c6c6c6", "#cfd8f5"),
        grid="#ebebeb", axis="#a6a6a6", ref="#222222", good="#e3f3ec", bad="#fde5db",
        radius=0.0, panel="box", kicker="square"),
}
# Colour variants on the Press layout and fonts.
THEMES["mono"] = dict(  # greys, with red only for what matters
    THEMES["press"], accent="#cc1f2d", label="#cc1f2d",
    marks=("#1a1a1a", "#cc1f2d", "#767676", "#b8b8b8", "#dadada", "#dedede"),
    good="#ececec", bad="#f6e3e3")
THEMES["navy"] = dict(  # institutional: navy ink on cream; brick, teal, ochre (validated on cream)
    THEMES["press"], head="#14263d", accent="#1d3a5f", label="#1d3a5f", ink="#1b2430",
    page="#f6f1e6", box="#ece5d6", rule="#dcd3c2", grid="#e5ddcd", axis="#b8ad99",
    cover_bg="#f6f1e6", cover_ink="#14263d", cover_accent="#1d3a5f", cover_muted="#5c574f",
    cover_rule="#d3c9b6",
    marks=("#2d5f93", "#c0503a", "#0f8a76", "#c99a2e", "#c9cfd6", "#cbd8e6"),
    ref="#14263d", good="#dde9e1", bad="#f0dcd3")
THEMES["blue"] = dict(  # one blue in three strengths, red for losses
    THEMES["press"], head="#0f2a4a", accent="#1c4f8f", label="#1c4f8f", ink="#162132",
    cover_ink="#0f2a4a", cover_accent="#1c4f8f",
    marks=("#173f6e", "#cc3a2d", "#3f7fc4", "#9cc0e6", "#d3d9e0", "#c9daee"),
    ref="#0f2a4a", good="#e3edf8", bad="#f7e5e2")
THEME = os.environ.get("ISP_THEME", "navy")
T = THEMES[THEME]


def _font_path(name):
    for d in (Path("C:/Windows/Fonts"), Path(os.environ.get("LOCALAPPDATA", "")) /
              "Microsoft/Windows/Fonts"):
        if (d / name).exists():
            return str(d / name)
    raise FileNotFoundError(name)


pdfmetrics.registerFont(TTFont("Sans", _font_path(T["fonts"][0])))
pdfmetrics.registerFont(TTFont("Sans-Bold", _font_path(T["fonts"][1])))
pdfmetrics.registerFont(TTFont("Display", _font_path(T["fonts"][2])))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans",
                              boldItalic="Sans-Bold")

PAGE_BG = HexColor(T["page"])
HEAD = HexColor(T["head"])
GOLD = HexColor(T["accent"])
BLUE_TXT = HexColor(T["label"])
INK = HexColor(T["ink"])
GREY = HexColor(T["grey"])
RULE = HexColor(T["rule"])
BOX = HexColor(T["box"])
COVER_BG = HexColor(T["cover_bg"])
COVER_INK = HexColor(T["cover_ink"])
COVER_ACCENT = HexColor(T["cover_accent"])
COVER_MUTED = HexColor(T["cover_muted"])
COVER_RULE = HexColor(T["cover_rule"])
PALE = COVER_MUTED
# chart marks (validated: lightness band, chroma, CVD and normal-vision separation)
C_BLUE, C_RED, C_TEAL, C_AMBER, C_SLATE, C_RANGE = (HexColor(x) for x in T["marks"])
GRID = HexColor(T["grid"])
AXIS = HexColor(T["axis"])
REF = HexColor(T["ref"])
GREEN_CELL = HexColor(T["good"])
RED_CELL = HexColor(T["bad"])
RADIUS = T["radius"]
PANEL = T["panel"]
KICKER = T["kicker"]


def hx(col):
    return "#" + col.hexval()[2:]


def rrect(c, x, y, w, h, r, stroke=1, fill=0):
    """Rounded rectangle whose corner radius follows the theme (square when RADIUS is 0)."""
    r *= RADIUS
    if r < 0.05:
        c.rect(x, y, w, h, stroke=stroke, fill=fill)
    else:
        c.roundRect(x, y, w, h, r, stroke=stroke, fill=fill)


def path_rect(p, x, y, w, h, r):
    if r * RADIUS < 0.05:
        p.rect(x, y, w, h)
    else:
        p.roundRect(x, y, w, h, r * RADIUS)

W, H = A4
LM = 52
CW = W - 2 * LM

h1 = ParagraphStyle("h1", fontName="Sans", fontSize=27, leading=32, textColor=HEAD, spaceAfter=12)
h2 = ParagraphStyle("h2", fontName="Sans-Bold", fontSize=12.6, leading=16, textColor=BLUE_TXT,
                    spaceBefore=4, spaceAfter=5)
body = ParagraphStyle("b", fontName="Sans", fontSize=11, leading=16.4, textColor=INK, spaceAfter=10)
cap = ParagraphStyle("c", fontName="Sans", fontSize=8.6, leading=12.2, textColor=GREY, spaceAfter=10)
box_lbl = ParagraphStyle("bl", fontName="Sans-Bold", fontSize=8.4, leading=11, textColor=BLUE_TXT)
box_txt = ParagraphStyle("bt", fontName="Sans", fontSize=10.8, leading=15.4, textColor=INK)
cell = ParagraphStyle("cell", fontName="Sans", fontSize=9.8, leading=12.4, textColor=INK)
cell_r = ParagraphStyle("cellr", parent=cell, alignment=2)
cell_h = ParagraphStyle("cellh", parent=cell, fontName="Sans-Bold", fontSize=9, textColor=white)
cell_hr = ParagraphStyle("cellhr", parent=cell_h, alignment=2)
toc = ParagraphStyle("toc", fontName="Sans", fontSize=10.2, leading=13, textColor=INK)
toc_n = ParagraphStyle("tocn", fontName="Sans-Bold", fontSize=9.6, leading=13, textColor=BLUE_TXT,
                       alignment=2)
fig_title = ParagraphStyle("ft", fontName="Sans-Bold", fontSize=11.4, leading=15, textColor=HEAD,
                           spaceBefore=4, spaceAfter=1)
fig_sub = ParagraphStyle("fs", fontName="Sans", fontSize=9, leading=12, textColor=GREY, spaceAfter=8)
note_st = ParagraphStyle("n", fontName="Sans", fontSize=8.4, leading=11.4, textColor=GREY)


def ref(*nums):
    return " ".join(f'<font color="{hx(BLUE_TXT)}">[{n}]</font>' for n in nums)


def P(t, style=body):
    return Paragraph(t, style)


# ---------------------------------------------------------------- drawing helpers
def bar(c, x, w, y_from, y_to, colour, base=None, r=3):
    """A bar from y_from to y_to. Rounded data end(s); square on the baseline if given."""
    lo, hi = min(y_from, y_to), max(y_from, y_to)
    h = max(hi - lo, 0.8)
    c.setFillColor(colour)
    rr = min(r * RADIUS, h / 2)
    if rr < 0.05:
        c.rect(x, lo, w, h, stroke=0, fill=1)
        return
    c.roundRect(x, lo, w, h, rr, stroke=0, fill=1)
    if base is not None:
        if abs(lo - base) < 0.01:
            c.rect(x, lo, w, min(rr, h), stroke=0, fill=1)
        elif abs(hi - base) < 0.01:
            c.rect(x, hi - min(rr, h), w, min(rr, h), stroke=0, fill=1)


def hbar(c, x, y, length, h, colour, r=4):
    """Horizontal bar from a left baseline: square at the baseline, rounded at the end."""
    c.setFillColor(colour)
    rr = min(r * RADIUS, h / 2, length / 2)
    if rr < 0.05:
        c.rect(x, y, length, h, stroke=0, fill=1)
        return
    c.roundRect(x, y, length, h, rr, stroke=0, fill=1)
    c.rect(x, y, min(rr, length), h, stroke=0, fill=1)


def text(c, x, y, s, size=8, font="Sans", colour=INK, align="l"):
    c.setFont(font, size)
    c.setFillColor(colour)
    {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[align](x, y, s)


def hline(c, x0, x1, y, colour=GRID, w=0.6, dash=None):
    c.setStrokeColor(colour)
    c.setLineWidth(w)
    c.setDash(*(dash or ([], 0)))
    c.line(x0, y, x1, y)
    c.setDash([], 0)


def vline(c, x, y0, y1, colour=GRID, w=0.6, dash=None):
    c.setStrokeColor(colour)
    c.setLineWidth(w)
    c.setDash(*(dash or ([], 0)))
    c.line(x, y0, x, y1)
    c.setDash([], 0)


def dot(c, x, y, colour, r=4.2, ring=1.6):
    c.setFillColor(PAGE_BG)
    c.circle(x, y, r + ring, stroke=0, fill=1)
    c.setFillColor(colour)
    c.circle(x, y, r, stroke=0, fill=1)


def alpha(col, a):
    return Color(col.red, col.green, col.blue, alpha=a)


def legend(c, x, y, items, size=7.6, s=1.0):
    """items: (kind, colour, label). kind: sq | dot | tick | band | line. s scales the keys."""
    for kind, colour, label in items:
        c.setFillColor(colour)
        if kind == "sq":
            rrect(c, x, y - 1 * s, 8 * s, 8 * s, 1.5 * s, stroke=0, fill=1)
        elif kind == "dot":
            c.circle(x + 4 * s, y + 3 * s, 3.4 * s, stroke=0, fill=1)
        elif kind == "tick":
            c.rect(x + 3 * s, y - 2 * s, 2 * s, 10 * s, stroke=0, fill=1)
        elif kind == "band":
            c.setFillColor(alpha(colour, 0.3))
            c.rect(x, y - 2 * s, 9 * s, 10 * s, stroke=0, fill=1)
        elif kind == "line":
            c.setStrokeColor(colour)
            c.setLineWidth(3 * s)
            c.setLineCap(1)
            c.line(x + 1 * s, y + 3 * s, x + 11 * s, y + 3 * s)
            c.setLineCap(0)
        text(c, x + 14 * s, y, label, size, colour=INK)
        x += 14 * s + pdfmetrics.stringWidth(label, "Sans", size) + 16 * s


def white_label(c, x, y, s, size, font="Sans-Bold", align="c", colour=INK):
    lw = pdfmetrics.stringWidth(s, font, size)
    x0 = {"c": x - lw / 2, "l": x, "r": x - lw}[align]
    c.setFillColor(PAGE_BG)
    c.rect(x0 - 2, y - 2, lw + 4, size + 2, stroke=0, fill=1)
    text(c, x, y, s, size, font, colour, align)


# ---------------------------------------------------------------- flowables
class Kicker(Flowable):
    def __init__(self, label):
        super().__init__()
        self.label = label

    def wrap(self, aw, ah):
        return aw, 24

    def draw(self):
        c = self.canv
        x = 0
        if KICKER == "bar":
            c.setFillColor(GOLD)
            c.rect(0, 14, 20, 2, stroke=0, fill=1)
            x = 28
        elif KICKER == "square":
            c.setFillColor(GOLD)
            c.rect(0, 11.2, 7, 7, stroke=0, fill=1)
            x = 13
        text(c, x, 11.2, self.label, 8.6, "Sans-Bold", BLUE_TXT)


class Callout(Flowable):
    def __init__(self, label, txt):
        super().__init__()
        self.label = Paragraph(label, box_lbl)
        self.text = Paragraph(txt, box_txt)

    def wrap(self, aw, ah):
        inner = aw - 34
        self.lh = self.label.wrap(inner, ah)[1]
        self.th = self.text.wrap(inner, ah)[1]
        self.width, self.height = aw, 16 + self.lh + 6 + self.th + 17
        return self.width, self.height

    def draw(self):
        c = self.canv
        if PANEL == "rule":
            hline(c, 0, self.width, self.height - 1, HEAD, 1.6)
            hline(c, 0, self.width, 1, RULE, 0.8)
            y = self.height - 16 - self.lh
            self.label.drawOn(c, 0, y)
            self.text.drawOn(c, 0, y - 6 - self.th)
            return
        c.saveState()
        p = c.beginPath()
        path_rect(p, 0, 0, self.width, self.height, 6)
        c.clipPath(p, stroke=0, fill=0)
        c.setFillColor(BOX)
        c.rect(0, 0, self.width, self.height, stroke=0, fill=1)
        if KICKER == "bar":
            c.setFillColor(GOLD)
            c.rect(0, 0, 4, self.height, stroke=0, fill=1)
        c.restoreState()
        y = self.height - 16 - self.lh
        self.label.drawOn(c, 19, y)
        self.text.drawOn(c, 19, y - 6 - self.th)


class StatTiles(Flowable):
    def __init__(self, tiles):
        super().__init__()
        self.tiles = tiles

    def wrap(self, aw, ah):
        self.width, self.height = aw, 74
        return aw, 74

    def draw(self):
        c = self.canv
        gap = 10
        tw = (self.width - 2 * gap) / len(self.tiles)
        for i, (label, big, sub) in enumerate(self.tiles):
            x = i * (tw + gap)
            pad = 13
            if PANEL == "rule":
                hline(c, x, x + tw, self.height - 1, HEAD, 1.6)
                pad = 0
            else:
                c.setFillColor(BOX)
                rrect(c, x, 0, tw, self.height, 6, stroke=0, fill=1)
            text(c, x + pad, self.height - 20, label, 7.8, "Sans-Bold", GREY)
            text(c, x + pad, self.height - 47, big, 22, "Display", HEAD)
            text(c, x + pad, 12, sub, 8.2, colour=GREY)


class NiiBridge(Flowable):
    """Figure 1: waterfall of the 2025 change in income lines, in €m."""

    def wrap(self, aw, ah):
        self.width, self.height = aw, 178
        return aw, self.height

    def draw(self):
        c = self.canv
        x0, x1 = 30, 352
        yb, yt = 30, self.height - 10
        vmin, vmax = -1000, 100
        Y = lambda v: yb + (v - vmin) / (vmax - vmin) * (yt - yb)
        for v in (0, -250, -500, -750, -1000):
            hline(c, x0, x1, Y(v), AXIS if v == 0 else GRID, 0.8 if v == 0 else 0.6)
            text(c, x0 - 6, Y(v) - 2.6, "0" if v == 0 else "−" + num(abs(v), 0), 7.4, colour=GREY,
                 align="r")
        text(c, x0 - 6, yt + 2, "€m" if LANG == "en" else "€ mln", 7.4, colour=GREY, align="r")
        steps = [(L("Net interest", "Margine di"), L("income", "interesse"), 0, -NII_FALL, C_RED, 0),
                 (L("Fees", "Commissioni"), "", -NII_FALL, -NII_FALL + FEES_UP, C_TEAL, None),
                 (L("Insurance", "Assicurazioni"), "", -NII_FALL + FEES_UP,
                  -NII_FALL + FEES_UP + INS_UP, C_TEAL, None),
                 (L("Net change", "Variazione"), L("", "netta"), 0, -NII_FALL + FEES_UP + INS_UP,
                  C_BLUE, 0)]
        slot = (x1 - x0) / len(steps)
        bw = 30
        prev = None
        for i, (l1, l2, a, b, col, base) in enumerate(steps):
            cx = x0 + slot * (i + .5)
            bx = cx - bw / 2
            if prev is not None and i < 3:
                hline(c, prev[0], bx, Y(prev[1]), REF, 0.6, ([2, 2], 0))
            bar(c, bx, bw, Y(a), Y(b), col, None if base is None else Y(0))
            d = b - a
            lbl = ("+" if d > 0 else "−") + num(abs(d), 0)
            text(c, cx, Y(b) + 5 if d > 0 else Y(b) - 11, lbl, 8.6, "Sans-Bold", align="c")
            text(c, cx, 16, l1, 8, colour=INK, align="c")
            if l2:
                text(c, cx, 6, l2, 8, colour=INK, align="c")
            prev = (bx + bw, b)
        px = 378
        vline(c, px - 12, yb, yt, GRID)
        share = (FEES_UP + INS_UP) / NII_FALL
        text(c, px, yt - 34, f"{share * 100:.0f}%", 30, "Sans-Bold", HEAD)
        p = Paragraph(L("of the fall in net interest income was offset by higher fees and "
                        "insurance income.",
                        "del calo del margine di interesse è stato compensato da commissioni e "
                        "assicurazioni più alte."),
                      ParagraphStyle("x", parent=note_st, fontSize=8.8, leading=12.4, textColor=INK))
        p.wrap(self.width - px, 80)
        p.drawOn(c, px, yt - 46 - p.height)
        legend(c, px, yb + 18, [("sq", C_RED, L("Decrease", "Calo"))], 7.6)
        legend(c, px, yb + 4, [("sq", C_TEAL, L("Increase", "Aumento"))], 7.6)
        legend(c, px + 62, yb + 18, [("sq", C_BLUE, L("Net", "Netto"))], 7.6)


class ProfitBridge(Flowable):
    """Figure 2: reported history, then the bridge from reported to stress-test profit."""

    def wrap(self, aw, ah):
        self.width, self.height = aw, 226
        return aw, self.height

    def draw(self):
        c = self.canv
        x0, x1 = 24, self.width
        yb, yt = 54, self.height - 30
        vmax = 11
        Y = lambda v: yb + v / vmax * (yt - yb)
        for v in range(0, 11, 2):
            hline(c, x0, x1, Y(v), AXIS if v == 0 else GRID, 0.8 if v == 0 else 0.6)
            text(c, x0 - 6, Y(v) - 2.6, str(v), 7.4, colour=GREY, align="r")
        text(c, x0 - 6, Y(vmax) - 2.6, L("€bn", "€ mld"), 7.4, colour=GREY, align="r")
        items = [("2023", "", FY[2023][0], "t", C_SLATE, f"ROTE {FY[2023][1] * 100:.0f}%"),
                 ("2024", "", FY[2024][0], "t", C_SLATE, f"ROTE {FY[2024][1] * 100:.0f}%"),
                 ("2025", "", FY[2025][0], "t", C_SLATE, f"ROTE {FY[2025][1] * 100:.0f}%"),
                 (L("Reported", "Contabile"), L("4Q to Sep 26", "4 trim. a set. 26"), reported, "t",
                  C_BLUE, ""),
                 (L("One-off", "Beneficio"), L("tax benefit", "fiscale"), -TAX_ONE_OFF, "d", C_RED, ""),
                 (L("Underlying", "Ricorrente"), "", underlying, "t", C_TEAL, ""),
                 (L("Loan", "Rettifiche"), L("losses", "su crediti"), -credit_hit, "d", C_RED, ""),
                 (L("Market", "Valutazioni"), L("valuation", "di mercato"), -fv_hit, "d", C_RED, ""),
                 ("Stress", "test", stress, "t", C_AMBER, "")]
        slot = (x1 - x0) / len(items)
        bw = 24
        level, prev = 0, None
        for i, (l1, l2, v, kind, col, sub) in enumerate(items):
            cx = x0 + slot * (i + .5)
            bx = cx - bw / 2
            if kind == "t":
                a, b = 0, v
                level = v
            else:
                a, b = level, level + v
                level = b
            if prev is not None and i >= 4:
                hline(c, prev[0], bx, Y(prev[1]), REF, 0.6, ([2, 2], 0))
            bar(c, bx, bw, Y(a), Y(b), col, Y(0) if kind == "t" else None)
            if kind == "t":
                text(c, cx, Y(b) + 5, num(v), 8.6, "Sans-Bold", align="c")
            else:
                text(c, cx, Y(min(a, b)) - 11, signed(v), 8.6, "Sans-Bold", align="c")
            text(c, cx, yb - 13, l1, 7.9, "Sans-Bold" if kind == "t" and i >= 3 else "Sans",
                 align="c")
            if l2 or sub:
                text(c, cx, yb - 23, l2 or sub, 7.2, colour=GREY, align="c")
            prev = (bx + bw, b)
        gx = x0 + slot * 3
        vline(c, gx, yb - 30, yt + 22, GRID)
        text(c, x0, yt + 16, L("FULL-YEAR PROFIT", "UTILE ANNUALE"), 7.4, "Sans-Bold", GREY)
        text(c, gx + 10, yt + 16,
             L("FROM REPORTED TO LASTING PROFIT, FOUR QUARTERS TO SEP 2026",
               "DALL’UTILE CONTABILE A QUELLO DUREVOLE, 4 TRIMESTRI A SET. 2026"),
             7.4, "Sans-Bold", GREY)
        legend(c, x0, 6, [("sq", C_SLATE, L("Past years", "Anni precedenti")),
                          ("sq", C_BLUE, L("Reported", "Contabile")),
                          ("sq", C_RED, L("Adjustment", "Rettifica")),
                          ("sq", C_TEAL, L("Underlying", "Ricorrente")),
                          ("sq", C_AMBER, "Stress test")])


class ValueRange(Flowable):
    """Figure 3: value per share by lasting profit; dot at 12%, range 14% to 10%."""

    def wrap(self, aw, ah):
        self.width, self.height = aw, 196
        return aw, self.height

    def draw(self):
        c = self.canv
        lx = 150
        x0, x1 = lx + 14, self.width - 8
        dmin, dmax = 3.0, 7.0
        X = lambda v: x0 + (v - dmin) / (dmax - dmin) * (x1 - x0)
        yb, yt = 40, self.height - 22
        for v in (3, 4, 5, 6, 7):
            vline(c, X(v), yb, yt, GRID)
            text(c, X(v), yb - 12, f"€{v}", 7.6, colour=GREY, align="c")
        xp = X(PRICE)
        vline(c, xp, yb, yt + 4, REF, 1.2, ([5, 3], 0))
        text(c, xp, yt + 8, f"{L('Price', 'Prezzo')} {e(PRICE, 3)}", 8, "Sans-Bold", INK, "c")
        cs = cases()
        row_h = (yt - yb) / len(cs)
        for i, (name, p_) in enumerate(cs):
            y = yt - row_h * (i + .5)
            lo, mid, hi = value(p_, .14), value(p_, .12), value(p_, .10)
            text(c, 0, y + 1.5, name, 8.6, "Sans-Bold", INK)
            text(c, 0, y - 9, f"{bn(p_)} · {L('return', 'rendimento')} {pct(rote(p_))}", 7.4,
                 colour=GREY)
            c.setStrokeColor(C_RANGE)
            c.setLineWidth(5)
            c.setLineCap(1)
            c.line(X(lo), y, X(hi), y)
            c.setLineCap(0)
            if i == 0:
                text(c, X(lo), y + 7, "14%", 7, colour=GREY, align="c")
                text(c, X(hi), y + 7, "10%", 7, colour=GREY, align="c")
            dot(c, X(mid), y, C_BLUE, 4.6)
            white_label(c, X(mid), y - 15, e(mid), 8.4)
        legend(c, 0, 6, [("dot", C_BLUE, L("Value at a 12% required return",
                                           "Valore con rendimento richiesto del 12%")),
                         ("line", C_RANGE, L("Range from a 14% to a 10% required return",
                                             "Intervallo dal 14% al 10%")),
                         ("line", REF, L("Chart price", "Prezzo del grafico"))])


class PlanMap(Flowable):
    """Figure 5: the two entries and target, chart levels and valuation on one price scale."""

    def wrap(self, aw, ah):
        self.width, self.height = aw, 186
        return aw, self.height

    def draw(self):
        c = self.canv
        x0, x1 = 92, self.width - 8
        dmin, dmax = 4.5, 9.25
        X = lambda v: x0 + (v - dmin) / (dmax - dmin) * (x1 - x0)
        y_axis, y_val, y_lvl, y_plan = 30, 58, 104, 148
        for v in range(5, 10):
            vline(c, X(v), y_axis, y_plan + 14, GRID)
            text(c, X(v), y_axis - 11, f"€{v}", 7.6, colour=GREY, align="c")
        hline(c, x0, x1, y_axis, AXIS, 0.8)
        for y, name in ((y_plan, L("My plan", "Il mio piano")),
                        (y_lvl, L("Chart levels", "Livelli grafici")),
                        (y_val, L("Value at 12%", "Valore al 12%"))):
            text(c, 0, y - 3, name, 8.4, "Sans-Bold")
            hline(c, x0, x1, y, AXIS, 0.6)
        a, b = TARGET_BAND
        c.setFillColor(alpha(C_AMBER, 0.3))
        rrect(c, X(a), y_plan - 9, X(b) - X(a), 18, 3, stroke=0, fill=1)
        text(c, (X(a) + X(b)) / 2, y_plan + 14, f"{L('Target', 'Obiettivo')} {e(a)}–{e(b)}", 7.8,
             "Sans-Bold", align="c")
        xa0, xa1 = X(max(ENTRIES)) + 9, X(a) - 5
        c.setStrokeColor(REF)
        c.setLineWidth(1)
        c.line(xa0, y_plan, xa1, y_plan)
        c.setFillColor(REF)
        pth = c.beginPath()
        pth.moveTo(xa1 + 4, y_plan)
        pth.lineTo(xa1 - 3, y_plan + 3.2)
        pth.lineTo(xa1 - 3, y_plan - 3.2)
        pth.close()
        c.drawPath(pth, stroke=0, fill=1)
        up = [(b / x - 1) * 100 for x in ENTRIES]
        lbl = L(f"+{min(up):.0f}% to +{max(up):.0f}% to the top of the zone",
                f"da +{min(up):.0f}% a +{max(up):.0f}% fino al massimo della zona")
        white_label(c, (xa0 + xa1) / 2, y_plan - 2.6, lbl, 7.6, "Sans", colour=GREY)
        for v in sorted(ENTRIES):
            dot(c, X(v), y_plan, C_BLUE, 4)
        text(c, X(avg_entry), y_plan + 12,
             f"{L('Entries', 'Ingressi')} {e(min(ENTRIES), 3)} / {e(max(ENTRIES), 3)}", 7.6,
             "Sans-Bold", align="c")

        def tick(v, col):
            c.setFillColor(col)
            c.rect(X(v) - 1, y_lvl - 8, 2, 16, stroke=0, fill=1)

        for v in LOWER_LEVELS:
            tick(v, C_RED)
            text(c, X(v), y_lvl + 12, num(v), 7.2, align="c")
        ua, ub = UPPER_BAND
        c.setFillColor(alpha(C_AMBER, 0.3))
        c.rect(X(ua), y_lvl - 8, X(ub) - X(ua), 16, stroke=0, fill=1)
        text(c, (X(ua) + X(ub)) / 2, y_lvl + 12, f"{num(ua)}–{num(ub)}", 7.2, align="c")
        for v in UPPER_LEVELS:
            tick(v, C_AMBER)
            text(c, X(v), y_lvl + 12, num(v), 7.2, align="c")
        for v, side in ((value(underlying, .12), 1), (value(reported, .12), -1),
                        (value(STRONG, .12), 1)):
            dot(c, X(v), y_val, C_TEAL, 4)
            text(c, X(v), y_val + 9 if side > 0 else y_val - 15, num(v), 7.4, "Sans-Bold",
                 align="c")
        legend(c, 0, 2, [("dot", C_BLUE, L("My two entries", "I miei due ingressi")),
                         ("band", C_AMBER, L("Target zone", "Zona obiettivo")),
                         ("tick", C_RED, L("Support below", "Supporti")),
                         ("tick", C_AMBER, L("Resistance above", "Resistenze")),
                         ("dot", C_TEAL, L("Value per share at 12%", "Valore per azione al 12%"))],
               7.2)


class ShareBar(Flowable):
    """Tall segmented bar: share count today and new MPS shares."""

    def __init__(self, scale=1.0, legend_size=7.6):
        super().__init__()
        self.s, self.ls = scale, legend_size

    def wrap(self, aw, ah):
        self.width, self.height = aw, 50 * self.s
        return aw, self.height

    def draw(self):
        c = self.canv
        s = self.s
        total = SHARES + MPS_NEW_SHARES
        y, hgt = 22 * s, 26 * s
        w1 = self.width * SHARES / total
        c.setFillColor(C_BLUE)
        rrect(c, 0, y, w1 - 1, hgt, 4 * s, stroke=0, fill=1)
        c.setFillColor(C_AMBER)
        rrect(c, w1 + 1, y, self.width - w1 - 1, hgt, 4 * s, stroke=0, fill=1)
        text(c, 10 * s, y + hgt / 2 - 3.3 * s,
             L(f"{num(SHARES)}bn shares today", f"{num(SHARES)} mld di azioni oggi"), 9 * s,
             "Sans-Bold", white)
        text(c, w1 + 10 * s, y + hgt / 2 - 3.3 * s, L(f"+{num(MPS_NEW_SHARES)}bn new",
                                                       f"+{num(MPS_NEW_SHARES)} mld nuove"),
             9 * s, "Sans-Bold", HEAD)
        legend(c, 0, 4 * s, [("sq", C_BLUE, L("Shares today", "Azioni oggi")),
                             ("sq", C_AMBER, L(f"New shares if the MPS offer is fully accepted "
                                               f"(+{dil * 100:.0f}%)",
                                               f"Nuove azioni con adesione integrale all’offerta MPS "
                                               f"(+{dil * 100:.0f}%)"))], self.ls, s)


class Picture(Flowable):
    """Image with a hairline frame and rounded corners."""

    def __init__(self, path, w, h):
        super().__init__()
        self.path, self.w, self.h = str(path), w, h

    def wrap(self, aw, ah):
        return self.w, self.h

    def draw(self):
        c = self.canv
        c.saveState()
        p = c.beginPath()
        path_rect(p, 0, 0, self.w, self.h, 6)
        c.clipPath(p, stroke=0, fill=0)
        c.drawImage(self.path, 0, 0, self.w, self.h)
        c.restoreState()
        c.setStrokeColor(GRID)
        c.setLineWidth(0.8)
        rrect(c, 0, 0, self.w, self.h, 6, stroke=1, fill=0)


def table(rows, widths, heights=28, header_h=30, fills=None):
    t = Table(rows, colWidths=widths, rowHeights=[header_h] + [heights] * (len(rows) - 1))
    st = [("BACKGROUND", (0, 0), (-1, 0), HEAD),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("LEFTPADDING", (0, 0), (-1, -1), 11), ("RIGHTPADDING", (0, 0), (-1, -1), 11),
          ("ROUNDEDCORNERS", [5 * RADIUS, 5 * RADIUS, 0, 0])]
    for r in range(1, len(rows)):
        st.append(("BACKGROUND", (0, r), (-1, r), BOX if r % 2 else PAGE_BG))
        st.append(("LINEBELOW", (0, r), (-1, r), 0.6, RULE))
    for (cc, rr, colour) in fills or []:
        st.append(("BACKGROUND", (cc, rr), (cc, rr), colour))
    t.setStyle(TableStyle(st))
    return t


def C(s, style=cell):
    return Paragraph(s, style)


def figure(title, sub, chart, caption):
    return KeepTogether([P(title, fig_title), P(sub, fig_sub), chart, Spacer(1, 8), P(caption, cap)])


# ---------------------------------------------------------------- page decoration
def cover(c, doc):
    c.saveState()
    c.setFillColor(COVER_BG)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    text(c, LM, H - 66, L("INDEPENDENT CASE STUDY", "CASO DI STUDIO INDIPENDENTE"), 10, "Sans-Bold",
         COVER_INK)
    text(c, LM, H - 84, L("ISP  ·  EURONEXT MILAN  ·  FTSE MIB  ·  BANKS", "ISP  ·  EURONEXT MILAN  ·  FTSE MIB  ·  BANCHE"), 10, "Sans",
         PALE)
    draw_logo(c, W - LM, H - 85, 128)
    c.setFillColor(COVER_ACCENT)
    c.rect(LM, H - 109, 66, 1.6, stroke=0, fill=1)
    text(c, LM, H - 205, "Intesa Sanpaolo", 45, "Display", COVER_INK)
    text(c, LM, H - 265, L("at €5.50", "a €5,50"), 52, "Display", COVER_ACCENT)
    text(c, LM, H - 318, L("How much of the bank’s profit can last?",
                           "Quanta parte dell’utile può durare?"), 20, "Sans", COVER_INK)
    text(c, LM, H - 362, L("A financial and chart-based case study of one stock on Euronext Milan.",
                           "Un caso di studio finanziario e grafico su un titolo di Euronext Milan."),
         11.5, "Sans", PALE)
    hline(c, LM, W - LM, H - 430, COVER_RULE, 0.8)
    stats = [(e(PRICE, 3), L("CHART SNAPSHOT", "PREZZO DEL GRAFICO"),
              L("15 Dec 2026, 14:21 UTC", "15 dic 2026, 14:21 UTC")),
             (bn(underlying), L("UNDERLYING PROFIT", "UTILE RICORRENTE"),
              L("four quarters to Sep 2026", "4 trimestri a settembre 2026")),
             (bn(need_profit, 1), L("PROFIT THE PRICE NEEDS", "UTILE RICHIESTO DAL PREZZO"),
              L("at a 12% required return", "con rendimento richiesto del 12%"))]
    colw = CW / 3
    for i, (big, small, sub) in enumerate(stats):
        x = LM + i * colw + (0 if i == 0 else 16)
        if i:
            vline(c, LM + i * colw, H - 520, H - 455, COVER_RULE, 0.8)
        text(c, x, H - 482, big, 25, "Display", COVER_ACCENT)
        text(c, x, H - 502, small, 8.2, "Sans-Bold", COVER_INK)
        text(c, x, H - 516, sub, 8.2, "Sans", PALE)
    note = Paragraph(
        L(f"Underlying profit leaves out a one-off {mn(TAX_ONE_OFF * 1000)} tax benefit booked in "
          f"Q4 2025. The price needs about {bn(need_profit, 1)} of lasting annual profit at a 12% "
          f"required return and 2% long-run growth; on today’s underlying profit, the model gives "
          f"{e(value(underlying, .12))} per share.",
          f"L’utile ricorrente esclude un beneficio fiscale una tantum di {mn(TAX_ONE_OFF * 1000)} "
          f"contabilizzato nel quarto trimestre 2025. Il prezzo richiede circa {bn(need_profit, 1)} "
          f"di utile annuo durevole con un rendimento richiesto del 12% e una crescita di lungo "
          f"periodo del 2%; sull’utile ricorrente di oggi, il modello indica "
          f"{e(value(underlying, .12))} per azione."),
        ParagraphStyle("cn", fontName="Sans", fontSize=9.6, leading=14.4, textColor=PALE))
    note.wrap(440, 100)
    note.drawOn(c, LM, H - 548 - note.height)
    c.setFillColor(COVER_ACCENT)
    c.rect(LM, H - 671, 62, 1.6, stroke=0, fill=1)
    text(c, LM, H - 708, "Pedram Kojouri", 22, "Display", COVER_INK)
    text(c, LM, H - 733, L("Independent Data Analytics Portfolio Project",
                           "Progetto indipendente di portfolio in Data Analytics"), 11, "Sans", PALE)
    text(c, LM, H - 752, L("December 2026  ·  Educational study, not investment advice",
                           "Dicembre 2026  ·  Studio formativo, non è consulenza finanziaria"), 9.6,
         "Sans", PALE)
    text(c, LM, H - 781, "linkedin.com/in/pedram-kojouri", 10, "Sans-Bold", COVER_ACCENT)
    c.setFillColor(COVER_ACCENT)
    c.rect(0, 0, W, 5, stroke=0, fill=1)
    c.restoreState()


def inner(c, doc):
    c.saveState()
    if PAGE_BG != white:
        c.setFillColor(PAGE_BG)
        c.rect(0, 0, W, H, stroke=0, fill=1)
    text(c, LM, H - 40, "PEDRAM KOJOURI", 8.6, "Sans-Bold", HEAD)
    text(c, W - LM, H - 40, "linkedin.com/in/pedram-kojouri", 8.6, "Sans", BLUE_TXT, "r")
    hline(c, LM, W - LM, H - 50, RULE, 0.8)
    hline(c, LM, W - LM, 44, RULE, 0.8)
    text(c, LM, 27, L("INTESA SANPAOLO (ISP)   /   INDEPENDENT CASE STUDY",
                      "INTESA SANPAOLO (ISP)   /   CASO DI STUDIO INDIPENDENTE"), 7.6, "Sans-Bold", GREY)
    text(c, W - LM, 27, f"{doc.page - 1:02d}", 8.4, "Sans-Bold", BLUE_TXT, "r")
    c.setFillColor(GOLD)
    c.rect(W - LM - 22, 40, 22, 4, stroke=0, fill=1)
    c.restoreState()


# ---------------------------------------------------------------- story
def story():
    S = [NextPageTemplate("inner"), PageBreak()]
    u12 = e(value(underlying, .12))

    # --- 01 Investment view
    S += [Kicker(L("INVESTMENT VIEW", "LA MIA TESI")),
          P(L("Why €5.50 caught my attention", "Perché €5,50 mi ha colpito"), h1),
          P(L("I started with a simple question. After the recent decline, had Intesa Sanpaolo reached "
              "a price where the return could justify the risk? My daily chart put the stock near an "
              "area I was already watching. I then read the bank’s accounts to see whether its "
              "earnings could support that price.",
              "Sono partito da una domanda semplice. Dopo il recente calo, Intesa Sanpaolo aveva "
              "raggiunto un prezzo in cui il rendimento poteva giustificare il rischio? Il mio grafico "
              "giornaliero mostrava il titolo vicino a un’area che stavo già osservando. Ho poi letto i "
              "conti della banca per capire se gli utili potevano sostenere quel prezzo.")),
          Callout(L("MY VIEW", "LA MIA VISIONE"),
                  L(f"At about <b>€5.50</b>, I see Intesa as close to fair value rather than clearly "
                    f"cheap. The price makes sense if the bank keeps earning about "
                    f"<b>{bnw(need_profit)}</b> a year. Its underlying profit today is closer to "
                    f"{bnw(underlying)}. I see upside only if lasting profit grows, or if a required "
                    f"return below about {pct(implied_r)} is reasonable.",
                    f"A circa <b>€5,50</b> vedo Intesa vicina al valore equo, non chiaramente a "
                    f"sconto. Il prezzo ha senso se la banca continua a guadagnare circa "
                    f"<b>{bnw(need_profit)}</b> l’anno. Oggi il suo utile ricorrente è più vicino a "
                    f"{bnw(underlying)}. Vedo margini di rialzo solo se l’utile durevole cresce, oppure "
                    f"se è ragionevole un rendimento richiesto inferiore a circa il {pct(implied_r)}.")),
          Spacer(1, 12),
          StatTiles([(L("UNDERLYING P/E", "P/E SULL’UTILE RICORRENTE"), num(mcap / underlying, 1) + "×",
                      L(f"{num(mcap / reported, 1)}× on reported profit",
                        f"{num(mcap / reported, 1)}× sull’utile contabile")),
                     (L("VALUE AT 12% REQUIRED RETURN", "VALORE AL 12% RICHIESTO"), u12,
                      L(f"vs. a chart price of {e(PRICE, 3)}", f"contro un prezzo di {e(PRICE, 3)}")),
                     (L("RETURN THE PRICE IMPLIES", "RENDIMENTO IMPLICITO"), pct(implied_r),
                      L("a year, on underlying profit", "annuo, sull’utile ricorrente"))]),
          Spacer(1, 12),
          P(L("What the numbers say", "Cosa dicono i numeri"), h2),
          P(L(f"The bank reported <b>{bn(reported)}</b> of profit in the four quarters to September "
              f"2026. That includes a one-off {mn(TAX_ONE_OFF * 1000)} tax benefit from Q4 2025. "
              f"Without it, underlying profit is about <b>{bn(underlying)}</b>. A stress test with "
              f"higher loan losses and less income from market valuations takes it to about "
              f"<b>{bn(stress)}</b>. ",
              f"Nei quattro trimestri fino a settembre 2026 la banca ha riportato un utile di "
              f"<b>{bn(reported)}</b>. La cifra include un beneficio fiscale una tantum di "
              f"{mn(TAX_ONE_OFF * 1000)} nel quarto trimestre 2025. Senza di esso, l’utile ricorrente "
              f"è di circa <b>{bn(underlying)}</b>. Uno stress test con più rettifiche su crediti e "
              f"meno proventi da valutazioni di mercato lo porta a circa <b>{bn(stress)}</b>. ")
            + ref(1, 3, 5)),
          P(L(f"My valuation measures profit against the same €2.90 tangible book value per share "
              f"that it uses as its anchor. To justify {e(PRICE, 3)} at a 12% required return, Intesa "
              f"needs a lasting return of about {pct(need_rote)} on that book, or roughly "
              f"{bnw(need_profit)} a year. ",
              f"La mia valutazione misura l’utile rispetto allo stesso valore contabile tangibile di "
              f"€2,90 per azione che usa come base. Per giustificare {e(PRICE, 3)} con un rendimento "
              f"richiesto del 12%, Intesa deve ottenere un rendimento durevole di circa il "
              f"{pct(need_rote)} su quel patrimonio, cioè circa {bnw(need_profit)} l’anno. ")
            + ref(2, 4, 8)),
          Spacer(1, 2),
          P(L("Contents", "Indice"), h2)]
    toc_rows = [(L("Where the bank earns its money", "Da dove arrivano i ricavi della banca"), 2),
                (L("How much of the profit can last?", "Quanta parte dell’utile può durare?"), 3),
                (L("What reaches each shareholder?", "Cosa arriva a ogni azionista?"), 4),
                (L("What would justify the price?", "Cosa giustificherebbe il prezzo?"), 5),
                (L("What I see on the chart", "Cosa vedo sul grafico"), 6),
                (L("Two entries, one distant target", "Due ingressi, un obiettivo lontano"), 7),
                (L("What would change my view?", "Cosa cambierebbe la mia visione?"), 8),
                (L("Method and sources", "Metodo e fonti"), 9)]
    t = Table([[Paragraph(f'<font color="{hx(GREY)}">{i:02d}</font>&nbsp;&nbsp;&nbsp;{a}', toc),
                Paragraph(str(b), toc_n)] for i, (a, b) in enumerate(toc_rows, 1)],
              colWidths=[CW - 40, 40], rowHeights=18.5)
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.6, RULE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    S += [t, PageBreak()]

    # --- 02 Business
    S += [Kicker(L("THE BUSINESS", "IL BUSINESS")),
          P(L("Where the bank earns its money", "Da dove arrivano i ricavi della banca"), h1),
          P(L("Intesa earns money from the difference between what it receives in interest and what "
              "it pays for funding. It also earns fees from banking and investment services and "
              "income from insurance. I wanted to know how much those other sources helped when "
              "interest income fell. ",
              "Intesa guadagna dalla differenza tra gli interessi che incassa e quelli che paga per "
              "finanziarsi. Incassa anche commissioni su servizi bancari e di investimento e proventi "
              "dalle assicurazioni. Volevo capire quanto queste altre fonti abbiano aiutato quando il "
              "margine di interesse è sceso. ") + ref(1)),
          figure(L("Fees and insurance covered most of the fall in interest income",
                   "Commissioni e assicurazioni hanno compensato gran parte del calo degli interessi"),
                 L("Change in operating income lines, full-year 2025 vs. full-year 2024, € million, "
                   "before tax",
                   "Variazione delle voci di ricavo operativo, esercizio 2025 rispetto al 2024, milioni "
                   "di euro, prima delle imposte"),
                 NiiBridge(),
                 L(f"Figure 1. Net interest income fell {mn(NII_FALL)}. Fees rose {mn(FEES_UP)} and "
                   f"insurance income rose {mn(INS_UP)}, leaving a net fall of "
                   f"{mn(NII_FALL - FEES_UP - INS_UP)}. ",
                   f"Figura 1. Il margine di interesse è sceso di {mn(NII_FALL)}. Le commissioni sono "
                   f"salite di {mn(FEES_UP)} e il risultato assicurativo di {mn(INS_UP)}, con un calo "
                   f"netto di {mn(NII_FALL - FEES_UP - INS_UP)}. ") + ref(1)),
          P(L(f"Another line helped. The result on financial assets and liabilities measured at "
              f"market value improved by <b>{mn(FV_2025)}</b> in 2025. That line can move sharply. It "
              f"showed a {mn(FV_Q2_26)} gain in the second quarter of 2026 and a "
              f"{mn(abs(FV_Q3_26))} loss in the third quarter. ",
              f"Ha aiutato anche un’altra voce. Il risultato delle attività e passività valutate al "
              f"fair value è migliorato di <b>{mn(FV_2025)}</b> nel 2025. È una voce che può muoversi "
              f"bruscamente: ha registrato un utile di {mn(FV_Q2_26)} nel secondo trimestre 2026 e "
              f"una perdita di {mn(abs(FV_Q3_26))} nel terzo. ") + ref(1, 3)),
          Spacer(1, 4),
          Callout(L("WHAT I LEARNED", "COSA HO IMPARATO"),
                  L("Fees and insurance gave the bank a real buffer. I would still test a year in which "
                    "they grow more slowly and gains from market valuations are smaller.",
                    "Commissioni e assicurazioni hanno dato alla banca un vero cuscinetto. Vorrei "
                    "comunque testare un anno in cui crescono più lentamente e i guadagni da "
                    "valutazioni di mercato sono più contenuti.")),
          PageBreak()]

    # --- 03 Earnings quality
    S += [Kicker(L("EARNINGS QUALITY", "QUALITÀ DEGLI UTILI")),
          P(L("How much of the profit can last?", "Quanta parte dell’utile può durare?"), h1),
          P(L(f"Reported profit has risen every year since 2023. The question is how much of the "
              f"latest {bn(reported)} would survive a normal year without one-off items, and a "
              f"weaker one. ",
              f"L’utile contabile è cresciuto ogni anno dal 2023. La domanda è quanta parte degli "
              f"ultimi {bn(reported)} resisterebbe in un anno normale senza voci una tantum, e in uno "
              f"più debole. ") + ref(1, 2, 3)),
          figure(L("From reported to lasting profit", "Dall’utile contabile all’utile durevole"),
                 L("Net profit, € billion. Bars start at zero; adjustments are after an assumed 30% "
                   "tax effect.",
                   "Utile netto, miliardi di euro. Le barre partono da zero; le rettifiche sono al "
                   "netto di un effetto fiscale ipotizzato del 30%."),
                 ProfitBridge(),
                 L(f"Figure 2. Full-year return on tangible equity (ROTE) as reported by the bank, "
                   f"whose denominator excludes AT1 capital and profit for the period, so it runs "
                   f"higher than the return I use on page 5. Reported four-quarter profit adds "
                   f"{bn(Q4_2025, 3)} in Q4 2025 to {bn(NINE_M_2026, 3)} in the first nine months of "
                   f"2026. ",
                   f"Figura 2. ROTE annuale come riportato dalla banca, il cui denominatore esclude il "
                   f"capitale AT1 e l’utile del periodo: per questo è più alto del rendimento che uso a "
                   f"pagina 5. L’utile dei quattro trimestri somma {bn(Q4_2025, 3)} del quarto "
                   f"trimestre 2025 e {bn(NINE_M_2026, 3)} dei primi nove mesi del 2026. ")
                 + ref(1, 2, 3)),
          P(L(f"<b>One-off tax benefit.</b> Q4 2025 included a {mn(TAX_ONE_OFF * 1000)} tax benefit. "
              f"It will not repeat, so I remove it first. It also lifts 2025: on the bank’s own "
              f"definition, the 22% return would be about {pct(rote_2025_ex)} without it. ",
              f"<b>Beneficio fiscale una tantum.</b> Il quarto trimestre 2025 includeva un beneficio "
              f"fiscale di {mn(TAX_ONE_OFF * 1000)}. Non si ripeterà, quindi lo tolgo per primo. "
              f"Gonfia anche il 2025: secondo la definizione della banca, il ROTE del 22% sarebbe "
              f"circa il {pct(rote_2025_ex)} senza di esso. ") + ref(1)),
          P(L(f"<b>Loan losses.</b> On about €{num(LOANS, 0)} billion of customer loans, I move the "
              f"annual loss rate from {pct(COR_BASE, 2)} to {pct(COR_STRESS, 2)}, costing about "
              f"{mn(credit_hit * 1000)} after tax. <b>Market-valuation income.</b> I remove the "
              f"{mn(FV_IMPROVEMENT * 1000)} year-on-year improvement in that line over the first nine "
              f"months of 2026, or {mn(fv_hit * 1000)} after tax. ",
              f"<b>Rettifiche su crediti.</b> Su circa €{num(LOANS, 0)} miliardi di crediti alla "
              f"clientela, porto il costo del rischio annuo dallo {pct(COR_BASE, 2)} allo "
              f"{pct(COR_STRESS, 2)}, con un costo di circa {mn(credit_hit * 1000)} dopo le imposte. "
              f"<b>Proventi da valutazioni di mercato.</b> Tolgo il miglioramento di "
              f"{mn(FV_IMPROVEMENT * 1000)} su base annua di questa voce nei primi nove mesi del "
              f"2026, pari a {mn(fv_hit * 1000)} dopo le imposte. ") + ref(3)),
          Callout(L("RESULT OF THE TEST", "RISULTATO DEL TEST"),
                  L(f"<b>{bn(reported)} → {bn(underlying)} → {bn(stress)}.</b> I use the underlying "
                    f"{bn(underlying)} as my base for what can last. The stress test shows a weaker "
                    f"year, not a forecast.",
                    f"<b>{bn(reported)} → {bn(underlying)} → {bn(stress)}.</b> Uso l’utile ricorrente "
                    f"di {bn(underlying)} come base per ciò che può durare. Lo stress test mostra un "
                    f"anno più debole, non una previsione.")),
          PageBreak()]

    # --- 04 Dividends
    div_rows = [[C(L("Annual group profit", "Utile annuo del gruppo"), cell_h),
                 C(L("70% paid in cash", "70% in contanti"), cell_hr),
                 C(L("75% paid in cash", "75% in contanti"), cell_hr)]]
    for lbl, p_ in cases():
        div_rows.append([C(f"{bn(p_)}  ·  {lbl.lower()}"), C(e(p_ * .70 / SHARES), cell_r),
                         C(e(p_ * .75 / SHARES), cell_r)])
    S += [Kicker(L("DIVIDENDS AND OWNERSHIP", "DIVIDENDI E AZIONARIATO")),
          P(L("What reaches each shareholder?", "Cosa arriva a ogni azionista?"), h1),
          P(L(f"Intesa paid <b>{e(DPS_2025, 3)} per share</b> for 2025. Compared with the chart price "
              f"of {e(PRICE, 3)}, that is a <b>{pct(DPS_2025 / PRICE)} gross historical dividend "
              f"yield</b>. That payout came from 2025 profit, which included the one-off tax benefit. "
              f"The {e(DPS_NOV_2026)} paid in November 2026 was the first part of the dividend for "
              f"2026. ",
              f"Intesa ha pagato <b>{e(DPS_2025, 3)} per azione</b> per il 2025. Rispetto al prezzo "
              f"del grafico di {e(PRICE, 3)}, è un <b>rendimento da dividendo lordo storico del "
              f"{pct(DPS_2025 / PRICE)}</b>. Quel dividendo veniva dall’utile 2025, che includeva il "
              f"beneficio fiscale una tantum. I {e(DPS_NOV_2026)} pagati a novembre 2026 sono stati "
              f"la prima parte del dividendo per il 2026. ") + ref(4, 5)),
          table(div_rows, [CW - 220, 110, 110]),
          Spacer(1, 7),
          P(L(f"Table 1. Illustrative cash dividend per share, before tax, on {num(SHARES, 3)} billion "
              f"shares held fixed. Dividends are paid on each year’s reported profit, so a year "
              f"without one-off items sits closer to the underlying row. The bank’s 2026–2029 plan "
              f"aims for 75% of profit in cash dividends and 20% in buybacks, subject to earnings, "
              f"capital and approvals. ",
              f"Tabella 1. Dividendo in contanti illustrativo per azione, al lordo delle imposte, su "
              f"{num(SHARES, 3)} miliardi di azioni costanti. I dividendi si pagano sull’utile "
              f"contabile di ogni anno, quindi un anno senza voci una tantum è più vicino alla riga "
              f"ricorrente. Il piano 2026–2029 punta a distribuire il 75% dell’utile in dividendi in "
              f"contanti e il 20% in buyback, subordinatamente a utili, capitale e autorizzazioni. ")
            + ref(5, 6), cap),
          P(L("Why the pending MPS offer matters to Intesa",
              "Perché l’offerta pendente su MPS conta per Intesa"), h2),
          P(L(f"If the offer is fully accepted, Intesa would issue about <b>{num(MPS_NEW_SHARES)} "
              f"billion</b> new shares, <b>{dil * 100:.0f}%</b> more than today. To keep profit per "
              f"share flat, the combined group would need about <b>{bnw(mps_need_u)}</b> of extra "
              f"annual net profit on the underlying base ({bnw(mps_need_r)} on reported profit). I "
              f"would compare that threshold with the deal’s actual contribution after funding and "
              f"integration costs. ",
              f"Se l’offerta fosse accettata integralmente, Intesa emetterebbe circa "
              f"<b>{num(MPS_NEW_SHARES)} miliardi</b> di nuove azioni, il <b>{dil * 100:.0f}%</b> in "
              f"più di oggi. Per mantenere invariato l’utile per azione, il gruppo combinato avrebbe "
              f"bisogno di circa <b>{bnw(mps_need_u)}</b> di utile netto annuo aggiuntivo sulla base "
              f"ricorrente ({bnw(mps_need_r)} sull’utile contabile). Confronterei questa soglia con "
              f"il contributo effettivo dell’operazione dopo i costi di finanziamento e "
              f"integrazione. ") + ref(5, 7)),
          ShareBar(),
          Spacer(1, 14),
          Callout(L("WHAT I WATCH", "COSA OSSERVO"),
                  L(f"Intesa reported a core capital ratio of <b>{pct(CET1)}</b> in September after "
                    f"allowing for distributions accrued in the first nine months. Its plan aims to "
                    f"keep that ratio above {pct(CET1_FLOOR)}. Capital helps determine how much cash "
                    f"the bank can return. ",
                    f"A settembre Intesa ha riportato un coefficiente di capitale primario (CET1) del "
                    f"<b>{pct(CET1)}</b>, dopo aver considerato le distribuzioni maturate nei primi "
                    f"nove mesi. Il piano punta a mantenerlo sopra il {pct(CET1_FLOOR)}. Il capitale "
                    f"aiuta a determinare quanta liquidità la banca può restituire. ") + ref(3, 6)),
          PageBreak()]

    # --- 05 Valuation
    S += [Kicker(L("VALUATION", "VALUTAZIONE")),
          P(L("What would justify the price?", "Cosa giustificherebbe il prezzo?"), h1),
          P(L(f"I start with the bank’s reported tangible book value of about <b>€2.90 per ordinary "
              f"share</b> in September, or about {bnw(tang_eq)} in total. Then I ask how much a buyer "
              f"should pay for the profit Intesa can earn on that equity over time. At "
              f"{e(PRICE, 3)}, the stock traded at about <b>{num(p_tbv)} times</b> this book "
              f"value. ",
              f"Parto dal valore contabile tangibile riportato dalla banca, circa <b>€2,90 per azione "
              f"ordinaria</b> a settembre, ovvero circa {bnw(tang_eq)} in totale. Poi mi chiedo quanto "
              f"un acquirente dovrebbe pagare per l’utile che Intesa può generare su quel patrimonio "
              f"nel tempo. A {e(PRICE, 3)} il titolo valeva circa <b>{num(p_tbv)} volte</b> questo "
              f"valore contabile. ") + ref(4, 8)),
          P(L("Measuring return on the same base", "Misurare il rendimento sulla stessa base"), h2),
          P(L(f"The bank’s 22% return for 2025 divides profit by a smaller base that excludes AT1 "
              f"capital and the period’s profit. Applied to the €2.90 book, 22% would imply about "
              f"{bnw(ROTE_2025_BANK * tang_eq)} of annual profit, more than Intesa has reported in any "
              f"period here. So I measure return as profit divided by {bnw(tang_eq)}. Price-to-book "
              f"divided by price-to-earnings gives the same answer: about "
              f"{pct(p_tbv / (mcap / reported))} on reported profit. ",
              f"Il ROTE del 22% del 2025 divide l’utile per una base più piccola, che esclude il "
              f"capitale AT1 e l’utile del periodo. Applicato al patrimonio di €2,90 per azione, il "
              f"22% implicherebbe circa {bnw(ROTE_2025_BANK * tang_eq)} di utile annuo, più di quanto "
              f"Intesa abbia riportato in qualsiasi periodo qui considerato. Per questo misuro il "
              f"rendimento come utile diviso {bnw(tang_eq)}. Il rapporto prezzo/patrimonio diviso il "
              f"rapporto prezzo/utili dà lo stesso risultato: circa il "
              f"{pct(p_tbv / (mcap / reported))} sull’utile contabile. ") + ref(2, 4)),
          figure(L("At a 12% required return, even the stronger case only matches the price",
                   "Con un rendimento richiesto del 12%, anche lo scenario migliore eguaglia appena "
                   "il prezzo"),
                 L("Standalone value per share for each level of lasting annual profit, 2% long-run "
                   "growth",
                   "Valore stand-alone per azione per ogni livello di utile annuo durevole, crescita "
                   "di lungo periodo del 2%"),
                 ValueRange(),
                 L(f"Figure 3. Return = annual profit ÷ {bn(tang_eq, 1)} tangible equity. The model "
                   f"uses the September book value as a proxy for the reference date and does not roll "
                   f"it forward for the October buyback or the November dividend. Full grid in Table "
                   f"3, page 9. ",
                   f"Figura 3. Rendimento = utile annuo ÷ {bn(tang_eq, 1)} di patrimonio tangibile. Il "
                   f"modello usa il valore contabile di settembre come approssimazione per la data di "
                   f"riferimento e non lo aggiorna per il buyback di ottobre né per il dividendo di "
                   f"novembre. Griglia completa nella Tabella 3, pagina 9. ") + ref(4, 5, 8)),
          P(L(f"At a 12% required return, {e(PRICE, 3)} needs a lasting return of about "
              f"<b>{pct(need_rote)}</b>, or about <b>{bnw(need_profit)}</b> of profit a year, "
              f"{(need_profit / underlying - 1) * 100:.0f}% above the underlying base. The 12% is a "
              f"cautious scenario, not a measured cost of equity. The price implies its own: on "
              f"underlying profit, a buyer at {e(PRICE, 3)} accepts about <b>{pct(implied_r)} a "
              f"year</b>. ",
              f"Con un rendimento richiesto del 12%, {e(PRICE, 3)} richiede un rendimento durevole di "
              f"circa il <b>{pct(need_rote)}</b>, cioè circa <b>{bnw(need_profit)}</b> di utile "
              f"l’anno, il {(need_profit / underlying - 1) * 100:.0f}% sopra la base ricorrente. Il "
              f"12% è uno scenario prudente, non una stima del costo del capitale. Il prezzo ne "
              f"implica uno proprio: sull’utile ricorrente, chi compra a {e(PRICE, 3)} accetta circa "
              f"il <b>{pct(implied_r)} annuo</b>. ") + ref(8)),
          Callout(L("MY READING", "LA MIA LETTURA"),
                  L(f"Around €5.50, the stock looks close to fair value on today’s underlying profit, "
                    f"not clearly cheap. Upside depends on lasting profit growing toward "
                    f"{bnw(need_profit)} while loan losses stay low.",
                    f"Intorno a €5,50 il titolo sembra vicino al valore equo sull’utile ricorrente di "
                    f"oggi, non chiaramente a sconto. Il potenziale rialzo dipende da un utile durevole "
                    f"in crescita verso {bnw(need_profit)}, con rettifiche su crediti contenute.")),
          PageBreak()]

    # --- 06 Chart
    img_w = CW
    img_h = img_w * CHART_H / CHART_W
    plan_rows = [[C(L("Point", "Punto"), cell_h), C(L("Price", "Prezzo"), cell_hr),
                  C(L(f"To target {e(TARGET_BAND[1], 3)}", f"Fino all’obiettivo {e(TARGET_BAND[1], 3)}"),
                    cell_hr),
                  C(L(f"To support {e(SUPPORT_BAND, 3)}", f"Fino al supporto {e(SUPPORT_BAND, 3)}"),
                    cell_hr)]]
    for name, v in ((L("Entry 1", "Ingresso 1"), ENTRIES[0]), (L("Entry 2", "Ingresso 2"), ENTRIES[1]),
                    (L("Average of both", "Media dei due"), avg_entry)):
        plan_rows.append([C(name), C(e(v, 3), cell_r),
                          C("+" + num((TARGET_BAND[1] / v - 1) * 100, 1) + "%", cell_r),
                          C("−" + num((1 - SUPPORT_BAND / v) * 100, 1) + "%", cell_r)])
    S += [Kicker(L("PRICE AND RISK", "PREZZO E RISCHIO")),
          P(L("What I see on the chart", "Cosa vedo sul grafico"), h1),
          P(L(f"The stock was <b>{e(PRICE, 3)}</b> on <b>15 December 2026 at 14:21 UTC</b>, about "
              f"{(1 - PRICE / PEAK) * 100:.0f}% below its August–September high near {e(PEAK)}. I have "
              f"not separated the causes of that fall. One candidate is the pending MPS offer: a "
              f"{dil * 100:.0f}% share issue changes what each share owns, and my valuation is "
              f"standalone. ",
              f"Il titolo valeva <b>{e(PRICE, 3)}</b> il <b>15 dicembre 2026 alle 14:21 UTC</b>, "
              f"circa il {(1 - PRICE / PEAK) * 100:.0f}% sotto il massimo di agosto–settembre, vicino "
              f"a {e(PEAK)}. Non ho separato le cause di questo calo. Una possibile causa è l’offerta "
              f"pendente su MPS: un’emissione di azioni del {dil * 100:.0f}% cambia ciò che ogni azione "
              f"possiede, e la mia valutazione è stand-alone. ") + ref(7, 9)),
          Picture(SIX_H_CLEAN, img_w, img_h),
          Spacer(1, 6),
          P(L(f"Figure 4. Author’s annotated TradingView 6-hour chart for ISP, Euronext Milan, 15 "
              f"December 2026 at 15:00 UTC, when the price was {e(PRICE_6H, 3)}. The previous day’s "
              f"reference close was {e(PREV_CLOSE, 3)}. Chart created with TradingView. ",
              f"Figura 4. Grafico TradingView a 6 ore di ISP su Euronext Milan, annotato dall’autore, "
              f"15 dicembre 2026 alle 15:00 UTC, quando il prezzo era {e(PRICE_6H, 3)}. La chiusura "
              f"di riferimento del giorno precedente era {e(PREV_CLOSE, 3)}. Grafico creato con "
              f"TradingView. ") + ref(9, 10), cap),
          P(L(f"On the 6-hour chart I mark <b>two points</b> where I find the price interesting: "
              f"<b>{e(ENTRIES[0], 3)}</b> and <b>{e(ENTRIES[1], 3)}</b>. Below them, the marked "
              f"supports are {e(LOWER_LEVELS[2], 3)}, {e(LOWER_LEVELS[1], 3)} and "
              f"{e(LOWER_LEVELS[0], 3)}. Above, a recovery could first meet selling near "
              f"{e(UPPER_LEVELS[0])} and {e(UPPER_BAND[0])}–{e(UPPER_BAND[1])}, then "
              f"{e(UPPER_LEVELS[1])} and {e(UPPER_LEVELS[2])}. The plan’s target zone is "
              f"<b>{e(TARGET_BAND[0])}–{e(TARGET_BAND[1])}</b>. ",
              f"Sul grafico a 6 ore segno <b>due punti</b> in cui trovo il prezzo interessante: "
              f"<b>{e(ENTRIES[0], 3)}</b> e <b>{e(ENTRIES[1], 3)}</b>. Sotto, i supporti segnati sono "
              f"{e(LOWER_LEVELS[2], 3)}, {e(LOWER_LEVELS[1], 3)} e {e(LOWER_LEVELS[0], 3)}. Sopra, un "
              f"recupero potrebbe incontrare vendite prima vicino a {e(UPPER_LEVELS[0])} e "
              f"{e(UPPER_BAND[0])}–{e(UPPER_BAND[1])}, poi a {e(UPPER_LEVELS[1])} e "
              f"{e(UPPER_LEVELS[2])}. La zona obiettivo del piano è "
              f"<b>{e(TARGET_BAND[0])}–{e(TARGET_BAND[1])}</b>. ") + ref(10)),
          table(plan_rows, [CW - 360, 80, 140, 140]),
          Spacer(1, 7),
          P(L("Table 2. Price distances before costs and dividends. The support band is a level I "
              "watch, not a guaranteed exit: a price gap can carry the stock below it.",
              "Tabella 2. Distanze di prezzo prima di costi e dividendi. La banda di supporto è un "
              "livello che osservo, non un’uscita garantita: un gap di prezzo può portare il titolo "
              "sotto di essa."), cap),
          PageBreak()]

    # --- 07 Plan vs value
    S += [Kicker(L("PLAN VS. VALUE", "PIANO E VALORE")),
          P(L("Two entries, one distant target", "Due ingressi, un obiettivo lontano"), h1),
          P(L(f"My chart plan has two entry points, {e(ENTRIES[0], 3)} and {e(ENTRIES[1], 3)}, and a "
              f"target zone of {e(TARGET_BAND[0])}–{e(TARGET_BAND[1])}. From the average entry, the "
              f"distance to the top of the target is about <b>{num(plan_ratio, 1)} times</b> the "
              f"distance to the support band near {e(SUPPORT_BAND)}. ",
              f"Il mio piano grafico ha due punti di ingresso, {e(ENTRIES[0], 3)} e "
              f"{e(ENTRIES[1], 3)}, e una zona obiettivo di {e(TARGET_BAND[0])}–{e(TARGET_BAND[1])}. "
              f"Dal prezzo medio di ingresso, la distanza dal massimo dell’obiettivo è circa "
              f"<b>{num(plan_ratio, 1)} volte</b> la distanza dalla banda di supporto vicino a "
              f"{e(SUPPORT_BAND)}. ") + ref(10)),
          figure(L("The entries sit near the valuation; the target sits far above it",
                   "Gli ingressi sono vicini alla valutazione; l’obiettivo è molto più in alto"),
                 L(f"Price per share, €. Value at a 12% required return: underlying, reported and "
                   f"stronger case. The stress-test value ({e(value(stress, .12))}) is off the left of "
                   f"the scale.",
                   f"Prezzo per azione, €. Valore con rendimento richiesto del 12%: ricorrente, "
                   f"contabile e scenario migliore. Il valore dello stress test "
                   f"({e(value(stress, .12))}) è fuori scala a sinistra."),
                 PlanMap(),
                 L("Figure 5. My two entries and target from the 6-hour chart, the chart levels around "
                   "them, and the standalone values from Figure 3, on one price scale. ",
                   "Figura 5. I miei due ingressi e l’obiettivo dal grafico a 6 ore, i livelli grafici "
                   "vicini e i valori stand-alone della Figura 3, su un’unica scala di prezzo. ")
                 + ref(8, 10)),
          P(L(f"The valuation does not reach the target. At {e(TARGET_BAND[1])}, Intesa would trade at "
              f"about <b>{num(t_pb, 1)} times</b> tangible book. At a 12% required return that needs "
              f"a lasting return of about {pct(t_rote12, 0)}, or roughly "
              f"<b>{bnw(t_rote12 * tang_eq)}</b> of annual profit, against {bnw(underlying)} "
              f"underlying today. Even at 10% it needs about {bnw(t_rote10 * tang_eq)}. ",
              f"La valutazione non arriva all’obiettivo. A {e(TARGET_BAND[1])} Intesa varrebbe circa "
              f"<b>{num(t_pb, 1)} volte</b> il patrimonio tangibile. Con un rendimento richiesto del "
              f"12% servirebbe un rendimento durevole di circa il {pct(t_rote12, 0)}, cioè circa "
              f"<b>{bnw(t_rote12 * tang_eq)}</b> di utile annuo, contro {bnw(underlying)} di utile "
              f"ricorrente oggi. Anche al 10% servirebbero circa {bnw(t_rote10 * tang_eq)}. ")
            + ref(4, 8)),
          Callout(L("WHY THE TWO POINTS MATTER TO ME", "PERCHÉ I DUE PUNTI CONTANO PER ME"),
                  L(f"Both entries sit within €0.10 of the chart snapshot and close to the top of the "
                    f"range my valuation supports ({u12}–{e(value(STRONG, .12))} at 12%). That is "
                    f"where the chart and the accounts agree. The €9 target is a chart scenario: it "
                    f"would need profit far above anything Intesa has reported.",
                    f"Entrambi gli ingressi sono entro €0,10 dal prezzo del grafico e vicini al limite "
                    f"superiore dell’intervallo che la mia valutazione sostiene "
                    f"({u12}–{e(value(STRONG, .12))} al 12%). È lì che grafico e bilancio concordano. "
                    f"L’obiettivo a €9 è uno scenario grafico: richiederebbe utili molto superiori a "
                    f"qualsiasi risultato riportato da Intesa.")),
          PageBreak()]

    # --- 08 Conclusion
    S += [Kicker(L("CONCLUSION", "CONCLUSIONE")),
          P(L("What would change my view?", "Cosa cambierebbe la mia visione?"), h1),
          P(L(f"<b>I see a stock close to fair value at €5.50.</b> My two chart entries, "
              f"{e(ENTRIES[0], 3)} and {e(ENTRIES[1], 3)}, sit close to that value. On the "
              f"fundamentals, it needs about {bnw(need_profit)} of lasting profit a year, while "
              f"underlying profit is about {bnw(underlying)}. A return closer to 2023 levels would "
              f"make the stock look expensive. ",
              f"<b>A €5,50 vedo un titolo vicino al valore equo.</b> I miei due ingressi grafici, "
              f"{e(ENTRIES[0], 3)} e {e(ENTRIES[1], 3)}, sono vicini a quel valore. Sui fondamentali, "
              f"il prezzo richiede circa {bnw(need_profit)} di utile durevole l’anno, mentre l’utile "
              f"ricorrente è di circa {bnw(underlying)}. Un rendimento più vicino ai livelli del 2023 "
              f"renderebbe il titolo caro. ") + ref(2, 8)),
          P(L("What could strengthen the case", "Cosa potrebbe rafforzare la tesi"), h2),
          P(L(f"Underlying profit moving toward {bnw(need_profit)}: fee and insurance growth that "
              f"holds up when interest income softens, with stable loan losses. Evidence that Intesa "
              f"can keep returning cash while protecting its capital. MPS terms that add more than "
              f"about {bnw(mps_need_u)} of annual profit after funding and integration costs. ",
              f"Un utile ricorrente in crescita verso {bnw(need_profit)}: commissioni e assicurazioni "
              f"che tengono quando il margine di interesse si indebolisce, con rettifiche su crediti "
              f"stabili. La prova che Intesa può continuare a restituire liquidità proteggendo il "
              f"capitale. Condizioni su MPS che aggiungano più di circa {bnw(mps_need_u)} di utile "
              f"annuo dopo i costi di finanziamento e integrazione. ") + ref(1, 3, 6, 7)),
          P(L("What could weaken the case", "Cosa potrebbe indebolirla"), h2),
          P(L(f"The stock could break below my second entry and the support band near "
              f"{e(SUPPORT_BAND)}. Separately, the accounts could show weaker profit per share if the "
              f"cost of loans rises, if fee growth slows, or if the MPS deal adds too little profit "
              f"after costs. Any of those would make me reassess the price. ",
              f"Il titolo potrebbe scendere sotto il mio secondo ingresso e la banda di supporto "
              f"vicino a {e(SUPPORT_BAND)}. Separatamente, i conti potrebbero mostrare un utile per "
              f"azione più debole se sale il costo del credito, se la crescita delle commissioni "
              f"rallenta o se l’operazione MPS aggiunge troppo poco utile dopo i costi. Ognuno di "
              f"questi fattori mi porterebbe a rivalutare il prezzo. ") + ref(3, 7)),
          Spacer(1, 2),
          Callout(L("MY CONCLUSION", "LA MIA CONCLUSIONE"),
                  L(f"Close to fair value, with a <b>thin margin</b>. The case improves only if lasting "
                    f"profit grows toward {bnw(need_profit)}, or if a required return below about "
                    f"{pct(implied_r)} is reasonable. My view depends on repeatable earnings and what "
                    f"those earnings are worth <b>per share</b>.",
                    f"Vicino al valore equo, con un <b>margine sottile</b>. La tesi migliora solo se "
                    f"l’utile durevole cresce verso {bnw(need_profit)}, oppure se è ragionevole un "
                    f"rendimento richiesto inferiore a circa il {pct(implied_r)}. La mia visione "
                    f"dipende da utili ripetibili e da quanto valgono <b>per azione</b>.")),
          Spacer(1, 16),
          P(L("<b>Scope.</b> This is a point-in-time portfolio study dated 15 December 2026. Taxes at "
              "shareholder level, trading costs and investment horizon are outside the valuation. "
              "The required returns are test assumptions, and the analysis does not estimate a "
              "probability for the chart levels.",
              "<b>Perimetro.</b> Questo è uno studio di portfolio riferito al 15 dicembre 2026. "
              "Imposte a livello dell’azionista, costi di negoziazione e orizzonte di investimento "
              "sono esclusi dalla valutazione. I rendimenti richiesti sono ipotesi di test e l’analisi "
              "non stima una probabilità per i livelli grafici."), cap),
          P(L("<b>Disclosure.</b> This is a personal educational case study. It is not investment "
              "advice or a recommendation to buy or sell any security. The author holds no position in "
              "Intesa Sanpaolo, and the study is not affiliated with or endorsed by the bank. The Intesa "
              "Sanpaolo name and logo are trademarks of Intesa Sanpaolo S.p.A., used only to identify "
              "the company. Figures come from public company documents; check them against the "
              "sources before relying on them. Production of this study was completed on 15 December "
              "2026 at 18:30 CET, and it was first disseminated the same day via GitHub. The study was "
              "not commissioned or paid for, and the author has no other known conflict of interest.",
              "<b>Avvertenza.</b> Questo è un caso di studio personale a scopo formativo. Non "
              "costituisce consulenza in materia di investimenti né una raccomandazione ad acquistare "
              "o vendere strumenti finanziari. L’autore non detiene posizioni su Intesa Sanpaolo e lo studio non è affiliato alla banca né da essa approvato. Il nome e il logo "
              "Intesa Sanpaolo sono marchi di Intesa Sanpaolo S.p.A., usati solo per identificare la "
              "società. I "
              "dati provengono da documenti pubblici della società; verificarli sulle fonti prima di "
              "farvi affidamento. La redazione dello studio è stata completata il 15 dicembre 2026 "
              "alle 18:30 CET e la prima diffusione è avvenuta lo stesso giorno tramite GitHub. Lo "
              "studio non è stato commissionato né retribuito e l’autore non ha altri conflitti di "
              "interesse noti."), cap),
          PageBreak()]

    # --- 09 Method
    v_rows = [[C(L("Lasting annual profit (return on €2.90 book)",
                   "Utile annuo durevole (rendimento su €2,90)"), cell_h)]
              + [C(L(f"{int(r * 100)}% required", f"{int(r * 100)}% richiesto"), cell_hr) for r in REQ]]
    fills = []
    for i, (lbl, p_) in enumerate(cases(), start=1):
        v_rows.append([C(f"{bn(p_)}  ·  {lbl.lower()} ({pct(rote(p_))})")]
                      + [C(e(value(p_, r)), cell_r) for r in REQ])
        for j, r in enumerate(REQ, start=1):
            fills.append((j, i, GREEN_CELL if value(p_, r) > PRICE else RED_CELL))
    S += [Kicker(L("RESEARCH NOTES", "NOTE DI RICERCA")),
          P(L("Method and sources", "Metodo e fonti"), h1),
          P(L(f"<b>Earnings.</b> Four-quarter profit uses Q4 2025 plus the first nine months of 2026. "
              f"Underlying profit removes the {mn(TAX_ONE_OFF * 1000)} Q4 2025 tax benefit. For the "
              f"stress test, extra annual credit cost is the September loan balance multiplied by "
              f"0.21 percentage points. I also remove the {mn(FV_IMPROVEMENT * 1000)} improvement in "
              f"market-valuation income and apply an assumed 30% tax effect to both. ",
              f"<b>Utili.</b> L’utile dei quattro trimestri somma il quarto trimestre 2025 e i primi "
              f"nove mesi del 2026. L’utile ricorrente esclude il beneficio fiscale di "
              f"{mn(TAX_ONE_OFF * 1000)} del quarto trimestre 2025. Per lo stress test, il costo del "
              f"credito aggiuntivo annuo è il saldo dei crediti di settembre moltiplicato per 0,21 "
              f"punti percentuali. Tolgo anche il miglioramento di {mn(FV_IMPROVEMENT * 1000)} dei "
              f"proventi da valutazioni di mercato e applico a entrambi un effetto fiscale ipotizzato "
              f"del 30%. ") + ref(1, 3)),
          P(L("<b>Valuation.</b> Return = annual profit ÷ (tangible book value per share × shares). "
              "Value per share = tangible book value per share × (return − growth) ÷ (required return "
              "− growth). Implied required return = growth + (return − growth) ÷ (price ÷ book). "
              "Return and growth are held constant. The bank’s reported return is shown for context "
              "only. ",
              "<b>Valutazione.</b> Rendimento = utile annuo ÷ (valore contabile tangibile per azione × "
              "azioni). Valore per azione = valore contabile tangibile per azione × (rendimento − "
              "crescita) ÷ (rendimento richiesto − crescita). Rendimento richiesto implicito = "
              "crescita + (rendimento − crescita) ÷ (prezzo ÷ patrimonio). Rendimento e crescita sono "
              "costanti. Il ROTE riportato dalla banca serve solo come contesto. ") + ref(2, 4, 8)),
          P(L("<b>MPS threshold.</b> Extra earnings to keep profit per share flat = standalone "
              "earnings × new shares ÷ current shares, on the full-acceptance terms dated 8 "
              "December. ",
              "<b>Soglia MPS.</b> Utile aggiuntivo per mantenere invariato l’utile per azione = utile "
              "stand-alone × nuove azioni ÷ azioni attuali, secondo i termini di adesione integrale "
              "dell’8 dicembre. ") + ref(5, 7)),
          table(v_rows, [CW - 255, 85, 85, 85], heights=25, header_h=28, fills=fills),
          Spacer(1, 6),
          P(L(f"Table 3. Standalone value per share at 2% long-run growth. Green cells sit above the "
              f"chart snapshot of {e(PRICE, 3)}; red cells sit below it.",
              f"Tabella 3. Valore stand-alone per azione con crescita di lungo periodo del 2%. Le "
              f"celle verdi sono sopra il prezzo del grafico di {e(PRICE, 3)}; quelle rosse sotto."),
            cap),
          P(L("Sources", "Fonti"), h2)]
    src = [L("Intesa Sanpaolo, 2025 consolidated results and income statement",
             "Intesa Sanpaolo, risultati consolidati 2025 e conto economico"),
           L("Intesa Sanpaolo, FY 2025 presentation, return on tangible equity",
             "Intesa Sanpaolo, presentazione FY 2025, ROTE"),
           L("Intesa Sanpaolo, 9M 2026 consolidated results, pp. 24–26",
             "Intesa Sanpaolo, risultati consolidati 9M 2026, pp. 24–26"),
           L("Intesa Sanpaolo, 3Q 2026 presentation, equity and capital measures",
             "Intesa Sanpaolo, presentazione 3T 2026, patrimonio e capitale"),
           L("Intesa Sanpaolo, shares and dividends", "Intesa Sanpaolo, azioni e dividendi"),
           L("Intesa Sanpaolo, 2026–2029 business plan", "Intesa Sanpaolo, piano d’impresa 2026–2029"),
           L("Intesa Sanpaolo, MPS offer update, 8 December 2026",
             "Intesa Sanpaolo, aggiornamento sull’offerta MPS, 8 dicembre 2026"),
           L("Aswath Damodaran, valuing financial service firms",
             "Aswath Damodaran, valuing financial service firms"),
           L("Teleborsa, ISP reference close on 14 December 2026",
             "Teleborsa, chiusura di riferimento ISP del 14 dicembre 2026"),
           L("TradingView daily and 6-hour charts for ISP, annotated and supplied by the author, 15 "
             "December 2026 (Figure 4)",
             "Grafici TradingView giornaliero e a 6 ore di ISP, annotati dall’autore, 15 dicembre "
             "2026 (Figura 4)")]
    src_style = ParagraphStyle("src", fontName="Sans", fontSize=9.4, leading=12.6, textColor=INK,
                               leftIndent=22, firstLineIndent=-22, spaceAfter=2)
    S += [P(f'<font color="{hx(BLUE_TXT)}"><b>[{i}]</b></font>&nbsp;&nbsp;{s}', src_style)
          for i, s in enumerate(src, 1)]
    return S


# ---------------------------------------------------------------- build
def build(lang):
    global LANG
    LANG = lang
    out = OUT[lang]
    doc = BaseDocTemplate(str(out), pagesize=A4, leftMargin=LM, rightMargin=LM, topMargin=64,
                          bottomMargin=58,
                          title=L("Intesa Sanpaolo at €5.50 – Pedram Kojouri",
                                  "Intesa Sanpaolo a €5,50 – Pedram Kojouri"),
                          author="Pedram Kojouri",
                          subject=L("Independent case study on Intesa Sanpaolo, December 2026",
                                    "Caso di studio indipendente su Intesa Sanpaolo, dicembre 2026"),
                          lang=lang)
    frame = Frame(LM, 58, CW, H - 64 - 58, id="f", leftPadding=0, rightPadding=0, topPadding=0,
                  bottomPadding=0)
    doc.addPageTemplates([PageTemplate("cover", [frame], onPage=cover),
                          PageTemplate("inner", [frame], onPage=inner)])
    doc.build(story())
    print("wrote", out)


if __name__ == "__main__":
    prepare_chart()
    for lang in (sys.argv[1:] or ["en", "it"]):
        build(lang)
    print(f"underlying {underlying:.3f}  stress {stress:.3f}  need {need_profit:.2f}  "
          f"implied r {implied_r:.4f}")
