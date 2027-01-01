from datetime import date

import pytest

from Utils.payment_schedule import (get_scheduled_date, get_next_due_date, get_unpaid_occurrences,
                                    get_expense_schedule_status)


@pytest.mark.parametrize(
    "reference_date, period, occurrence_index, expected_date",
    [
        # Monthly: month-end handling
        (date(2026, 1, 31), "Monthly", 0, date(2026, 1, 31)),
        (date(2026, 1, 31), "Monthly", 1, date(2026, 2, 28)),
        (date(2026, 1, 31), "Monthly", 2, date(2026, 3, 31)),
        (date(2026, 1, 31), "Monthly", 3, date(2026, 4, 30)),

        # Yearly: leap-year handling
        (date(2024, 2, 29), "Yearly", 0, date(2024, 2, 29)),
        (date(2024, 2, 29), "Yearly", 1, date(2025, 2, 28)),
        (date(2024, 2, 29), "Yearly", 2, date(2026, 2, 28)),
        (date(2024, 2, 29), "Yearly", 3, date(2027, 2, 28)),
        (date(2024, 2, 29), "Yearly", 4, date(2028, 2, 29)),

        # Bi-monthly: month-end handling
        (date(2026, 1, 31), "Bi-monthly", 0, date(2026, 1, 31)),
        (date(2026, 1, 31), "Bi-monthly", 1, date(2026, 3, 31)),
        (date(2026, 1, 31), "Bi-monthly", 2, date(2026, 5, 31)),
        (date(2026, 1, 31), "Bi-monthly", 3, date(2026, 7, 31)),

        # Other recurrence periods
        (date(2026, 1, 10), "Daily", 1, date(2026, 1, 11)),
        (date(2026, 1, 10), "Weekly", 1, date(2026, 1, 17)),
        (date(2026, 1, 10), "Bi-weekly", 1, date(2026, 1, 24)),
        (date(2026, 1, 10), "Quarterly", 1, date(2026, 4, 10)),
    ],
)
def test_get_scheduled_date(
        reference_date, period, occurrence_index, expected_date
):
    assert get_scheduled_date(
        reference_date, period, occurrence_index
    ) == expected_date


@pytest.mark.parametrize(
    "period",
    ["Unknown", "", "Monthlyy", None],
)
def test_get_scheduled_date_rejects_invalid_period(period):
    with pytest.raises(ValueError):
        get_scheduled_date(date(2026, 1, 10), period, 1)


def test_get_scheduled_date_rejects_non_date_reference():
    with pytest.raises(TypeError):
        get_scheduled_date("2026-01-10", "Monthly", 1)


def test_get_scheduled_date_rejects_non_integer_occurrence_index():
    with pytest.raises(TypeError):
        get_scheduled_date(date(2026, 1, 10), "Monthly", 1.5)


@pytest.mark.parametrize(
    "reference_date, period, today, expected_due_date",
    [
        # Reference date is today
        (date(2026, 1, 10), "Monthly", date(2026, 1, 10), date(2026, 1, 10)),

        # Reference date is in the future
        (date(2026, 2, 10), "Monthly", date(2026, 1, 10), date(2026, 2, 10)),

        # Today is exactly a scheduled date
        (date(2026, 1, 10), "Monthly", date(2026, 2, 10), date(2026, 2, 10)),

        # Today falls between scheduled dates
        (date(2026, 1, 10), "Monthly", date(2026, 2, 15), date(2026, 3, 10)),

        # Daily recurrence
        (date(2026, 1, 10), "Daily", date(2026, 1, 12), date(2026, 1, 12)),

        # Weekly recurrence
        (date(2026, 1, 10), "Weekly", date(2026, 1, 18), date(2026, 1, 24)),

        # Bi-weekly recurrence
        (date(2026, 1, 10), "Bi-weekly", date(2026, 1, 20), date(2026, 1, 24)),

        # Bi-monthly recurrence
        (date(2026, 1, 10), "Bi-monthly", date(2026, 2, 15), date(2026, 3, 10)),

        # Quarterly recurrence
        (date(2026, 1, 10), "Quarterly", date(2026, 4, 1), date(2026, 4, 10)),

        # Yearly recurrence
        (date(2026, 1, 10), "Yearly", date(2026, 8, 1), date(2027, 1, 10)),

        # Month-end transition
        (date(2026, 1, 31), "Monthly", date(2026, 2, 20), date(2026, 2, 28)),

        # Leap-year transition
        (date(2024, 2, 29), "Yearly", date(2025, 2, 20), date(2025, 2, 28)),
    ],
)
def test_get_next_due_date(
        reference_date, period, today, expected_due_date
):
    result = get_next_due_date(reference_date, period, today)

    assert result["due_date"] == expected_due_date


