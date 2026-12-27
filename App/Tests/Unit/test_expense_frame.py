import pytest

from GUI.frames.ExpensesFrame import ExpensesFrame


class FakeValueWidget:
    """A small stand-in for a widget that returns a value with get()."""

    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value


class FakeLabel:
    """A small stand-in for a label that accepts configure(text=...)."""

    def __init__(self):
        self.text = ""

    def configure(self, **kwargs):
        self.text = kwargs["text"]


@pytest.fixture
def expense_frame():
    # Create the frame without initializing a real Tkinter window.
    frame = object.__new__(ExpensesFrame)

    frame.expenses = {
        1: {
            "name": "Rent",
            "amount": 1000.0,
            "period": "Monthly",
            "is_tracked": True,
        },
        2: {
            "name": "Electricity",
            "amount": 150.0,
            "period": "Monthly",
            "is_tracked": False,
        },
        3: {
            "name": "Groceries",
            "amount": 200.0,
            "period": "Weekly",
            "is_tracked": True,
        },
        4: {
            "name": "Internet",
            "amount": 50.0,
            "period": "Yearly",
            "is_tracked": False,
        },
    }

    frame.expense_search_entry = FakeValueWidget("")
    frame.expense_sort_options = FakeValueWidget("Name")
    frame.sort_ascending = True

    frame.monthly_expenses_label = FakeLabel()
    frame.yearly_expenses_label = FakeLabel()

    return frame


def test_filter_expenses_returns_all_when_search_is_empty(expense_frame):
    result = expense_frame.filter_expenses()

    assert len(result) == 4


def test_filter_expenses_is_case_insensitive(expense_frame):
    expense_frame.expense_search_entry.value = "ELECTRIC"

    result = expense_frame.filter_expenses()

    assert result == [(2, expense_frame.expenses[2])]


def test_filter_expenses_matches_partial_names(expense_frame):
    expense_frame.expense_search_entry.value = "net"

    result = expense_frame.filter_expenses()

    assert [expense_id for expense_id, _ in result] == [4]


def test_filter_expenses_returns_empty_when_no_match(expense_frame):
    expense_frame.expense_search_entry.value = "Water"

    result = expense_frame.filter_expenses()

    assert result == []

@pytest.mark.parametrize(
    ("sort_option", "ascending", "expected_ids"),
    [
        ("Name", True, [2, 3, 4, 1]),
        ("Name", False, [1, 4, 3, 2]),
        ("Cost", True, [4, 2, 3, 1]),
        ("Cost", False, [1, 3, 2, 4]),
        ("Period", True, [3, 1, 2, 4]),
        ("Period", False, [4, 1, 2, 3]),
        ("Tracked", True, [1, 3, 2, 4]),
        ("Tracked", False, [2, 4, 1, 3]),
    ],
)
def test_sort_expenses(expense_frame, sort_option, ascending, expected_ids):
    expense_frame.expense_sort_options.value = sort_option
    expense_frame.sort_ascending = ascending

    result = expense_frame.sort_expenses(
        list(expense_frame.expenses.items())
    )

    assert [expense_id for expense_id, _ in result] == expected_ids


def test_update_summary_calculates_monthly_and_yearly_totals(expense_frame):
    expense_frame.expenses = {
        1: {"name": "Daily", "amount": 10.0, "period": "Daily"},
        2: {"name": "Weekly", "amount": 20.0, "period": "Weekly"},
        3: {"name": "Bi-weekly", "amount": 30.0, "period": "Bi-weekly"},
        4: {"name": "Monthly", "amount": 40.0, "period": "Monthly"},
        5: {"name": "Bi-monthly", "amount": 50.0, "period": "Bi-monthly"},
        6: {"name": "Quarterly", "amount": 60.0, "period": "Quarterly"},
        7: {"name": "Yearly", "amount": 70.0, "period": "Yearly"},
    }

    expense_frame.update_summary()

    assert expense_frame.yearly_expenses_label.text == "Yearly Expenses: 6,560.00"
    assert expense_frame.monthly_expenses_label.text == "Monthly Expenses: 546.67"


def test_update_summary_handles_no_expenses(expense_frame):
    expense_frame.expenses = {}

    expense_frame.update_summary()

    assert expense_frame.yearly_expenses_label.text == "Yearly Expenses: 0.00"
    assert expense_frame.monthly_expenses_label.text == "Monthly Expenses: 0.00"