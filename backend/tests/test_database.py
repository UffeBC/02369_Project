"""Tests for the database rules agreed in docs/database-design.md."""

from datetime import date

import pytest
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.database import initialize_database
from app.models import Leftover, Product, ProductionRecord


def test_foreign_keys_are_enforced(engine: Engine) -> None:
    # D1: every connection must have foreign key checks switched on.
    with engine.connect() as connection:
        assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1


def test_record_for_unknown_product_is_rejected(session: Session) -> None:
    # D1: the database itself refuses a row that points to a product that does not exist.
    session.add(Leftover(product_id=999, date=date(2026, 12, 6), quantity=5))
    with pytest.raises(IntegrityError):
        session.commit()


@pytest.mark.parametrize("model", [ProductionRecord, Leftover])
def test_second_row_for_same_product_and_day_is_rejected(session: Session, model) -> None:
    # D2: the database allows only one production row and one leftover row per product per day.
    product = Product(name="Rye bread")
    session.add(product)
    session.commit()

    session.add(model(product_id=product.id, date=date(2026, 12, 6), quantity=40))
    session.commit()
    session.add(model(product_id=product.id, date=date(2026, 12, 6), quantity=55))
    with pytest.raises(IntegrityError):
        session.commit()


def test_upgrade_removes_old_duplicates_and_adds_constraint(engine: Engine) -> None:
    # Simulate a database created before D2: no unique index, and duplicate rows.
    with engine.begin() as connection:
        connection.exec_driver_sql("DROP INDEX uq_productionrecord_product_date")
        connection.exec_driver_sql("DROP INDEX uq_leftover_product_date")
        connection.exec_driver_sql("INSERT INTO product (id, name, active) VALUES (1, 'Rye bread', 1)")
        for quantity in (40, 55):
            connection.exec_driver_sql(
                "INSERT INTO productionrecord (product_id, date, quantity) "
                f"VALUES (1, '2026-12-06', {quantity})"
            )
            connection.exec_driver_sql(
                "INSERT INTO leftover (product_id, date, quantity) "
                f"VALUES (1, '2026-12-06', {quantity})"
            )

    initialize_database(engine)
    initialize_database(engine)  # running the upgrade again must be harmless

    with Session(engine) as session:
        # The earliest row is kept, which is the one the API and statistics already used.
        assert [row.quantity for row in session.exec(select(ProductionRecord))] == [40]
        assert [row.quantity for row in session.exec(select(Leftover))] == [40]

        session.add(ProductionRecord(product_id=1, date=date(2026, 12, 6), quantity=70))
        with pytest.raises(IntegrityError):
            session.commit()
