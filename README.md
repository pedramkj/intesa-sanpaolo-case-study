# Intesa Sanpaolo at €5.50 — how much of the profit can last?

An independent case study of one stock on Euronext Milan (ISP), dated 15 December 2026. It checks a chart level against the bank's accounts: how much of the reported profit is likely to last, what the price needs, and where my two chart entries sit relative to the valuation.

*Italiano più sotto.*

![Report pages](assets/report_preview.png)

## Read it

| File | What it is |
|---|---|
| [Report, English](Intesa_Sanpaolo_At_EUR_5_50_Pedram_Kojouri_EN.pdf) | 10 pages, with method and sources |
| [Report, Italiano](Intesa_Sanpaolo_a_EUR_5_50_Pedram_Kojouri_IT.pdf) | Same report in Italian |
| [Carousel, English](Intesa_Sanpaolo_Carousel_EN.pdf) | 8-slide LinkedIn summary |
| [Carousel, Italiano](Intesa_Sanpaolo_Carousel_IT.pdf) | Same summary in Italian |

## Key findings

- **Reported profit:** €9.93bn in the four quarters to September 2026.
- **Underlying profit:** about €9.26bn after removing a one-off €669m tax benefit from Q4 2025.
- **Stress test:** about €8.45bn, with loan losses at 0.40% instead of 0.19% and less market-valuation income.
- **What the price needs:** at €5.487, with a 12% required return and 2% long-run growth, about €10.5bn of lasting annual profit, 14% above the underlying base. Put the other way, the price implies about a 10.7% return a year.
- **Value per share at 12%:** €4.76 on underlying profit, €5.48 in the stronger case.
- **Chart plan:** two entries at €5.495 and €5.408 sit close to that range. The €8.76–€9.07 target zone would need about €16.7bn of annual profit, so I treat it as a chart scenario, not a valuation.
- **MPS offer:** full acceptance would add 29% more shares and need about €2.7bn of extra annual profit to keep profit per share flat.

**My reading:** close to fair value, with a thin margin.

![Carousel slides](assets/carousel_preview.png)

## Method

- Return on equity is measured on one base: annual profit ÷ (€2.90 tangible book value per share × 17.332bn shares).
- Value per share = tangible book value per share × (return − growth) ÷ (required return − growth).
- Implied required return = growth + (return − growth) ÷ (price ÷ book).
- Stress adjustments are after an assumed 30% tax effect.
- Full details, assumptions and the ten sources are on pages 8–9 of the report.

## Rebuild the PDFs

Every number in the text and charts is computed from the inputs at the top of `source/build_report.py`, so changing an input updates both reports and both carousels.

```
pip install -r requirements.txt
python source/build_report.py      # both reports (or: en / it)
python source/build_carousel.py    # both carousels (or: en / it)
```

The layout uses Franklin Gothic, which ships with Windows. Other colour themes are kept in the script; choose one with the `ISP_THEME` environment variable (`navy` is the default).

## Disclaimer

This is a personal educational case study. It is not investment advice or a recommendation to buy or sell any security. I hold no position in Intesa Sanpaolo, and the study is not affiliated with or endorsed by the bank. Figures come from public company documents; check them against the sources before relying on them. The key figures were checked against Intesa Sanpaolo's FY 2025 and 9M 2026 results releases.

Production of this study was completed on 15 December 2026 at 18:30 CET, and it was first disseminated the same day through this repository. The study was not commissioned or paid for, and I have no other known conflict of interest.

The Intesa Sanpaolo name and logo are trademarks of Intesa Sanpaolo S.p.A. and are used only to identify the company. The logo file comes from Wikimedia Commons. The price chart was created with TradingView.

---

## Italiano

### Intesa Sanpaolo a €5,50 — quanta parte dell'utile può durare?

Un caso di studio indipendente su un titolo di Euronext Milan (ISP), riferito al 15 dicembre 2026. Confronta un livello del grafico con i conti della banca: quanta parte dell'utile riportato può durare, cosa richiede il prezzo e dove si collocano i miei due ingressi grafici rispetto alla valutazione.

**Risultati principali**

- **Utile contabile:** €9,93 miliardi nei quattro trimestri fino a settembre 2026.
- **Utile ricorrente:** circa €9,26 miliardi, escluso un beneficio fiscale una tantum di €669 milioni del quarto trimestre 2025.
- **Stress test:** circa €8,45 miliardi, con un costo del rischio allo 0,40% invece dello 0,19% e minori proventi da valutazioni di mercato.
- **Cosa richiede il prezzo:** a €5,487, con un rendimento richiesto del 12% e una crescita di lungo periodo del 2%, circa €10,5 miliardi di utile annuo durevole, il 14% sopra la base ricorrente. In altre parole, il prezzo implica un rendimento di circa il 10,7% annuo.
- **Valore per azione al 12%:** €4,76 sull'utile ricorrente, €5,48 nello scenario migliore.
- **Piano grafico:** i due ingressi a €5,495 e €5,408 sono vicini a quell'intervallo. La zona obiettivo €8,76–€9,07 richiederebbe circa €16,7 miliardi di utile annuo, quindi la considero uno scenario grafico, non una valutazione.
- **Offerta su MPS:** con un'adesione integrale le azioni aumenterebbero del 29% e servirebbero circa €2,7 miliardi di utile annuo aggiuntivo per mantenere invariato l'utile per azione.

**La mia lettura:** vicino al valore equo, con un margine sottile.

**Avvertenza.** Questo è un caso di studio personale a scopo formativo. Non costituisce consulenza in materia di investimenti né una raccomandazione ad acquistare o vendere strumenti finanziari. Non detengo posizioni su Intesa Sanpaolo e lo studio non è affiliato alla banca né da essa approvato. Il nome e il logo Intesa Sanpaolo sono marchi di Intesa Sanpaolo S.p.A., usati solo per identificare la società. La redazione è stata completata il 15 dicembre 2026 alle 18:30 CET e la prima diffusione è avvenuta lo stesso giorno tramite questo repository. Lo studio non è stato commissionato né retribuito e non ho altri conflitti di interesse noti.

---

Pedram Kojouri · [linkedin.com/in/pedram-kojouri](https://www.linkedin.com/in/pedram-kojouri/)
