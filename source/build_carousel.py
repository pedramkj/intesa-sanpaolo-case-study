"""LinkedIn document carousel (4:5, 540 x 675 pt) in English and Italian.

Run:  python source/build_carousel.py          (both languages)
      python source/build_carousel.py it
Numbers come from build_report.py, so the carousel always matches the report.
"""
import sys

from reportlab.lib.colors import white
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

import build_report as br
from build_report import *  # noqa: F401,F403  theme, colours, helpers

W, H = 540, 675
M = 44
CW = W - 2 * M
N_SLIDES = 8
OUT = {"en": br.HERE.parent / "Intesa_Sanpaolo_Carousel_EN.pdf",
       "it": br.HERE.parent / "Intesa_Sanpaolo_Carousel_IT.pdf"}


def para(c, s, x, y_top, width, size, colour=INK, font="Sans", leading=None, bold_font=None):
    st = ParagraphStyle("p", fontName=font, fontSize=size, leading=leading or size * 1.3,
                        textColor=colour)
    p = Paragraph(s, st)
    _, h = p.wrap(width, 1000)
    p.drawOn(c, x, y_top - h)
    return y_top - h


def frame(c, n, kicker, title):
    """White content slide: header, kicker, title. Returns the y below the title."""
    c.setFillColor(PAGE_BG)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    text(c, M, H - 40, "PEDRAM KOJOURI", 9, "Sans-Bold", HEAD)
    text(c, W - M, H - 40, "INTESA SANPAOLO  ·  ISP", 9, "Sans-Bold", GREY, "r")
    hline(c, M, W - M, H - 50, GRID, 0.8)
    kx = M
    if KICKER == "bar":
        c.setFillColor(GOLD)
        c.rect(M, H - 82, 22, 2.4, stroke=0, fill=1)
        kx = M + 30
    elif KICKER == "square":
        c.setFillColor(GOLD)
        c.rect(M, H - 85, 8, 8, stroke=0, fill=1)
        kx = M + 15
    text(c, kx, H - 85, kicker, 10, "Sans-Bold", BLUE_TXT)
    y = para(c, title, M, H - 100, CW, 27, HEAD, "Sans-Bold", 32)
    # footer
    hline(c, M, W - M, 46, GRID, 0.8)
    text(c, M, 28, L("Source: Intesa Sanpaolo reports; author’s calculations.",
                     "Fonte: documenti Intesa Sanpaolo; calcoli dell’autore."), 8.6, colour=GREY)
    text(c, W - M, 28, f"{n:02d} / {N_SLIDES:02d}", 9, "Sans-Bold", BLUE_TXT, "r")
    return y


def cover(c):
    c.setFillColor(COVER_BG)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    text(c, M, H - 58, L("CASE STUDY  ·  ISP  ·  EURONEXT MILAN", "CASO DI STUDIO  ·  ISP  ·  EURONEXT MILAN"), 11,
         "Sans-Bold", COVER_INK)
    br.draw_logo(c, W - M, H - 60, 120)
    c.setFillColor(COVER_ACCENT)
    c.rect(M, H - 78, 56, 2, stroke=0, fill=1)
    text(c, M, H - 168, "Intesa Sanpaolo", 50, "Display", COVER_INK)
    text(c, M, H - 232, L("at €5.50", "a €5,50"), 60, "Display", COVER_ACCENT)
    para(c, L("How much of the bank’s profit can last?", "Quanta parte dell’utile può durare?"), M,
         H - 262, CW, 25, COVER_INK, "Sans", 31)
    para(c, L("I checked a chart level against the accounts. Here is what the numbers say.",
              "Ho confrontato un livello del grafico con i conti. Ecco cosa dicono i numeri."), M,
         H - 340, CW - 40, 15, COVER_MUTED, "Sans", 21)
    hline(c, M, W - M, 236, COVER_RULE, 0.8)
    stats = [(bn(br.underlying), L("underlying profit", "utile ricorrente")),
             (bn(br.need_profit, 1), L("profit the price needs", "utile richiesto dal prezzo")),
             (pct(br.implied_r), L("return the price implies", "rendimento implicito"))]
    cw = CW / 3
    for i, (big, small) in enumerate(stats):
        x = M + i * cw + (0 if i == 0 else 12)
        if i:
            vline(c, M + i * cw, 160, 214, COVER_RULE, 0.8)
        text(c, x, 190, big, 23, "Display", COVER_ACCENT)
        text(c, x, 170, small, 10, "Sans", COVER_MUTED)
    text(c, M, 96, "Pedram Kojouri", 21, "Display", COVER_INK)
    text(c, M, 76, L("Data Analyst  ·  MSc Economics & Data Analysis, University of Bergamo",
                     "Data Analyst  ·  MSc Economics & Data Analysis, Università di Bergamo"), 9.6,
         "Sans", COVER_MUTED)
    text(c, M, 58, L("15 December 2026  ·  Educational study, not investment advice",
                     "15 dicembre 2026  ·  Studio formativo, non è consulenza finanziaria"), 9.6,
         "Sans", COVER_MUTED)
    text(c, W - M, 96, L("Swipe  →", "Scorri  →"), 13, "Sans-Bold", COVER_ACCENT, "r")
    c.setFillColor(COVER_ACCENT)
    c.rect(0, 0, W, 6, stroke=0, fill=1)


