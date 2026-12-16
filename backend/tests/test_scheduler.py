"""Pure "next run time" functions — the only part of the scheduler worth unit
testing without actually waiting real wall-clock time."""

import datetime as dt

from sanchay.scheduler import IST, next_daily_run, next_weekly_run


def test_next_daily_run_same_day_if_before_6am_ist():
    # 2026-12-14 is a Monday. 03:00 IST is before the 06:00 run time.
    now = dt.datetime(2026, 12, 14, 3, 0, tzinfo=IST)
    result = next_daily_run(now)
    assert result.astimezone(IST) == dt.datetime(2026, 12, 14, 6, 0, tzinfo=IST)


def test_next_daily_run_next_day_if_after_6am_ist():
    now = dt.datetime(2026, 12, 14, 7, 0, tzinfo=IST)
    result = next_daily_run(now)
    assert result.astimezone(IST) == dt.datetime(2026, 12, 15, 6, 0, tzinfo=IST)


def test_next_daily_run_at_exactly_6am_rolls_to_next_day():
    now = dt.datetime(2026, 12, 14, 6, 0, tzinfo=IST)
    result = next_daily_run(now)
    assert result.astimezone(IST) == dt.datetime(2026, 12, 15, 6, 0, tzinfo=IST)


def test_next_weekly_run_lands_on_monday():
    # 2026-12-14 is a Monday; from a Wednesday it should land on the following Monday.
    wednesday = dt.datetime(2026, 12, 16, 10, 0, tzinfo=IST)
    result = next_weekly_run(wednesday)
    result_ist = result.astimezone(IST)
    assert result_ist.weekday() == 0  # Monday
    assert result_ist.date() == dt.date(2026, 12, 21)
    assert result_ist.hour == 6


def test_next_weekly_run_from_monday_morning_is_same_day():
    monday_early = dt.datetime(2026, 12, 14, 3, 0, tzinfo=IST)
    result = next_weekly_run(monday_early)
    assert result.astimezone(IST).date() == dt.date(2026, 12, 14)


def test_next_weekly_run_from_monday_after_run_time_is_next_week():
    monday_late = dt.datetime(2026, 12, 14, 7, 0, tzinfo=IST)
    result = next_weekly_run(monday_late)
    assert result.astimezone(IST).date() == dt.date(2026, 12, 21)


def test_next_run_times_accept_utc_input():
    # 2026-12-14 00:30 UTC == 2026-12-14 06:00 IST exactly.
    now_utc = dt.datetime(2026, 12, 14, 0, 30, tzinfo=dt.UTC)
    result = next_daily_run(now_utc)
    assert result.astimezone(IST).date() == dt.date(2026, 12, 15)