def test_get_next_due_date_returns_correct_interval_information():
    result = get_next_due_date(
        date(2026, 1, 10),
        "Monthly",
        date(2026, 2, 20),
    )

    assert result["occurrence_index"] == 2
    assert result["due_date"] == date(2026, 3, 10)
    assert result["previous_due_date"] == date(2026, 2, 10)
    assert result["days_remaining"] == 18
    assert result["interval_days"] == 28
    assert result["is_due_soon"] is False


def test_get_next_due_date_detects_due_soon():
    result = get_next_due_date(
        date(2026, 1, 10),
        "Monthly",
        date(2026, 3, 5),
    )

    assert result["due_date"] == date(2026, 3, 10)
    assert result["days_remaining"] == 5
    assert result["is_due_soon"] is True


def test_get_next_due_date_detects_not_due_soon():
    result = get_next_due_date(
        date(2026, 1, 10),
        "Monthly",
        date(2026, 3, 1),
    )

    assert result["days_remaining"] == 9
    assert result["is_due_soon"] is False


def test_get_next_due_date_rejects_invalid_period():
    with pytest.raises(ValueError):
        get_next_due_date(
            date(2026, 1, 10),
            "Unknown",
            date(2026, 1, 15),
        )


def test_get_next_due_date_rejects_invalid_today():
    with pytest.raises(TypeError):
        get_next_due_date(
            date(2026, 1, 10),
            "Monthly",
            "2026-02-10",
        )


@pytest.mark.parametrize(
    "reference_date, period, today, expected_remaining, expected_due_soon",
    [
        # 31-day interval: 30% = 9.3 days
        # 9 days remaining is inside the warning window.
        (date(2026, 1, 31), "Monthly", date(2026, 3, 22), 9, True),

        # 10 days remaining is outside the warning window.
        (date(2026, 1, 31), "Monthly", date(2026, 3, 21), 10, False),

        # 28-day interval: 30% = 8.4 days
        (date(2026, 2, 28), "Monthly", date(2026, 3, 19), 9, False),
        (date(2026, 2, 28), "Monthly", date(2026, 3, 20), 8, True),

        # 30-day interval: 30% = 9 days exactly
        (date(2026, 4, 30), "Monthly", date(2026, 5, 21), 9, True),
        (date(2026, 4, 30), "Monthly", date(2026, 5, 20), 10, False),

        # 365-day interval: 30% = 109.5 days
        (date(2025, 1, 1), "Yearly", date(2025, 9, 14), 109, True),
        (date(2025, 1, 1), "Yearly", date(2025, 9, 13), 110, False),

        # Due today should also be considered due soon.
        (date(2026, 1, 10), "Monthly", date(2026, 2, 10), 0, True),
    ],
)
def test_warning_window_boundary(
        reference_date,
        period,
        today,
        expected_remaining,
        expected_due_soon,
):
    result = get_next_due_date(reference_date, period, today)

    assert result["days_remaining"] == expected_remaining
    assert result["is_due_soon"] is expected_due_soon


def test_get_unpaid_occurrences_returns_all_unpaid_dates():
    result = get_unpaid_occurrences(
        date(2026, 1, 10),
        "Monthly",
        today=date(2026, 4, 15),
    )

    assert [item["scheduled_date"] for item in result] == [
        date(2026, 1, 10),
        date(2026, 2, 10),
        date(2026, 3, 10),
        date(2026, 4, 10),
    ]


def test_get_unpaid_occurrences_excludes_paid_dates():
    result = get_unpaid_occurrences(
        date(2026, 1, 10),
        "Monthly",
        paid_scheduled_dates={
            date(2026, 1, 10),
            date(2026, 3, 10),
        },
        today=date(2026, 4, 15),
    )

    assert [item["scheduled_date"] for item in result] == [
        date(2026, 2, 10),
        date(2026, 4, 10),
    ]