def bar_rows(c, rows, y_top, vmax, gap=64, bar_h=24):
    """rows: (label, value, value_text, colour). Bars from a common zero baseline."""
    track = CW - 16 - max(pdfmetrics.stringWidth(r[2], "Sans-Bold", 16) for r in rows)
    for i, (label, v, vt, col) in enumerate(rows):
        y = y_top - i * gap
        text(c, M, y, label, 13.5, "Sans-Bold", INK)
        c.setFillColor(BOX)
        c.rect(M, y - 12 - bar_h, track, bar_h, stroke=0, fill=1)
        hbar(c, M, y - 12 - bar_h, track * v / vmax, bar_h, col, 5)
        text(c, W - M, y - 12 - bar_h + 7, vt, 16, "Sans-Bold", INK, "r")
    return y_top - (len(rows) - 1) * gap - 12 - bar_h


def slide_profit(c):
    y = frame(c, 2, L("EARNINGS QUALITY", "QUALITÀ DEGLI UTILI"),
              L("The headline profit includes a one-off", "L’utile contabile include una voce una "
                                                          "tantum"))
    y = para(c, L("Net profit, four quarters to September 2026",
                  "Utile netto, quattro trimestri a settembre 2026"), M, y - 10, CW, 12.5, GREY)
    yb = bar_rows(c, [(L("Reported", "Contabile"), br.reported, bn(br.reported), C_BLUE),
                      (L("Underlying, without the one-off", "Ricorrente, senza la voce una tantum"),
                       br.underlying, bn(br.underlying), C_TEAL),
                      (L("Stress test", "Stress test"), br.stress, bn(br.stress), C_AMBER)],
                  y - 34, br.reported)
    items = [(f"−{br.mn(br.TAX_ONE_OFF * 1000)}", L("one-off tax benefit in Q4 2025",
                                                    "beneficio fiscale una tantum nel 4° trim. 2025")),
             (f"−{br.mn(br.credit_hit * 1000)}", L("loan losses at 0.40% instead of 0.19%",
                                                   "rettifiche su crediti allo 0,40% invece dello 0,19%")),
             (f"−{br.mn(br.fv_hit * 1000)}", L("lower market-valuation income",
                                               "minori proventi da valutazioni di mercato"))]
    y = yb - 40
    text(c, M, y, L("WHAT I TOOK OUT", "COSA HO TOLTO"), 10, "Sans-Bold", BLUE_TXT)
    y -= 26
    for amount, what in items:
        c.setFillColor(C_RED)
        rrect(c, M, y - 1, 10, 10, 2, stroke=0, fill=1)
        text(c, M + 20, y, amount, 14, "Sans-Bold", INK)
        text(c, M + 128, y, what, 13, colour=INK)
        y -= 26
    para(c, L(f"After-tax figures. I use <b>{bn(br.underlying)}</b> as the base for what can last.",
              f"Valori dopo le imposte. Uso <b>{bn(br.underlying)}</b> come base per ciò che può "
              f"durare."), M, y - 6, CW, 13.5, INK)


