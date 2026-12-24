# M-Pesa Spending Analyser

A command-line tool that shows where your money goes each month.

## The problem
A list of M-Pesa transactions is long, and it is hard to see from it how much went to rent, food or charges. This tool groups the transactions and totals them.

## Features
- Money in, money out and net amount for each month
- Spending by category, including transaction charges
- Monthly budget warnings
- Skips transactions that are not completed, and exact repeated rows
- Categories you can edit without touching the code
- Export to CSV

## Requirements
Python 3.8 or newer. The program uses only the standard library. Tests need pytest.

## Setup
    git clone https://github.com/otienoryan786-lab/mpesa-analyser.git
    cd mpesa-analyser
    python3 -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements-dev.txt

## Usage
    python3 analyser.py
    python3 analyser.py my_statement.csv
    python3 analyser.py --budget Food=2000 --budget Rent=8000
    python3 analyser.py --export report.csv

## Input format
A CSV file with these column names:

| Column | Example |
|---|---|
| Receipt No. | DEMO001 |
| Completion Time | 2026-11-02 10:00:00 (year first) |
| Details | Pay Bill to Landlord Rent |
| Transaction Status | Completed |
| Paid In | 25,000.00 or blank |
| Withdrawn | -8,000.00 or blank |

## Categories
Edit `categories.json`. Keywords match whole words, ignoring capitals. The first matching category wins, so `Charges` is listed first. Anything unmatched is `Other`.

## How it works
1. `load_transactions` reads and cleans the rows.
2. `categorise` matches each description to a category.
3. `summarise` totals the amounts by month.
4. `print_report` and `export_report` show the results.

Money uses `Decimal`, which avoids the rounding errors of `float`.

## Project files
| File | Purpose |
|---|---|
| analyser.py | The program |
| categories.json | Category keywords |
| transactions.csv | Made-up sample data |
| test_analyser.py | Tests |
| requirements-dev.txt | Testing tools |
| .gitignore | Files Git must skip |
| .github/workflows/tests.yml | Automatic tests |

## Testing
    python3 -m pytest

GitHub Actions also runs the tests on every push.

## Privacy
The program runs on your computer and sends nothing anywhere. `.gitignore` blocks CSV, PDF and Excel files, except the sample data. Never save real data over `transactions.csv`, and check `git status` before each commit.

## Limitations
- Reads CSV only, not PDF statements.
- Not yet tested on a real M-Pesa statement, so check the column names and totals.
- Keyword matching can put a transaction in the wrong category.
- Transfers to your own savings count as spending.

## Ideas for later
PDF import, charts and a web interface.# mpesa-analyser
