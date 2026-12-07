"""Generate a monthly expense report and charts from a CSV file."""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Allows chart generation on machines without a display.
import matplotlib.pyplot as plt
import pandas as pd


REQUIRED_COLUMNS = {"date", "category", "amount", "note"}


def load_expenses(csv_file):
    """Load expenses, validate required columns, and count skipped rows."""
    data = pd.read_csv(csv_file)
    missing_columns = REQUIRED_COLUMNS - set(data.columns)
    if missing_columns:
        raise ValueError(
            "CSV is missing required column(s): " + ", ".join(sorted(missing_columns))
        )

    original_count = len(data)
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce")

    valid = (
        data["date"].notna()
        & data["category"].notna()
        & data["category"].astype(str).str.strip().ne("")
        & data["amount"].notna()
        & data["amount"].ge(0)
    )
    cleaned = data.loc[valid].copy()
    skipped = original_count - len(cleaned)

    if cleaned.empty:
        raise ValueError("The CSV contains no valid expense rows.")

    cleaned["category"] = cleaned["category"].astype(str).str.strip()
    cleaned["month"] = cleaned["date"].dt.to_period("M")
    return cleaned, skipped


def build_report(data):
    """Calculate monthly totals, category totals, and each month's top 3 expenses."""
    monthly_totals = data.groupby("month", sort=True)["amount"].sum()
    category_totals = data.groupby("category", sort=True)["amount"].sum()
    top_expenses = {}

    for month, group in data.groupby("month", sort=True):
        top_expenses[month] = group.sort_values(
            ["amount", "date", "category", "note"],
            ascending=[False, True, True, True],
            kind="mergesort",
        ).head(3)

    return monthly_totals, category_totals, top_expenses


def save_charts(monthly_totals, category_totals, output_dir):
    """Save a category bar chart and monthly spending line chart as PNG files."""
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(9, 5))
    category_totals.sort_values(ascending=False).plot(kind="bar", ax=ax)
    ax.set_title("Total Spending by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Amount (currency units)")
    ax.tick_params(axis="x", rotation=35)
    fig.tight_layout()
    fig.savefig(output_dir / "category_totals.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    x_labels = [str(month) for month in monthly_totals.index]
    ax.plot(x_labels, monthly_totals.values, marker="o", linewidth=2)
    ax.set_title("Monthly Spending")
    ax.set_xlabel("Month")
    ax.set_ylabel("Amount (currency units)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_dir / "monthly_spending.png", dpi=150)
    plt.close(fig)


def write_summary(data, skipped, monthly_totals, category_totals, top_expenses, output_file):
    """Write the validation count and spending analysis to a text report."""
    lines = [
        "MONTHLY EXPENSE REPORT",
        "=" * 24,
        f"Valid expense rows: {len(data)}",
        f"Skipped rows: {skipped}",
        "",
        "MONTHLY TOTALS",
        "--------------",
    ]
    for month, total in monthly_totals.items():
        lines.append(f"{month}: {total:.2f}")

    lines += ["", "SPENDING BY CATEGORY", "--------------------"]
    for category, total in category_totals.sort_values(ascending=False).items():
        lines.append(f"{category}: {total:.2f}")

    lines += ["", "TOP 3 EXPENSES PER MONTH", "------------------------"]
    for month, expenses in top_expenses.items():
        lines.append(f"\n{month}:")
        for _, row in expenses.iterrows():
            date = row["date"].strftime("%Y-%m-%d")
            lines.append(
                f"  {date} | {row['category']} | {row['amount']:.2f} | {row['note']}"
            )

    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    """Parse command-line arguments and generate the complete expense report."""
    parser = argparse.ArgumentParser(
        description="Create monthly expense summaries and charts from a CSV file."
    )
    parser.add_argument("csv_file", help="Input CSV with date, category, amount, note")
    parser.add_argument(
        "--output-dir",
        default="expense_report",
        help="Directory for report and chart files (default: expense_report)",
    )
    args = parser.parse_args()

    try:
        data, skipped = load_expenses(args.csv_file)
        monthly, categories, top_expenses = build_report(data)
        output_dir = Path(args.output_dir)
        save_charts(monthly, categories, output_dir)
        write_summary(
            data, skipped, monthly, categories, top_expenses,
            output_dir / "expense_summary.txt",
        )
    except (OSError, ValueError, pd.errors.ParserError) as error:
        parser.error(str(error))

    print(f"Valid rows: {len(data)}")
    print(f"Skipped rows: {skipped}")
    print(f"Report and charts saved in: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