def slide_fees(c):
    y = frame(c, 3, L("THE BUSINESS", "IL BUSINESS"),
              L("Fees and insurance did most of the work in 2025",
                "Nel 2025 commissioni e assicurazioni hanno fatto quasi tutto il lavoro"))
    share = (br.FEES_UP + br.INS_UP) / br.NII_FALL
    text(c, M, y - 92, f"{share * 100:.0f}%", 84, "Sans-Bold", HEAD)
    para(c, L("of the fall in net interest income was offset by higher fees and insurance income.",
              "del calo del margine di interesse è stato compensato da commissioni e assicurazioni "
              "più alte."), M + 190, y - 22, CW - 190, 14, INK, leading=19)
    yb = bar_rows(c, [(L("Fall in net interest income", "Calo del margine di interesse"),
                       br.NII_FALL, "−" + br.mn(br.NII_FALL), C_RED),
                      (L("Rise in fees and insurance", "Aumento di commissioni e assicurazioni"),
                       br.FEES_UP + br.INS_UP, "+" + br.mn(br.FEES_UP + br.INS_UP), C_TEAL),
                      (L("Gap left", "Differenza residua"), br.NII_FALL - br.FEES_UP - br.INS_UP,
                       "−" + br.mn(br.NII_FALL - br.FEES_UP - br.INS_UP), C_BLUE)],
                  y - 150, br.NII_FALL)
    para(c, L(f"Full-year 2025 vs. 2024, before tax. Market-valuation gains helped too, but that line "
              f"swings: +{br.mn(br.FV_Q2_26)} in Q2 2026, −{br.mn(abs(br.FV_Q3_26))} in Q3.",
              f"Esercizio 2025 rispetto al 2024, prima delle imposte. Hanno aiutato anche le "
              f"valutazioni di mercato, ma la voce oscilla: +{br.mn(br.FV_Q2_26)} nel 2° trimestre "
              f"2026, −{br.mn(abs(br.FV_Q3_26))} nel 3°."), M, yb - 30, CW, 13.5, INK, leading=19)


def slide_need(c):
    y = frame(c, 4, L("VALUATION", "VALUTAZIONE"),
              L(f"The price needs about {bn(br.need_profit, 1)} of lasting profit a year",
                f"Il prezzo richiede circa {bn(br.need_profit, 1)} di utile durevole l’anno"))
    base, top = 150, y - 60
    vmax = 11.5
    Y = lambda v: base + v / vmax * (top - base)
    for v in (0, 2, 4, 6, 8, 10):
        hline(c, M + 30, W - M, Y(v), AXIS if v == 0 else GRID, 0.8)
        text(c, M + 22, Y(v) - 4, str(v), 11, colour=GREY, align="r")
    text(c, M + 22, Y(vmax) - 4, L("€bn", "€ mld"), 11, colour=GREY, align="r")
    cols = [(L("Underlying", "Ricorrente"), L("today", "oggi"), br.underlying, C_TEAL),
            (L("What the price", "Quanto richiede"), L("needs at 12%", "il prezzo al 12%"),
             br.need_profit, C_BLUE)]
    bw = 92
    xs = [M + 90, M + 290]
    for (l1, l2, v, col), x in zip(cols, xs):
        br.bar(c, x, bw, Y(0), Y(v), col, Y(0), 5)
        text(c, x + bw / 2, Y(v) + 10, bn(v, 2 if v == br.underlying else 1), 17, "Sans-Bold",
             INK, "c")
        text(c, x + bw / 2, base - 22, l1, 12.5, "Sans-Bold", INK, "c")
        text(c, x + bw / 2, base - 38, l2, 12, colour=GREY, align="c")
    # gap marker
    gx = xs[1] + bw + 18
    c.setStrokeColor(REF)
    c.setLineWidth(1.2)
    c.line(gx, Y(br.underlying), gx, Y(br.need_profit))
    c.line(gx - 5, Y(br.underlying), gx, Y(br.underlying))
    c.line(gx - 5, Y(br.need_profit), gx, Y(br.need_profit))
    hline(c, xs[0] + bw, gx - 5, Y(br.underlying), REF, 0.8, ([3, 3], 0))
    text(c, gx + 8, (Y(br.underlying) + Y(br.need_profit)) / 2 - 5,
         f"+{(br.need_profit / br.underlying - 1) * 100:.0f}%", 15, "Sans-Bold", INK)
    para(c, L(f"Put the other way: buying at {e(br.PRICE, 3)} accepts about "
              f"<b>{pct(br.implied_r)} a year</b> on today’s underlying profit.",
              f"In altre parole: chi compra a {e(br.PRICE, 3)} accetta circa "
              f"<b>il {pct(br.implied_r)} annuo</b> sull’utile ricorrente di oggi."),
         M, base - 58, CW, 13.5, INK, leading=19)


