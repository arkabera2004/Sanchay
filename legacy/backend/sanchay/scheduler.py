"""In-process scheduler, off by default (SCHEDULER_ENABLED=false).

When enabled: weekly run every Monday 06:00 IST, daily run every day
06:00 IST. No new dependency — a plain asyncio loop started from the
FastAPI lifespan. IST has no DST, so a fixed UTC+5:30 offset is exact
year-round.
"""

from __future__ import annotations

import asyncio
import datetime as dt
import logging

logger = logging.getLogger("sanchay.scheduler")

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
RUN_HOUR_IST = 6


def next_daily_run(now: dt.datetime) -> dt.datetime:
    """The next 06:00 IST at or after `now` (any `now` tzinfo; returns UTC)."""
    now_ist = now.astimezone(IST)
    candidate = now_ist.replace(hour=RUN_HOUR_IST, minute=0, second=0, microsecond=0)
    if candidate <= now_ist:
        candidate += dt.timedelta(days=1)
    return candidate.astimezone(dt.UTC)


def next_weekly_run(now: dt.datetime) -> dt.datetime:
    """The next Monday 06:00 IST at or after `now` (returns UTC)."""
    now_ist = now.astimezone(IST)
    candidate = now_ist.replace(hour=RUN_HOUR_IST, minute=0, second=0, microsecond=0)
    days_until_monday = (0 - candidate.weekday()) % 7  # Monday == 0
    candidate += dt.timedelta(days=days_until_monday)
    if candidate <= now_ist:
        candidate += dt.timedelta(days=7)
    return candidate.astimezone(dt.UTC)


async def _loop(next_run_fn, run_fn, label: str) -> None:
    while True:
        now = dt.datetime.now(dt.UTC)
        next_run = next_run_fn(now)
        sleep_seconds = max((next_run - now).total_seconds(), 0)
        logger.info("scheduler: next %s run at %s UTC (sleeping %.0fs)", label, next_run.isoformat(), sleep_seconds)
        await asyncio.sleep(sleep_seconds)
        try:
            # run_weekly/run_daily use sync SQLAlchemy sessions — keep them off the event loop.
            await asyncio.to_thread(run_fn)
        except Exception:
            logger.exception("scheduler: %s run failed", label)


def start(run_weekly_fn, run_daily_fn) -> list[asyncio.Task]:
    return [
        asyncio.create_task(_loop(next_weekly_run, run_weekly_fn, "weekly")),
        asyncio.create_task(_loop(next_daily_run, run_daily_fn, "daily")),
    ]
