# charts.py
# Creates Matplotlib charts from the cost results
# and saves them as images in the static/ folder.

import os

import matplotlib
matplotlib.use("Agg")  # Draw to files only, no screen needed (works on servers)
import matplotlib.pyplot as plt

# The "static" folder sits next to this file, so Flask can serve the images
STATIC_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

# Colors: one fixed color per cost type, plus gray tones for text and grid
COMPUTE_COLOR = "#257de0"    # blue
STORAGE_COLOR = "#f47230"    # orange
BANDWIDTH_COLOR = "#00b894"  # aqua
TEXT_COLOR = "#191919"
LIGHT_TEXT = "#666666"
GRID_COLOR = "#e5e5e5"


def create_pie_chart(cost, filename="pie_chart.png", folder=STATIC_FOLDER):
    """Pie chart of compute vs storage vs bandwidth cost.

    cost: the dictionary returned by cost_model.calculate_cost()
    folder: where to save the image (static/ by default, for the web app)
    Returns the file name so templates can show it.
    """
    os.makedirs(folder, exist_ok=True)

    labels = ["Compute", "Storage", "Bandwidth"]
    values = [cost["compute_cost"], cost["storage_cost"], cost["bandwidth_cost"]]
    colors = [COMPUTE_COLOR, STORAGE_COLOR, BANDWIDTH_COLOR]

    # Skip parts that cost $0 (e.g. bandwidth inside the free 10 GB)
    parts = [(l, v, c) for l, v, c in zip(labels, values, colors) if v > 0]
    if not parts:
        parts = [("No cost", 1, GRID_COLOR)]
    labels, values, colors = zip(*parts)

    # Each label shows the name, the dollar amount and the percentage
    total = sum(values)
    label_text = [f"{l}\n${v:.2f} ({v / total:.0%})" for l, v in zip(labels, values)]

    fig, ax = plt.subplots(figsize=(6, 5))
    ax.pie(
        values,
        labels=label_text,
        colors=colors,
        startangle=90,                                  # start at the top
        counterclock=False,                             # go clockwise
        wedgeprops={"edgecolor": "white", "linewidth": 2},  # thin gap between slices
        textprops={"color": TEXT_COLOR, "fontsize": 10},
    )
    ax.set_title(f"Cost breakdown (total ${cost['total_cost']:.2f})",
                 color=TEXT_COLOR, fontsize=13, pad=25)  # pad = space under the title
    ax.axis("equal")  # keep the pie round

    path = os.path.join(folder, filename)
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)  # free memory (important in a web app)
    return filename


def create_line_chart(monthly_results, filename="line_chart.png", folder=STATIC_FOLDER):
    """Line chart of total cost per month.

    monthly_results: the list returned by cost_model.simulate_months()
    folder: where to save the image (static/ by default, for the web app)
    Returns the file name so templates can show it.
    """
    os.makedirs(folder, exist_ok=True)

    months = [row["month"] for row in monthly_results]
    totals = [row["total_cost"] for row in monthly_results]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(months, totals, color=COMPUTE_COLOR, linewidth=2,
            marker="o", markersize=8, markeredgecolor="white", markeredgewidth=2)

    # Label only the first and last month, so the chart stays clean
    for i in (0, -1):
        ax.annotate(f"${totals[i]:.2f}", (months[i], totals[i]),
                    textcoords="offset points", xytext=(0, 10),
                    ha="center", color=TEXT_COLOR, fontsize=10)

    ax.set_title("Total cost per month", color=TEXT_COLOR, fontsize=13)
    ax.set_xlabel("Month", color=LIGHT_TEXT)
    ax.set_ylabel("Total cost ($)", color=LIGHT_TEXT)
    ax.set_xticks(months)
    ax.set_ylim(0, max(totals) * 1.15)  # start at $0 and leave room for labels

    # Light, quiet grid and axes so the line stands out
    ax.grid(axis="y", color=GRID_COLOR)
    ax.set_axisbelow(True)
    ax.tick_params(colors=LIGHT_TEXT)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID_COLOR)

    path = os.path.join(folder, filename)
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
    return filename


# --- Small test: run "python charts.py" to create both example charts ---
if __name__ == "__main__":
    import cost_model

    cost = cost_model.calculate_cost(cpu_hours=720, storage_gb=100, bandwidth_gb=50)
    results = cost_model.simulate_months(cpu_hours=720, storage_gb=100, bandwidth_gb=50)

    print("Saved:", create_pie_chart(cost))
    print("Saved:", create_line_chart(results))