def slide_value(c):
    y = frame(c, 5, L("VALUE PER SHARE", "VALORE PER AZIONE"),
              L("At a 12% required return, even the stronger case only matches the price",
                "Con un rendimento richiesto del 12%, anche lo scenario migliore eguaglia appena il "
                "prezzo"))
    x0, x1 = M + 8, W - M - 8
    dmin, dmax = 3.0, 7.0
    X = lambda v: x0 + (v - dmin) / (dmax - dmin) * (x1 - x0)
    top, bottom = y - 50, 150
    for v in (3, 4, 5, 6, 7):
        vline(c, X(v), bottom, top, GRID, 0.8)
        text(c, X(v), bottom - 18, f"€{v}", 12, colour=GREY, align="c")
    xp = X(br.PRICE)
    vline(c, xp, bottom, top + 6, REF, 1.6, ([6, 4], 0))
    text(c, xp, top + 12, f"{L('Price', 'Prezzo')} {e(br.PRICE, 3)}", 12.5, "Sans-Bold", INK, "c")
    cs = cases()
    rh = (top - bottom) / len(cs)
    for i, (name, p_) in enumerate(cs):
        yy = top - rh * (i + .5)
        text(c, x0, yy + 16, f"{name}  ·  {bn(p_)}", 12, "Sans-Bold", INK)
        lo, mid, hi = value(p_, .14), value(p_, .12), value(p_, .10)
        c.setStrokeColor(C_RANGE)
        c.setLineWidth(7)
        c.setLineCap(1)
        c.line(X(lo), yy - 4, X(hi), yy - 4)
        c.setLineCap(0)
        dot(c, X(mid), yy - 4, C_BLUE, 7, 2.2)
        white_label(c, X(mid), yy - 28, e(mid), 13)
    br.legend(c, x0, 100, [("dot", C_BLUE, L("Value at 12%", "Valore al 12%")),
                           ("line", C_RANGE, L("14% to 10%", "dal 14% al 10%")),
                           ("line", REF, L("Price", "Prezzo"))], 11, 1.4)
    para(c, L("Value from lasting profit on a €2.90 tangible book per share, 2% long-run growth.",
              "Valore dall’utile durevole su un patrimonio tangibile di €2,90 per azione, crescita "
              "di lungo periodo del 2%."), M, 86, CW, 11.5, GREY)


