# Run with: pytest
from decimal import Decimal

from analyser import categorise, load_transactions, summarise, to_money

CATEGORIES = {"Rent": ["rent"], "Family": ["parent"]}
HEADER = "Receipt No.,Completion Time,Details,Transaction Status,Paid In,Withdrawn\n"


def test_to_money_handles_commas_minus_and_blank():
    assert to_money("-8,000.00") == Decimal("8000.00")
    assert to_money("") == 0


def test_whole_words_only():
    assert categorise("Parent contribution", CATEGORIES) == "Family"


def test_skips_failed_and_repeated_rows(tmp_path):
    # tmp_path is a temporary folder that pytest gives us.
    good = "A1,2026-11-01 09:00:00,Rent,Completed,,-100\n"
    failed = "A2,2026-11-01 09:00:00,Rent,Failed,,-100\n"
    path = tmp_path / "data.csv"
    path.write_text(HEADER + good + good + failed)

    months = summarise(load_transactions(path), CATEGORIES)
    assert months["2026-11"]["spending"] == {"Rent": Decimal(100)}