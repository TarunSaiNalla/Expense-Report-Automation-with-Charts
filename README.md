# Expense Report Automation with Charts

A command-line Python project that reads an expense CSV, skips invalid records, summarizes spending, generates two PNG charts, and writes a text report.

## Features

- Reads a CSV file using pandas.
- Skips rows with missing or non-numeric amounts, negative amounts, invalid dates, or missing categories; reports the skipped-row count.
- Calculates monthly totals and totals by category.
- Lists the three largest expenses for each month.
- Saves a category bar chart and monthly spending line chart.
- Accepts the input CSV filename as a command-line argument.
- Uses deterministic sorting so identical input produces identical report values and chart data.

## Requirements

- Python 3.9 or later
- pandas
- matplotlib

Install dependencies:

```bash
python -m pip install pandas matplotlib
```

## CSV format

The input CSV must contain these four column headers:

| Column | Description | Example |
|---|---|---|
| `date` | Expense date in a format pandas can parse | `2026-01-02` |
| `category` | Spending category | `Groceries` |
| `amount` | Non-negative numeric amount | `68.45` |
| `note` | Short description | `Weekly groceries` |

The sample file `sample_expenses.csv` contains 40+ made-up rows across January, February, and March 2026. It also includes deliberately invalid amount rows to demonstrate validation.

**Currency:** Amounts are treated as generic currency units because the CSV does not specify a currency. Use one currency consistently throughout a file.

## Run the script

From the repository folder:

```bash
python expense_report.py sample_expenses.csv
```

By default, the script creates an `expense_report/` folder containing:

```text
expense_summary.txt
category_totals.png
monthly_spending.png
```

Choose a different output directory:

```bash
python expense_report.py path/to/your_expenses.csv --output-dir my_report
```

## Sample terminal output

```text
Valid rows: 44
Skipped rows: 3
Report and charts saved in: .../expense_report
```

The exact absolute output path depends on your computer. The summary file contains monthly totals, category totals, and the top three expenses per month.

## Run twice / reproducibility check

Run the same command twice. The report values and chart data remain the same because the input is fixed and ties are sorted consistently. PNG file metadata may differ between runs, so compare the text report or plotted values rather than expecting byte-for-byte identical image files.

## Project structure

```text
expense-report-automation/
├── expense_report.py
├── sample_expenses.csv
├── README.md
├── charts/
│   ├── category_totals.png
│   └── monthly_spending.png
└── output/
    └── expense_summary.txt
```

## Publish to GitHub

1. Create a **public** GitHub repository named `expense-report-automation`.
2. Extract this project folder and open a terminal inside it.
3. Run:

```bash
git init
git add .
git commit -m "Add expense report automation"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/expense-report-automation.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.
