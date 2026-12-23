"""Read two figures of the report from the vector drawings of its PDF.
Usage: python3 code/read_report.py       writes inputs/figures/figure4.csv and figure6.csv
Figure 4 (page 18): theoretical exposure of the 22 major occupation groups, light bars.
Figure 6 (page 21): one circle per occupation: horizontal position, net employment effect, colour, width."""
import os
import fitz
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "inputs", "figures")
# the bars from top to bottom, by the labels printed on their left, as major groups of the SOC
FIG4 = ["13", "15", "11", "43", "17", "23", "27", "19", "41", "25", "29", "21", "33", "49", "51", "45", "35", "31", "53", "39", "47", "37"]
COLOUR = {(0.97, 0.8, 0.35): "less", (0.52, 0.87, 0.48): "auto", (0.91, 0.42, 0.78): "grow", (0.24, 0.55, 1.0): "reorg"}


def mid(a, b):
    return (a + b) / 2


def fills(page):
    for d in page.get_drawings():
        if d["fill"]:
            yield tuple(round(v, 2) for v in d["fill"]), d.get("fill_opacity"), d["rect"], len(d["items"])


def grid_scale(page, colour, size):
    """Pixel positions of the grid lines: thin rectangles of one colour."""
    xs, ys = [], []
    for f, _, r, _ in fills(page):
        if f == colour:
            if r.width < size < r.height: xs.append(mid(r.x0, r.x1))
            if r.height < size < r.width: ys.append(mid(r.y0, r.y1))
    return sorted(set(round(v, 3) for v in xs)), sorted(set(round(v, 3) for v in ys))


def figure4(page):
    bars = [(r.y0, r.x0, r.x1) for f, _, r, n in fills(page) if f == (0.48, 0.69, 1.0) and r.width > 12]
    bars.sort()
    assert len(bars) == len(FIG4)
    # scale: axis labels "0" and "100"
    pos = {w[4]: mid(w[0], w[2]) for w in page.get_text("words") if w[1] > 425 and w[4] in ("0", "20", "40", "60", "80", "100")}
    per = (pos["100"] - pos["0"]) / 100
    return pd.DataFrame([{"major": m, "theoretical_exposure": round((x1 - pos["0"]) / per, 2)} for m, (_, _, x1) in zip(FIG4, bars)])


def figure6(page):
    xs, ys = grid_scale(page, (0.87, 0.87, 0.89), 1)
    assert len(xs) == 6 and len(ys) == 5            # 0, 20, ..., 100 percent; +4, +2, 0, -2, -4 percent
    px, py = (xs[-1] - xs[0]) / 100, (ys[-1] - ys[0]) / 8
    rows = []
    for f, o, r, _ in fills(page):
        if f in COLOUR and o is not None and abs(o - 0.3) < 0.01:
            rows.append({"order": len(rows), "colour": COLOUR[f], "x": round((mid(r.x0, r.x1) - xs[0]) / px, 3),
                         "net_effect": round((ys[2] - mid(r.y0, r.y1)) / py, 2) + 0.0, "width": round(r.width, 5)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    pdf = fitz.open(os.path.join(HERE, "inputs", "report.pdf"))
    a, b = figure4(pdf[17]), figure6(pdf[20])
    a.to_csv(os.path.join(OUT, "figure4.csv"), index=False); b.to_csv(os.path.join(OUT, "figure6.csv"), index=False)
    print(len(a), "bars of Figure 4;", len(b), "circles of Figure 6")
