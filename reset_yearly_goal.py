#!/usr/bin/env python3
"""
reset_yearly_goal.py

One-time reset of the reading goal for 2027, run by
.github/workflows/reset-yearly-goal.yml just after midnight (Toronto) on
January 1, 2027.

WHY THIS EXISTS: yearly_goal.liquid labels the widget with the current year,
but nothing else in the pipeline empties goal.finished_books. Without this,
the 2026 books would show under "2027 Reading Goal".

The 2026 list stays available in git history.
"""

from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

from reading_lib import load_data, save_data

RESET_YEAR = 2027


def reset_goal(data, today):
    """Empty the finished list once. Returns True if anything changed."""
    # Cron fires every January 1, so refuse to touch any other year.
    if today.year != RESET_YEAR:
        return False
    # The workflow has several retry times. This marker makes every run after
    # the first a no-op, so books finished in 2027 are never wiped.
    if data["goal"].get("year") == RESET_YEAR:
        return False

    data["goal"]["finished_books"] = []
    data["goal"]["books_read_this_year"] = 0
    data["goal"]["year"] = RESET_YEAR
    # yearly_goal is left alone on purpose: whatever target is set carries over.
    data["last_updated"] = datetime.now(timezone.utc).isoformat()
    return True


def main():
    # The GitHub runner's clock is UTC, so ask for Toronto's date explicitly.
    today = datetime.now(ZoneInfo("America/Toronto")).date()
    data = load_data()
    if reset_goal(data, today):
        save_data(data)
        print(f"Reset for {RESET_YEAR}: 0 / {data['goal']['yearly_goal']}")
    else:
        print(f"Nothing to do (Toronto date {today})")


if __name__ == "__main__":
    main()