def slide_plan(c):
    y = frame(c, 6, L("CHART PLAN VS. VALUE", "PIANO GRAFICO E VALORE"),
              L("Two entries near the value, one target far above it",
                "Due ingressi vicini al valore, un obiettivo molto più in alto"))
    x0, x1 = M + 6, W - M - 6
    dmin, dmax = 4.5, 9.25
    X = lambda v: x0 + (v - dmin) / (dmax - dmin) * (x1 - x0)
    y_axis = 196
    rows = [(y - 70, L("My two entries", "I miei due ingressi")),
            (y - 150, L("Chart levels", "Livelli grafici")),
            (y - 230, L("Value at 12%", "Valore al 12%"))]
    for v in range(5, 10):
        vline(c, X(v), y_axis, y - 40, GRID, 0.8)
        text(c, X(v), y_axis - 18, f"€{v}", 12, colour=GREY, align="c")
    hline(c, x0, x1, y_axis, AXIS, 1)
    for yy, name in rows:
        text(c, x0, yy + 22, name, 12, "Sans-Bold", INK)
        hline(c, x0, x1, yy, AXIS, 0.8)
    yp, yl, yv = rows[0][0], rows[1][0], rows[2][0]
    for v in br.LOWER_LEVELS:
        c.setFillColor(C_RED)
        c.rect(X(v) - 1.5, yl - 12, 3, 24, stroke=0, fill=1)
    ua, ub = br.UPPER_BAND
    c.setFillColor(alpha(C_AMBER, 0.32))
    c.rect(X(ua), yl - 12, X(ub) - X(ua), 24, stroke=0, fill=1)
    for v in br.UPPER_LEVELS:
        c.setFillColor(C_AMBER)
        c.rect(X(v) - 1.5, yl - 12, 3, 24, stroke=0, fill=1)
    text(c, X(br.LOWER_LEVELS[0]), yl - 30, L(f"support {e(br.SUPPORT_BAND)}",
                                              f"supporto {e(br.SUPPORT_BAND)}"), 11, colour=GREY)
    text(c, X(br.UPPER_LEVELS[2]) + 4, yl - 30, L("resistances", "resistenze"), 11, colour=GREY,
         align="r")
    a, b = br.TARGET_BAND
    c.setFillColor(alpha(C_AMBER, 0.32))
    rrect(c, X(a), yp - 14, X(b) - X(a), 28, 4, stroke=0, fill=1)
    text(c, X(b), yp + 22, f"{L('Target', 'Obiettivo')} {e(a)}–{e(b)}", 12, "Sans-Bold", INK, "r")
    xa0, xa1 = X(max(br.ENTRIES)) + 14, X(a) - 8
    c.setStrokeColor(REF)
    c.setLineWidth(1.4)
    c.line(xa0, yp, xa1, yp)
    c.setFillColor(REF)
    pth = c.beginPath()
    pth.moveTo(xa1 + 6, yp)
    pth.lineTo(xa1 - 4, yp + 5)
    pth.lineTo(xa1 - 4, yp - 5)
    pth.close()
    c.drawPath(pth, stroke=0, fill=1)
    up = (b / br.avg_entry - 1) * 100
    white_label(c, (xa0 + xa1) / 2, yp - 4, f"+{up:.0f}%", 13)
    for v in sorted(br.ENTRIES):
        dot(c, X(v), yp, C_BLUE, 4.6, 1.8)
    text(c, X(br.avg_entry), yp - 30, f"{e(br.ENTRIES[1], 3)} / {e(br.ENTRIES[0], 3)}", 11.5,
         "Sans-Bold", INK, "c")
    lo, hi = value(br.underlying, .12), value(br.STRONG, .12)
    c.setFillColor(alpha(C_TEAL, 0.32))
    rrect(c, X(lo), yv - 12, X(hi) - X(lo), 24, 4, stroke=0, fill=1)
    text(c, X(lo), yv - 32, f"{e(lo)}–{e(hi)}", 11.5, "Sans-Bold", INK)
    para(c, L(f"The entries sit where the chart and the accounts agree. The €9 target would need "
              f"about <b>{bn(br.t_rote12 * br.tang_eq, 1)}</b> of profit a year at a 12% required "
              f"return, against {bn(br.underlying)} today.",
              f"Gli ingressi sono dove grafico e bilancio concordano. L’obiettivo a €9 richiederebbe "
              f"circa <b>{bn(br.t_rote12 * br.tang_eq, 1)}</b> di utile l’anno con un rendimento "
              f"richiesto del 12%, contro {bn(br.underlying)} di oggi."),
         M, y_axis - 40, CW, 13.5, INK, leading=19)