def test_get_unpaid_occurrences_includes_occurrence_due_today():
    result = get_unpaid_occurrences(
        date(2026, 1, 10),
        "Monthly",
        today=date(2026, 2, 10),
    )

    assert result[-1]["scheduled_date"] == date(2026, 2, 10)
    assert result[-1]["days_overdue"] == 0
    assert result[-1]["is_overdue"] is False


def test_get_unpaid_occurrences_calculates_days_overdue():
    result = get_unpaid_occurrences(
        date(2026, 1, 10),
        "Monthly",
        today=date(2026, 3, 15),
    )

    march_occurrence = next(
        item for item in result
        if item["scheduled_date"] == date(2026, 3, 10)
    )

    assert march_occurrence["days_overdue"] == 5
    assert march_occurrence["is_overdue"] is True


def test_get_unpaid_occurrences_returns_empty_before_reference_date():
    result = get_unpaid_occurrences(
        date(2026, 2, 10),
        "Monthly",
        today=date(2026, 1, 10),
    )

    assert result == []


def test_get_unpaid_occurrences_returns_empty_when_all_are_paid():
    result = get_unpaid_occurrences(
        date(2026, 1, 10),
        "Monthly",
        paid_scheduled_dates={
            date(2026, 1, 10),
            date(2026, 2, 10),
            date(2026, 3, 10),
        },
        today=date(2026, 3, 15),
    )

    assert result == []


def test_get_unpaid_occurrences_handles_month_end():
    result = get_unpaid_occurrences(
        date(2026, 1, 31),
        "Monthly",
        today=date(2026, 3, 31),
    )

    assert [item["scheduled_date"] for item in result] == [
        date(2026, 1, 31),
        date(2026, 2, 28),
        date(2026, 3, 31),
    ]


def test_get_unpaid_occurrences_handles_multiple_missed_payments():
    result = get_unpaid_occurrences(
        date(2026, 1, 10),
        "Monthly",
        paid_scheduled_dates={date(2026, 2, 10)},
        today=date(2026, 4, 15),
    )

    assert [item["scheduled_date"] for item in result] == [
        date(2026, 1, 10),
        date(2026, 3, 10),
        date(2026, 4, 10),
    ]

    assert all(item["is_overdue"] for item in result)


@pytest.mark.parametrize(
    "reference_date, period, today, expected_dates",
    [
        (
                date(2026, 1, 5),
                "Weekly",
                date(2026, 1, 20),
                [
                    date(2026, 1, 5),
                    date(2026, 1, 12),
                    date(2026, 1, 19),
                ],
        ),
        (
                date(2026, 1, 5),
                "Bi-weekly",
                date(2026, 2, 5),
                [
                    date(2026, 1, 5),
                    date(2026, 1, 19),
                    date(2026, 2, 2),
                ],
        ),
    ],
)
def test_get_unpaid_occurrences_weekly_periods(
        reference_date, period, today, expected_dates
):
    result = get_unpaid_occurrences(
        reference_date,
        period,
        today=today,
    )

    assert [item["scheduled_date"] for item in result] == expected_dates


@pytest.mark.parametrize(
    "reference_date, period, today, expected_dates",
    [
        (
                date(2026, 1, 15),
                "Quarterly",
                date(2026, 10, 20),
                [
                    date(2026, 1, 15),
                    date(2026, 4, 15),
                    date(2026, 7, 15),
                    date(2026, 10, 15),
                ],
        ),
        (
                date(2024, 2, 29),
                "Yearly",
                date(2027, 3, 1),
                [
                    date(2024, 2, 29),
                    date(2025, 2, 28),
                    date(2026, 2, 28),
                    date(2027, 2, 28),
                ],
        ),
    ],
)
def test_get_unpaid_occurrences_long_periods(
        reference_date, period, today, expected_dates
):
    result = get_unpaid_occurrences(
        reference_date,
        period,
        today=today,
    )

    assert [item["scheduled_date"] for item in result] == expected_dates


@pytest.mark.parametrize(
    "invalid_paid_dates",
    [
        {"2026-01-10"},
        {123},
        {None},
    ],
)
def test_get_unpaid_occurrences_rejects_invalid_paid_dates(
        invalid_paid_dates,
):
    with pytest.raises(TypeError):
        get_unpaid_occurrences(
            date(2026, 1, 10),
            "Monthly",
            paid_scheduled_dates=invalid_paid_dates,
            today=date(2026, 2, 15),
        )


