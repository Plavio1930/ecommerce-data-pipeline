"""Tests for pipeline/clean.py. Run from the project folder: python -m pytest"""
import sys
from pathlib import Path

# Lets the tests import the files in the pipeline folder
sys.path.insert(0, str(Path(__file__).parent.parent / "pipeline"))

from clean import fill_missing, find_problem, remove_duplicates


def make_order(**changes):
    """A good order. Each test changes only the part it cares about."""
    order = {
        "order_id": "O1", "customer_id": "C1", "city": "Chennai",
        "product_id": "P1", "quantity": 2, "unit_price": 100.0,
        "order_date": "2026-12-01", "status": "placed",
        "updated_at": "2026-12-01T10:00:00",
    }
    order.update(changes)
    return order


def test_good_order_has_no_problem():
    assert find_problem(make_order()) is None


def test_missing_city_becomes_unknown():
    assert fill_missing(make_order(city=None))["city"] == "Unknown"


def test_missing_customer_is_rejected():
    assert find_problem(make_order(customer_id=None)) == "missing customer_id"


def test_zero_quantity_is_rejected():
    assert find_problem(make_order(quantity=0)) == "quantity must be above 0"


def test_negative_quantity_is_rejected():
    assert find_problem(make_order(quantity=-1)) == "quantity must be above 0"


def test_impossible_date_is_rejected():
    assert find_problem(make_order(order_date="31/31/2026")) == "order_date is not a real date"


def test_duplicates_keep_the_newest():
    old = make_order(status="placed", updated_at="2026-12-01T10:00:00")
    new = make_order(status="delivered", updated_at="2026-12-02T10:00:00")
    assert remove_duplicates([new, old]) == [new]



def test_quantity_above_100_is_rejected():
    assert find_problem(make_order(quantity=101)) == "quantity is above 100"


def test_unknown_status_is_rejected():
    assert find_problem(make_order(status="lost")) == "status is not valid"