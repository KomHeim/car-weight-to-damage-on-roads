"""Estimate relative pavement wear by car weight or explicit axle loads."""

import argparse
import math

DEFAULT_REFERENCE = 1500


RESULT = "Estimated relative pavement wear per pass"
LIMITS = (
    "This simplified index compares one pass on the same road. It does not measure "
    "damage, give official ESAL values, estimate repair costs or propose a road tax. "
    "It ignores axle-group interactions, tires and pavement conditions."
)


def axle_score(loads):
    """Sum the fourth powers of explicit loaded axle weights in kg."""
    if not loads:
        raise ValueError("Enter at least one axle per vehicle.")
    if any(not math.isfinite(load) or load <= 0 for load in loads):
        raise ValueError("Each axle load must be a positive, finite number in kg.")
    try:
        score = sum(load ** 4 for load in loads)
    except OverflowError as error:
        raise ValueError("Axle load is outside the supported numeric range.") from error
    if not score or not math.isfinite(score):
        raise ValueError("Axle loads are outside the supported numeric range.")
    return score


def axle_wear(loads, reference):
    ratio = axle_score(loads) / axle_score(reference)
    if not math.isfinite(ratio) or ratio == 0:
        raise ValueError("Wear ratio is outside the supported numeric range.")
    return ratio


def total_kg(loads):
    total = float(sum(loads))
    return f"{int(total) if total.is_integer() else total:,} kg"


def format_axle_wear(ratio):
    if ratio < 0.0001 or ratio >= 1e10:
        return f"{ratio:.4e}×"
    return f"{ratio:,.4f}".rstrip("0").rstrip(".") + "×"


def parse_loads(values):
    try:
        loads = [float(value) for value in values]
    except ValueError as error:
        raise ValueError("Enter a number in kg for every axle.") from error
    axle_score(loads)
    return loads


def show_axles(tk, root):
    window = tk.Toplevel(root)
    window.title("Compare by axle load")
    window.configure(bg=PAPER, padx=20, pady=16)
    tk.Label(window, text="Enter the loaded weight of each axle in kg.", bg=PAPER).pack()
    columns = tk.Frame(window, bg=PAPER)
    columns.pack(pady=12)
    result = tk.StringVar()
    vehicles = []

    def refresh(*_):
        valid = []
        errors = []
        for name, rows, total in vehicles:
            try:
                loads = parse_loads([value.get() for value in rows])
                total.set(f"Total: {total_kg(loads)}")
                valid.append(loads)
            except ValueError as error:
                total.set("Total: —")
                errors.append(f"{name}: {error}")
        if len(vehicles) < 2:
            return
        if errors:
            result.set(errors[0])
            return
        try:
            result.set(format_axle_wear(axle_wear(valid[1], valid[0])))
        except ValueError as error:
            result.set(str(error))

    def vehicle(name, color):
        box = tk.Frame(columns, bg="white", padx=12, pady=10)
        box.pack(side="left", anchor="n", padx=6)
        tk.Label(box, text=name, fg=color, bg="white").pack()
        fields = tk.Frame(box, bg="white")
        fields.pack()
        total = tk.StringVar()
        rows = []
        vehicles.append((name, rows, total))

        def remove(value, row):
            rows.remove(value)
            row.destroy()
            for i, child in enumerate(fields.winfo_children(), 1):
                child.winfo_children()[0].configure(text=f"Axle {i}")
            refresh()

        def add():
            value = tk.StringVar()
            rows.append(value)
            row = tk.Frame(fields, bg="white")
            row.pack(pady=4)
            tk.Label(row, text=f"Axle {len(rows)}", bg="white").pack(side="left")
            tk.Entry(row, textvariable=value, width=11).pack(side="left", padx=6)
            tk.Button(row, text="Remove", command=lambda: remove(value, row)).pack()
            value.trace_add("write", refresh)
            refresh()

        tk.Button(box, text="+ Add axle", command=add).pack(pady=6)
        tk.Label(box, textvariable=total, bg="white").pack()
        add()
        add()

    vehicle("Reference (1×)", TEAL)
    vehicle("Comparison", ORANGE)
    tk.Label(window, text=RESULT, bg=PAPER, fg=INK).pack()
    tk.Label(window, textvariable=result, fg=ORANGE, bg=PAPER, wraplength=500,
             font=("Arial", -18, "bold")).pack(pady=6)
    tk.Label(window, text=LIMITS, wraplength=500, bg=PAPER, fg=MUTED).pack()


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

    note = text(root, "Quick mode assumes equal axle counts and the same proportional load split. " + LIMITS,
                14, MUTED)
    note.configure(wraplength=790, justify="left")
    note.pack(side="bottom", anchor="w", pady=(12, 0))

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
    tk.Button(panel, text="Compare by axle load", command=lambda: show_axles(tk, root),
              bg=INK, fg="white").pack(fill="x", pady=8)
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("weights", type=kilograms, nargs="*", metavar="KG",
                        help="car weights in kg (omit to open the interactive chart)")
    parser.add_argument("-r", "--reference", type=kilograms,
                        metavar="KG", help=f"reference weight in kg (default: {DEFAULT_REFERENCE})")
    parser.add_argument("--axles", nargs="+", metavar="KG",
                        help="Compare by axle load (one loaded weight per axle)")
    parser.add_argument("--reference-axles", nargs="+", metavar="KG",
                        help="loaded axle weights of the reference vehicle")
    args = parser.parse_args()
    if args.axles is not None or args.reference_axles is not None:
        if not args.axles or not args.reference_axles or args.weights or args.reference is not None:
            parser.error("Use --axles and --reference-axles together without total weights.")
        try:
            ref = parse_loads(args.reference_axles)
            loads = parse_loads(args.axles)
            ratio = axle_wear(loads, ref)
        except ValueError as error:
            parser.error(str(error))
        print("Compare by axle load")
        print(f"Reference: {total_kg(ref)} (1×)   Comparison: {total_kg(loads)}")
        print(f"{RESULT}: {format_axle_wear(ratio)}")
        print(LIMITS)
        return
    if args.reference is None:
        args.reference = DEFAULT_REFERENCE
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
