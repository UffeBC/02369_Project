from collections.abc import Iterator
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, SQLModel, select

from ..bakery_time import bakery_date, utc_start_of_day
from ..database import get_session
from ..models import Leftover, Product, ProductionRecord, SellOutRecord


router = APIRouter(prefix="/api/statistics", tags=["statistics"])


class WeekdayStatistics(SQLModel):
    product_id: int
    weekday: int
    produced: int | None = None
    closing_leftovers: int | None = None
    production_days: int = 0
    closing_count_days: int = 0
    sell_out_events: int = 0


def daily_quantities(
    session: Session,
    model: type[ProductionRecord] | type[Leftover],
    product_id: int | None,
    start_date: date | None,
    end_date: date | None,
) -> Iterator[ProductionRecord | Leftover]:
    query = select(model).order_by(model.id)

    if product_id is not None:
        query = query.where(model.product_id == product_id)

    if start_date is not None:
        query = query.where(model.date >= start_date)

    if end_date is not None:
        query = query.where(model.date <= end_date)

    # Older data can contain duplicate daily totals. Keep the earliest stored row.
    seen: set[tuple[int, date]] = set()

    for row in session.exec(query):

        key = (row.product_id, row.date)
        if key not in seen:
            seen.add(key)
            yield row


@router.get("/weekdays")
def get_weekday_statistics(
    product_id: int | None = Query(default=None, ge=1),
    start_date: date | None = None,
    end_date: date | None = None,
    session: Session = Depends(get_session),
) -> list[WeekdayStatistics]:
    """Compare recorded production, closing leftovers, and sell-outs by weekday."""

    if start_date is not None and end_date is not None and start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date must be on or before end_date.",
        )

    # Read all record types from one SQLite snapshot.
    session.connection().exec_driver_sql("BEGIN")


    if product_id is not None and session.get(Product, product_id) is None:
        raise HTTPException(status_code=404, detail="Product not found.")


    summaries: dict[tuple[int, int], WeekdayStatistics] = {}

    def summary_for(record_product_id: int, record_date: date) -> WeekdayStatistics:
        weekday = record_date.isoweekday()

        key = (record_product_id, weekday)
        if key not in summaries:
            summaries[key] = WeekdayStatistics(
                product_id=record_product_id,
                weekday=weekday,
            )
        return summaries[key]


    for row in daily_quantities(
        session, ProductionRecord, product_id, start_date, end_date
    ):

        summary = summary_for(row.product_id, row.date)
        summary.produced = (summary.produced or 0) + row.quantity
        summary.production_days += 1


    for row in daily_quantities(session, Leftover, product_id, start_date, end_date):

        summary = summary_for(row.product_id, row.date)
        summary.closing_leftovers = (summary.closing_leftovers or 0) + row.quantity
        summary.closing_count_days += 1


    events = select(SellOutRecord)

    if product_id is not None:
        events = events.where(SellOutRecord.product_id == product_id)

    if start_date is not None and start_date > date.min:
        events = events.where(
            SellOutRecord.sold_out_at >= utc_start_of_day(start_date)
        )

    if end_date is not None and end_date < date.max:
        next_day_start = utc_start_of_day(end_date + timedelta(days=1))
        events = events.where(SellOutRecord.sold_out_at < next_day_start)


    for event in session.exec(events):
        summary_for(event.product_id, bakery_date(event.sold_out_at)).sell_out_events += 1

    return [summaries[key] for key in sorted(summaries)]
