from datetime import date, datetime, timezone

from app.models import Leftover, ProductionRecord, SellOutRecord


STATISTICS_URL = "/api/statistics/weekdays"


def test_totals_by_product_and_weekday_keep_missing_counts_separate(
    client, session, make_product
):

    bread = make_product("Bread")

    pastry = make_product("Pastry")
    monday = date(2026, 11, 16)
    next_monday = date(2026, 11, 23)


    session.add_all(
        [
            ProductionRecord(product_id=bread.id, date=monday, quantity=10),
            ProductionRecord(product_id=bread.id, date=next_monday, quantity=12),
            Leftover(product_id=bread.id, date=monday, quantity=0),
            ProductionRecord(product_id=pastry.id, date=monday, quantity=7),
            SellOutRecord(
                product_id=pastry.id,
                sold_out_at=datetime(2026, 11, 17, 12, tzinfo=timezone.utc),
            ),
        ]
    )
    bread.active = False

    session.commit()


    response = client.get(STATISTICS_URL)


    assert response.status_code == 200

    assert response.json() == [
        {
            "product_id": bread.id,
            "weekday": 1,
            "produced": 22,
            "closing_leftovers": 0,
            "production_days": 2,
            "closing_count_days": 1,
            "sell_out_events": 0,
        },
        {
            "product_id": pastry.id,
            "weekday": 1,
            "produced": 7,
            "closing_leftovers": None,
            "production_days": 1,
            "closing_count_days": 0,
            "sell_out_events": 0,
        },
        {
            "product_id": pastry.id,
            "weekday": 2,
            "produced": None,
            "closing_leftovers": None,
            "production_days": 0,
            "closing_count_days": 0,
            "sell_out_events": 1,
        },
    ]


def test_date_filters_use_copenhagen_midnight_on_dst_change(
    client, session, make_product
):

    bread = make_product("Bread")

    pastry = make_product("Pastry")
    sunday = date(2026, 3, 29)


    session.add_all(
        [
            ProductionRecord(product_id=bread.id, date=sunday, quantity=15),
            Leftover(product_id=bread.id, date=sunday, quantity=3),
            Leftover(product_id=bread.id, date=date(2026, 3, 30), quantity=8),
            SellOutRecord(
                product_id=pastry.id,
                sold_out_at=datetime(2026, 3, 29, 12, tzinfo=timezone.utc),
            ),
            SellOutRecord(
                product_id=bread.id,
                sold_out_at=datetime(2026, 3, 28, 22, 59, tzinfo=timezone.utc),
            ),
            # The Sunday boundary moves from 23:00 to 22:00 UTC during DST.
            SellOutRecord(
                product_id=bread.id,
                sold_out_at=datetime(2026, 3, 28, 23, tzinfo=timezone.utc),
            ),
            SellOutRecord(
                product_id=bread.id,
                sold_out_at=datetime(2026, 3, 29, 22, tzinfo=timezone.utc),
            ),
        ]
    )

    session.commit()


    response = client.get(
        STATISTICS_URL,
        params={
            "product_id": bread.id,
            "start_date": sunday.isoformat(),
            "end_date": sunday.isoformat(),
        },
    )


    assert response.status_code == 200

    assert response.json() == [
        {
            "product_id": bread.id,
            "weekday": 7,
            "produced": 15,
            "closing_leftovers": 3,
            "production_days": 1,
            "closing_count_days": 1,
            "sell_out_events": 1,
        }
    ]


def test_empty_history_and_invalid_filters(client, make_product):

    bread = make_product()


    assert client.get(STATISTICS_URL, params={"product_id": bread.id}).json() == []

    assert (
        client.get(STATISTICS_URL, params={"product_id": bread.id + 1}).status_code
        == 404
    )

    assert (
        client.get(
            STATISTICS_URL,
            params={"start_date": "2026-11-23", "end_date": "2026-11-16"},
        ).status_code
        == 422
    )