def slide_mps(c):
    y = frame(c, 7, L("OWNERSHIP", "AZIONARIATO"),
              L(f"The MPS offer would add {br.dil * 100:.0f}% more shares",
                f"L’offerta su MPS aggiungerebbe il {br.dil * 100:.0f}% di azioni"))
    total = br.SHARES + br.MPS_NEW_SHARES
    yb, hgt = y - 110, 54
    w1 = CW * br.SHARES / total
    c.setFillColor(C_BLUE)
    rrect(c, M, yb, w1 - 1.5, hgt, 5, stroke=0, fill=1)
    c.setFillColor(C_AMBER)
    rrect(c, M + w1 + 1.5, yb, CW - w1 - 1.5, hgt, 5, stroke=0, fill=1)
    text(c, M + 14, yb + hgt / 2 - 6, L(f"{num(br.SHARES)}bn today", f"{num(br.SHARES)} mld oggi"),
         16, "Sans-Bold", white)
    text(c, M + w1 + 12, yb + hgt / 2 - 6, L(f"+{num(br.MPS_NEW_SHARES)}bn", f"+{num(br.MPS_NEW_SHARES)} mld"), 15, "Sans-Bold", HEAD)
    br.legend(c, M, yb - 28, [("sq", C_BLUE, L("Shares today", "Azioni oggi")),
                              ("sq", C_AMBER, L("New shares, full acceptance",
                                                "Nuove azioni, adesione integrale"))], 11.5, 1.4)
    yt = yb - 90
    c.setFillColor(BOX)
    rrect(c, M, yt - 120, CW, 120, 8, stroke=0, fill=1)
    text(c, M + 20, yt - 62, bn(br.mps_need_u, 1), 46, "Sans-Bold", HEAD)
    para(c, L("of extra annual profit would be needed to keep profit per share flat.",
              "di utile annuo aggiuntivo servirebbero per mantenere invariato l’utile per azione."),
         M + 20, yt - 74, CW - 40, 13.5, INK, leading=18)
    para(c, L("That is the bar I would hold the deal to, after funding and integration costs. My "
              "valuation is standalone, and the deal may be part of why the share fell about "
              f"{(1 - br.PRICE / br.PEAK) * 100:.0f}% from its high.",
              "È l’asticella con cui giudicherei l’operazione, dopo i costi di finanziamento e "
              "integrazione. La mia valutazione è stand-alone, e l’operazione potrebbe spiegare in "
              f"parte il calo di circa il {(1 - br.PRICE / br.PEAK) * 100:.0f}% dal massimo."),
         M, yt - 146, CW, 13.5, INK, leading=19)


