# What "a day" means for the bakery (decision D6): a calendar day in Copenhagen.
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo

BAKERY_TIMEZONE = ZoneInfo("Europe/Copenhagen")


def now_utc() -> datetime:
    # Kept as a function so tests can replace the clock.
    return datetime.now(timezone.utc)


def bakery_date(moment: datetime) -> date:
    # SQLite drops timezone metadata, so stored naive timestamps are UTC.
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(BAKERY_TIMEZONE).date()


def utc_start_of_day(day: date) -> datetime:
    # Build local midnight first so daylight saving changes use the correct offset.
    local_midnight = datetime.combine(day, time.min, BAKERY_TIMEZONE)
    return local_midnight.astimezone(timezone.utc)