def test_get_unpaid_occurrences_distinguishes_overdue_from_due_today():
    result = get_unpaid_occurrences(
        date(2026, 1, 10),
        "Monthly",
        paid_scheduled_dates={date(2026, 2, 10)},
        today=date(2026, 3, 10),
    )

    assert len(result) == 2

    assert result[0]["scheduled_date"] == date(2026, 1, 10)
    assert result[0]["days_overdue"] == 59
    assert result[0]["is_overdue"] is True

    assert result[1]["scheduled_date"] == date(2026, 3, 10)
    assert result[1]["days_overdue"] == 0
    assert result[1]["is_overdue"] is False


from datetime import date


def test_status_not_initialized():
    result = get_expense_schedule_status(
        reference_date=None,
        period="Monthly"
    )

    assert result["status"] == "not_initialized"
    assert result["next_due_date"] is None
    assert result["days_remaining"] is None
    assert result["is_due_soon"] is False
    assert result["unpaid_occurrences"] == []
    assert result["overdue_occurrences"] == []
    assert result["is_overdue"] is False


def test_status_upcoming_before_first_payment():
    result = get_expense_schedule_status(
        reference_date=date(2027, 2, 10),
        period="Monthly",
        today=date(2027, 1, 10)
    )

    assert result["status"] == "upcoming"
    assert result["next_due_date"] == date(2027, 2, 10)
    assert result["days_remaining"] == 31
    assert result["is_overdue"] is False
    assert result["unpaid_occurrences"] == []


def test_status_upcoming_due_soon():
    result = get_expense_schedule_status(
        reference_date=date(2027, 1, 10),
        period="Monthly",
        paid_scheduled_dates={date(2027, 1, 10)},
        today=date(2027, 2, 5)
    )

    assert result["status"] == "upcoming"
    assert result["next_due_date"] == date(2027, 2, 10)
    assert result["days_remaining"] == 5
    assert result["is_due_soon"] is True
    assert result["is_overdue"] is False


def test_status_due_today_is_upcoming():
    result = get_expense_schedule_status(
        reference_date=date(2027, 1, 10),
        period="Monthly",
        paid_scheduled_dates={date(2027, 1, 10)},
        today=date(2027, 2, 10)
    )

    assert result["status"] == "upcoming"
    assert result["days_remaining"] == 0
    assert result["is_due_soon"] is True
    assert result["is_overdue"] is False


def test_status_recently_paid():
    result = get_expense_schedule_status(
        reference_date=date(2027, 1, 10),
        period="Monthly",
        paid_scheduled_dates={date(2027, 1, 10)},
        today=date(2027, 1, 15)
    )

    assert result["status"] == "recently_paid"
    assert result["next_due_date"] == date(2027, 2, 10)
    assert result["days_remaining"] == 26
    assert result["is_due_soon"] is False
    assert result["is_overdue"] is False
    assert result["unpaid_occurrences"] == []


def test_status_overdue():
    result = get_expense_schedule_status(
        reference_date=date(2027, 1, 10),
        period="Monthly",
        paid_scheduled_dates={date(2027, 1, 10)},
        today=date(2027, 2, 15)
    )

    assert result["status"] == "overdue"
    assert result["is_overdue"] is True
    assert len(result["overdue_occurrences"]) == 1
    assert result["overdue_occurrences"][0]["scheduled_date"] == date(2027, 2, 10)
    assert result["overdue_occurrences"][0]["days_overdue"] == 5


def test_status_multiple_unpaid_occurrences():
    result = get_expense_schedule_status(
        reference_date=date(2027, 1, 10),
        period="Monthly",
        paid_scheduled_dates={date(2027, 1, 10)},
        today=date(2027, 3, 15)
    )

    assert result["status"] == "overdue"
    assert len(result["unpaid_occurrences"]) == 2
    assert len(result["overdue_occurrences"]) == 2

    assert result["overdue_occurrences"][0]["scheduled_date"] == date(2027, 2, 10)
    assert result["overdue_occurrences"][1]["scheduled_date"] == date(2027, 3, 10)


def test_status_overdue_takes_priority_over_due_soon():
    result = get_expense_schedule_status(
        reference_date=date(2027, 1, 10),
        period="Monthly",
        paid_scheduled_dates={date(2027, 1, 10)},
        today=date(2027, 2, 15)
    )

    assert result["status"] == "overdue"
    assert result["is_overdue"] is True
