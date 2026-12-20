"""Estimate relative pavement wear for cars with matching axle load splits."""

import argparse
import math

DEFAULT_REFERENCE = 1500


def relative_wear(weight, reference=DEFAULT_REFERENCE):
    """Return estimated wear per pass as a multiple of the reference car's wear."""
    if not all(math.isfinite(kg) and kg > 0 for kg in (weight, reference)):
        raise ValueError("Both weights must be positive and finite.")
    return (weight / reference) ** 4


def kilograms(text):
    if not text.isascii() or not text.isdecimal() or len(text) > 4 or int(text) == 0:
        raise argparse.ArgumentTypeError("Enter a whole number from 1 to 9999 kg.")
    return int(text)


def multiplier(value):
    if 0 < value < 0.01 or value >= 10000:
        return f"{value:.2e}×"
    return f"{value:.2f}×"


PAPER = "#f6f7f1"
INK = "#133732"
MUTED = "#506863"
GRID = "#d6dfd8"
TEAL = "#00796b"
ORANGE = "#c94517"


def draw_curve(canvas, weight, reference):
    canvas.delete("all")
    left, top, right, bottom = 82, 32, 506, 300
    # Round up the axes so nearby weight changes keep the same scale.
    heaviest = max(weight, reference)
    step = 10 ** math.floor(math.log10(heaviest / 5))
    peak = math.ceil(heaviest / (5 * step)) * 5 * step
    max_wear = math.ceil(relative_wear(peak, reference))

    def point(kg):
        x = left + (right - left) * kg / peak
        wear = relative_wear(kg, reference) if kg else 0
        y = bottom - (bottom - top) * wear / max_wear
        return x, y

    def label(x, y, text, anchor="center"):
        canvas.create_text(x, y, text=text, fill=MUTED, anchor=anchor,
                           font=("Arial", -14))

    curve = [point(peak * i / 100) for i in range(101)]
    canvas.create_polygon(*curve, (right, bottom), fill="#e1eee7")
    for tick in range(5):
        y = bottom - (bottom - top) * tick / 4
        canvas.create_line(left, y, right, y, fill=GRID)
        label(left - 12, y, f"{max_wear * tick / 4:.3g}×", "e")
    for tick in range(6):
        x = left + (right - left) * tick / 5
        canvas.create_line(x, top, x, bottom, fill=GRID, dash=(3, 5))
        label(x, bottom + 21, f"{peak * tick / 5:,g}")

    canvas.create_line(*curve, fill=INK, width=3)
    for kg, color in [(reference, TEAL), (weight, ORANGE)]:
        x, y = point(kg)
        canvas.create_line(x, y, x, bottom, fill=color, dash=(5, 4), width=2)
        radius = 11 if weight == reference and color == TEAL else 7
        canvas.create_oval(x - radius, y - radius, x + radius, y + radius,
                           fill=color, outline="white", width=2)
    label((left + right) / 2, bottom + 53, "Car weight (kg)")


def show_chart(tk, reference):
    root = tk.Tk()
    root.title("Road wear calculator")
    root.configure(bg=PAPER, padx=32, pady=26)
    root.resizable(False, False)

    def text(parent, title, size, color=INK, style="normal"):
        return tk.Label(parent, text=title, font=("Arial", -size, style),
                        bg=parent["bg"], fg=color, anchor="w", padx=0, pady=0)

    header = tk.Frame(root, bg=PAPER)
    header.pack(fill="x", pady=(0, 22))
    icon = tk.Canvas(header, width=40, height=40, bg=INK, highlightthickness=0)
    icon.pack(side="left", padx=(0, 14))
    for x in (8, 32):
        icon.create_line(x, 34, 20 + (x - 20) / 2, 6, fill=PAPER, width=2)
    icon.create_line(20, 34, 20, 6, fill="#ffc76c", width=3, dash=(6, 4))
    text(header, "Road wear calculator", 30, style="bold").pack(side="left")
    text(header, "Fourth-power model", 16, MUTED).pack(side="right")

    panel = tk.Frame(root, bg=PAPER, width=235)
    panel.pack_propagate(False)
    panel.pack(side="left", fill="y", padx=(0, 28), pady=8)
    chart = tk.Frame(root, bg="white", highlightthickness=1, highlightbackground=GRID)
    chart.pack(side="right")
    text(chart, "Relative wear per pass", 18, style="bold").pack(
        anchor="w", padx=22, pady=(18, 0))
    canvas = tk.Canvas(chart, width=544, height=380, bg="white", highlightthickness=0)
    canvas.pack()

    def field(name, initial, color):
        text(panel, "●  " + name, 16, color, "bold").pack(anchor="w", pady=(0, 7))
        value = tk.StringVar(value=str(initial))
        entry = tk.Spinbox(panel, from_=1, to=9999, increment=50, width=13,
                           textvariable=value, font=("Arial", -23), fg=INK,
                           bg="white", relief="flat", highlightthickness=1,
                           highlightbackground=GRID, highlightcolor=color)
        entry.pack(fill="x", ipady=7, pady=(0, 20))
        return value

    baseline = field("Reference car (kg)", reference, TEAL)
    selected = field("Comparison car (kg)", 2250, ORANGE)
    tk.Frame(panel, height=1, bg=GRID).pack(fill="x", pady=(8, 19))
    text(panel, "Estimated wear per pass", 16, MUTED).pack(anchor="w")
    result = text(panel, "", 50, ORANGE, "bold")
    result.pack(anchor="w", pady=(2, 4))
    detail = text(panel, "", 17)
    detail.configure(wraplength=230, justify="left")
    detail.pack(anchor="w", pady=(3, 0))

    def refresh(*_):
        try:
            weight = kilograms(selected.get())
            ref = kilograms(baseline.get())
        except argparse.ArgumentTypeError as error:
            result.config(text="—")
            detail.config(text=str(error))
            canvas.delete("all")
            return
        wear = multiplier(relative_wear(weight, ref))
        result.config(text=wear, font=("Arial", -38 if len(wear) > 7 else -50, "bold"))
        detail.config(text=f"({weight:,} / {ref:,})⁴")
        draw_curve(canvas, weight, ref)

    for value in (baseline, selected):
        value.trace_add("write", refresh)
    refresh()
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("weights", type=kilograms, nargs="*", metavar="KG",
                        help="car weights in kg (omit to open the interactive chart)")
    parser.add_argument("-r", "--reference", type=kilograms, default=DEFAULT_REFERENCE,
                        metavar="KG", help="reference weight in kg (default: %(default)s)")
    args = parser.parse_args()
    if not args.weights:
        try:
            import tkinter as tk
        except ImportError:
            parser.error("Install Tkinter for the chart or supply weights on the command line.")
        try:
            show_chart(tk, args.reference)
        except tk.TclError as error:
            parser.error(f"Cannot open the chart ({error}). Supply weights on the command line.")
        return

    print(f"Estimated road wear per pass  |  Reference: {args.reference:,} kg\n")
    print(f"{'Car weight':>12}  {'Weight ratio':>14}  {'Wear ratio':>14}")
    print("-" * 44)
    for weight in args.weights:
        wear = relative_wear(weight, args.reference)
        ratio = multiplier(weight / args.reference)
        print(f"{weight:>9,} kg  {ratio:>14}  {multiplier(wear):>14}")


if __name__ == "__main__":
    main()
