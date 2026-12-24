"""M-Pesa Spending Analyser: monthly income, spending and budget report."""

import argparse
import csv
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED = {"Receipt No.", "Completion Time", "Details",
            "Transaction Status", "Paid In", "Withdrawn"}


def to_money(text):
    """Turn text such as '-8,000.00' into a positive Decimal. Blank means 0."""
    cleaned = (text or "").replace(",", "").strip()
    # abs() because some files show money out with a minus sign.
    return abs(Decimal(cleaned)) if cleaned else Decimal(0)


def load_transactions(filename):
    """Read the file, keeping completed rows and skipping exact repeats."""
    transactions = []
    seen = set()   # a set remembers what we have already added

    # utf-8-sig also copes with the hidden mark Excel adds to CSV files.
    with open(filename, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        # Fail early, with a clear message, if a column is missing.
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")

        for row in reader:
            if row["Transaction Status"].strip().lower() != "completed":
                continue   # failed transactions never moved any money

            item = {
                "receipt": row["Receipt No."],
                "month": row["Completion Time"][:7],   # "2026-11"
                "details": row["Details"],
                "paid_in": to_money(row["Paid In"]),
                "withdrawn": to_money(row["Withdrawn"]),
            }
            # A payment and its charge can share a receipt number,
            # so the receipt alone is not enough to spot a repeat.
            key = (item["receipt"], item["details"],
                   item["paid_in"], item["withdrawn"])
            if key not in seen:
                seen.add(key)
                transactions.append(item)

    return transactions


def categorise(details, categories):
    """Return the first category with a keyword found as a whole word."""
    for category, keywords in categories.items():
        for keyword in keywords:
            # \b marks a word edge, so "rent" does not match "parent".
            pattern = rf"\b{re.escape(keyword)}\b"
            if re.search(pattern, details, re.IGNORECASE):
                return category
    return "Other"


def summarise(transactions, categories):
    """Group totals by month."""
    months = {}
    for item in transactions:
        # setdefault creates the month the first time we meet it.
        month = months.setdefault(item["month"], {"in": Decimal(0), "spending": {}})
        month["in"] += item["paid_in"]

        if item["withdrawn"]:
            category = categorise(item["details"], categories)
            spent = month["spending"].get(category, Decimal(0))
            month["spending"][category] = spent + item["withdrawn"]
    return months


def print_report(months, budgets):
    """Print each month, biggest spending first, and flag budgets passed."""
    for name in sorted(months):
        data = months[name]
        money_out = sum(data["spending"].values(), Decimal(0))

        print(f"\n=== {name} ===")
        print(f"Money in:  KES {data['in']:,.2f}")
        print(f"Money out: KES {money_out:,.2f}")
        print(f"Net:       KES {data['in'] - money_out:,.2f}")

        ordered = sorted(data["spending"].items(), key=lambda p: p[1], reverse=True)
        for category, total in ordered:
            line = f"  {category:<12} KES {total:>10,.2f}"
            limit = budgets.get(category)
            if limit is not None and total > limit:
                line += f"  OVER BUDGET by KES {total - limit:,.2f}"
            print(line)


def export_report(months, filename):
    """Save the totals to a CSV that opens in Excel or Google Sheets."""
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["month", "category", "amount"])
        for name in sorted(months):
            for category, total in months[name]["spending"].items():
                writer.writerow([name, category, total])


def parse_budget(text):
    """Turn 'Food=5000' typed in the terminal into ('Food', Decimal)."""
    try:
        category, amount = text.split("=")
        return category, Decimal(amount)
    except (ValueError, InvalidOperation):
        raise argparse.ArgumentTypeError("use the form Category=Amount")


def main():
    folder = Path(__file__).parent   # the folder this script is in

    parser = argparse.ArgumentParser(description="Analyse M-Pesa transactions.")
    parser.add_argument("file", nargs="?", default=folder / "transactions.csv",
                        help="CSV file to read (default: the sample data)")
    parser.add_argument("--budget", action="append", type=parse_budget, default=[],
                        help="monthly limit, e.g. Food=5000 (can be repeated)")
    parser.add_argument("--export", help="save the totals to this CSV file")
    args = parser.parse_args()

    try:
        with open(folder / "categories.json", encoding="utf-8") as file:
            categories = json.load(file)
        transactions = load_transactions(args.file)
        months = summarise(transactions, categories)
        print_report(months, dict(args.budget))
        if args.export:
            export_report(months, args.export)
            print(f"\nSaved to {args.export}")
    except FileNotFoundError as error:
        print(f"File not found: {error.filename}")
    except InvalidOperation:
        print("An amount in the CSV is not a number.")
    except ValueError as error:   # missing columns or broken JSON
        print(f"Could not read the data: {error}")


if __name__ == "__main__":
    main()