def slide_view(c):
    c.setFillColor(COVER_BG)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    text(c, M, H - 40, "PEDRAM KOJOURI", 9, "Sans-Bold", COVER_INK)
    text(c, W - M, H - 40, "INTESA SANPAOLO  ·  ISP", 9, "Sans-Bold", COVER_MUTED, "r")
    hline(c, M, W - M, H - 50, COVER_RULE, 0.8)
    kx = M
    if KICKER == "bar":
        c.setFillColor(COVER_ACCENT)
        c.rect(M, H - 82, 22, 2.4, stroke=0, fill=1)
        kx = M + 30
    elif KICKER == "square":
        c.setFillColor(COVER_ACCENT)
        c.rect(M, H - 85, 8, 8, stroke=0, fill=1)
        kx = M + 15
    text(c, kx, H - 85, L("MY VIEW", "LA MIA VISIONE"), 10, "Sans-Bold", COVER_ACCENT)
    y = para(c, L("Close to fair value, with a thin margin", "Vicino al valore equo, con un margine "
                                                           "sottile"),
             M, H - 100, CW, 30, COVER_INK, "Display", 36)
    blocks = [(C_TEAL, L("WHAT WOULD STRENGTHEN IT", "COSA LA RAFFORZEREBBE"),
               L(f"Lasting profit moving toward {bn(br.need_profit, 1)}: fees and insurance holding up, "
                 f"stable loan losses, an MPS deal adding more than {bn(br.mps_need_u, 1)}.",
                 f"Un utile durevole verso {bn(br.need_profit, 1)}: commissioni e assicurazioni che "
                 f"tengono, rettifiche stabili, un’operazione MPS che aggiunga più di "
                 f"{bn(br.mps_need_u, 1)}.")),
              (C_RED, L("WHAT WOULD WEAKEN IT", "COSA LA INDEBOLIREBBE"),
               L(f"A break below {e(br.SUPPORT_BAND)}, a rising cost of loans, slower fee growth or "
                 f"too little profit from MPS.",
                 f"Una rottura sotto {e(br.SUPPORT_BAND)}, un costo del credito in aumento, "
                 f"commissioni in rallentamento o troppo poco utile da MPS."))]
    y -= 24
    for col, label, body in blocks:
        c.setFillColor(col)
        rrect(c, M, y - 9, 10, 10, 2, stroke=0, fill=1)
        text(c, M + 20, y - 8, label, 10.5, "Sans-Bold", COVER_INK)
        y = para(c, body, M + 20, y - 18, CW - 20, 13.5, COVER_MUTED, leading=19) - 22
    stats = [(num(br.mcap / br.underlying, 1) + "×", L("P/E on underlying profit",
                                                      "P/E sull’utile ricorrente")),
             (e(value(br.underlying, .12)), L("value at 12% required", "valore al 12% richiesto")),
             (pct(br.implied_r), L("return the price implies", "rendimento implicito"))]
    cw = CW / 3
    hline(c, M, W - M, 286, COVER_RULE, 0.8)
    for i, (big, small) in enumerate(stats):
        x = M + i * cw + (0 if i == 0 else 12)
        if i:
            vline(c, M + i * cw, 196, 266, COVER_RULE, 0.8)
        text(c, x, 234, big, 27, "Display", COVER_ACCENT)
        text(c, x, 212, small, 10, "Sans", COVER_MUTED)
    hline(c, M, W - M, 176, COVER_RULE, 0.8)
    para(c, L("The full report, with method and sources, is linked in the comments. "
              "Available in English and Italian.",
              "Il report completo, con metodo e fonti, è nei commenti. Disponibile in italiano e in "
              "inglese."), M, 160, CW, 13.5, COVER_INK, "Sans-Bold", 19)
    para(c, L("Educational case study, not investment advice. The author holds no position in Intesa "
              "Sanpaolo; the study is not affiliated with or endorsed by the bank. Bank name and logo "
              "are trademarks of Intesa Sanpaolo S.p.A., used for identification only. Completed 15 Dec "
              "2026, 18:30 CET; not commissioned or paid; no other known conflict of interest.",
              "Caso di studio formativo, non è consulenza finanziaria. L’autore non detiene posizioni "
              "su Intesa Sanpaolo; lo studio non è affiliato alla banca né da essa approvato. Nome e logo "
              "sono marchi di Intesa Sanpaolo S.p.A., usati solo a fini identificativi. Completato il 15 "
              "dic. 2026, 18:30 CET; non commissionato né retribuito; nessun altro conflitto di "
              "interesse noto."),
         M, 116, CW, 9.4, COVER_MUTED, leading=13)
    text(c, W - M, 28, f"{N_SLIDES:02d} / {N_SLIDES:02d}", 9, "Sans-Bold", COVER_ACCENT, "r")
    c.setFillColor(COVER_ACCENT)
    c.rect(0, 0, W, 6, stroke=0, fill=1)


def build(lang):
    br.LANG = lang
    out = OUT[lang]
    c = canvas.Canvas(str(out), pagesize=(W, H))
    c.setTitle(L("Intesa Sanpaolo at €5.50 – carousel", "Intesa Sanpaolo a €5,50 – carosello"))
    c.setAuthor("Pedram Kojouri")
    for draw in (cover, slide_profit, slide_fees, slide_need, slide_value, slide_plan, slide_mps,
                 slide_view):
        draw(c)
        c.showPage()
    c.save()
    print("wrote", out)


if __name__ == "__main__":
    for lang in (sys.argv[1:] or ["en", "it"]):
        build(lang)
