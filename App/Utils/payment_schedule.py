import calendar
from datetime import date, timedelta

EXPENSE_PERIODS = {
    "Daily",
    "Weekly",
    "Bi-weekly",
    "Monthly",
    "Bi-monthly",
    "Quarterly",
    "Yearly",
}

WARNING_RATIO = 0.3

def _validate_period(period):
    if period not in EXPENSE_PERIODS:
        raise ValueError(f"Period must be one of {EXPENSE_PERIODS}")

def _add_month(reference_date, months):
    month_index = reference_date.year * 12 + reference_date.month - 1 + months

    year = month_index // 12
    month = month_index % 12 + 1

    last_day = calendar.monthrange(year, month)[1]
    day = min(reference_date.day, last_day)

    return date(year, month, day)

def get_scheduled_date(reference_date, period, occurrence_index):
    _validate_period(period)

    if not isinstance(reference_date, date):
        raise TypeError("Reference date must be a datetime.date")

    if not isinstance(occurrence_index, int):
        raise TypeError("Occurrence index must be an integer")

    if period == "Daily":
        return reference_date + timedelta(days=occurrence_index)

    if period == "Weekly":
        return reference_date + timedelta(weeks=occurrence_index)

    if period == "Bi-weekly":
        return reference_date + timedelta(weeks=2 * occurrence_index)

    if period == "Monthly":
        return _add_month(reference_date, occurrence_index)

    if period == "Bi-monthly":
        return _add_month(reference_date, 2 * occurrence_index)

    if period == "Quarterly":
        return _add_month(reference_date, 3 * occurrence_index)

    if period == "Yearly":
        return _add_month(reference_date, 12 * occurrence_index)

    return None

def get_next_due_date(reference_date, period, today=None):
    _validate_period(period)

    if today is None:
        today = date.today()

    if not isinstance(today, date):
        raise TypeError("Today must be a datetime.date")

    if today <= reference_date:
        occurrence_index = 0
    elif period in ("Daily", "Weekly", "Bi-weekly"):
        days_per_occurrence = {
            "Daily": 1,
            "Weekly": 7,
            "Bi-weekly": 14
        }[period]

        days_elapsed = (today - reference_date).days
        occurrence_index = days_elapsed // days_per_occurrence

        if get_scheduled_date(reference_date, period, occurrence_index) < today:
            occurrence_index += 1
    else:
        if period == "Yearly":
            occurrence_index =today.year - reference_date.year
        else:
            months_per_occurrence = {
                "Monthly": 1,
                "Bi-monthly": 2,
                "Quarterly": 3
            }[period]

            months_elapsed = ((today.year - reference_date.year) * 12 + today.month - reference_date.month)
            occurrence_index = months_elapsed // months_per_occurrence

        if get_scheduled_date(reference_date, period, occurrence_index) < today:
            occurrence_index += 1

    due_date = get_scheduled_date(reference_date, period, occurrence_index)
    previous_due_date = get_scheduled_date(reference_date, period, occurrence_index - 1)

    interval_days = (due_date - previous_due_date).days
    days_remaining = (due_date - today).days

    warning_start_days = interval_days * WARNING_RATIO
    is_due_soon = (0 <= days_remaining <= warning_start_days)

    return {
        "occurrence_index": occurrence_index,
        "due_date": due_date,
        "previous_due_date": previous_due_date,
        "days_remaining": days_remaining,
        "interval_days": interval_days,
        "is_due_soon": is_due_soon
    }

def get_unpaid_occurrences(reference_date, period, paid_scheduled_dates=None, today=None):
    _validate_period(period)

    if not isinstance(reference_date, date):
        raise TypeError("Reference date must be a datetime.date")

    if today is None:
        today = date.today()

    if not isinstance(today, date):
        raise TypeError("Today must be a datetime.date")

    if paid_scheduled_dates is None:
        paid_scheduled_dates = set()

    paid_scheduled_dates = set(paid_scheduled_dates)

    for paid_date in paid_scheduled_dates:
        if not isinstance(paid_date, date):
            raise TypeError("Paid scheduled dates must contain datetime.date values")

    next_due_info = get_next_due_date(reference_date, period, today)
    last_due_index = next_due_info["occurrence_index"]

    if next_due_info["due_date"] > today:
        last_due_index -= 1

    unpaid_occurrences = []

    for occurrence_index in range(last_due_index + 1):
        scheduled_date = get_scheduled_date(reference_date, period, occurrence_index)

        if scheduled_date in paid_scheduled_dates:
            continue

        days_overdue = (today - scheduled_date).days

        unpaid_occurrences.append({
            "occurrence_index": occurrence_index,
            "scheduled_date": scheduled_date,
            "days_overdue": days_overdue,
            "is_overdue": days_overdue > 0,
        })

    return unpaid_occurrences

def get_expense_schedule_status(reference_date, period, paid_scheduled_dates=None, today=None):
    _validate_period(period)

    if reference_date is None:
        return {
            "status": "not_initialized",
            "next_due_date": None,
            "days_remaining": None,
            "is_due_soon": False,
            "unpaid_occurrences": [],
            "overdue_occurrences": [],
            "is_overdue": False,
        }

    next_due_info = get_next_due_date(reference_date, period, today)

    unpaid_occurrences = get_unpaid_occurrences(reference_date, period, paid_scheduled_dates, today)

    overdue_occurrences = [occurrence for occurrence in unpaid_occurrences if occurrence["is_overdue"]]

    is_overdue = len(overdue_occurrences) > 0
    is_due_soon = next_due_info["is_due_soon"]

    if is_overdue:
        status = "overdue"
    elif is_due_soon or not paid_scheduled_dates:
        status = "upcoming"
    else:
        status = "recently_paid"

    return {
        "status": status,
        "next_due_date": next_due_info["due_date"],
        "days_remaining": next_due_info["days_remaining"],
        "is_due_soon": is_due_soon,
        "unpaid_occurrences": unpaid_occurrences,
        "overdue_occurrences": overdue_occurrences,
        "is_overdue": is_overdue,
    }
