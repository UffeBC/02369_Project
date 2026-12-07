# gets connection to DB
import logging
import os
import sqlite3
from pathlib import Path

from sqlalchemy import event, inspect
from sqlalchemy.engine import Engine
from sqlmodel import SQLModel, Session, create_engine

# create_all only knows tables whose models are imported, so import them here.
from . import models  # noqa: F401

logger = logging.getLogger(__name__)

# SQLite ignores foreign keys unless each connection switches them on (decision D1).
@event.listens_for(Engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    if isinstance(dbapi_connection, sqlite3.Connection):
        dbapi_connection.execute("PRAGMA foreign_keys = ON")


# SQLite database. Always backend/bakery.db, whichever folder the server is started from.
# Set the DATABASE_URL environment variable to use a different database.
BACKEND_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(BACKEND_DIR / 'bakery.db').as_posix()}")

# Establish connection
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


def initialize_database(database_engine=engine):
    # SQLite's create_all only creates missing tables.
    with database_engine.begin() as connection:
        connection.exec_driver_sql("BEGIN IMMEDIATE")
        SQLModel.metadata.create_all(connection)
        columns = {column["name"] for column in inspect(connection).get_columns("product")}
        if "category_id" not in columns:
            connection.exec_driver_sql(
                "ALTER TABLE product ADD COLUMN category_id INTEGER REFERENCES category(id)"
            )
        if "active" not in columns:
            connection.exec_driver_sql(
                "ALTER TABLE product ADD COLUMN active BOOLEAN NOT NULL DEFAULT 1"
            )
        category_columns = {column["name"] for column in inspect(connection).get_columns("category")}
        if "leftover_target_percent" not in category_columns:
            connection.exec_driver_sql(
                "ALTER TABLE category ADD COLUMN leftover_target_percent INTEGER"
            )
        enforce_one_row_per_day(connection)


def enforce_one_row_per_day(connection):
    # Decision D2: one production row and one leftover row per product per day.
    # create_all only adds the unique index to new tables, so older databases get it here.
    # Older databases may hold duplicates. Keep the earliest row, which is the one
    # the API updated and the statistics counted. The other rows are moved to a
    # <table>_duplicates backup table rather than deleted, so no quantity is lost.
    for table in ("productionrecord", "leftover"):  # fixed names, never user input
        extra_rows = (
            f"FROM {table} WHERE id NOT IN "
            f"(SELECT MIN(id) FROM {table} GROUP BY product_id, date)"
        )
        count = connection.exec_driver_sql(f"SELECT COUNT(*) {extra_rows}").scalar()
        if count:
            backup = f"{table}_duplicates"
            connection.exec_driver_sql(
                f"CREATE TABLE IF NOT EXISTS {backup} ("
                "id INTEGER, product_id INTEGER, date DATE, quantity INTEGER, moved_at DATETIME)"
            )
            connection.exec_driver_sql(
                f"INSERT INTO {backup} (id, product_id, date, quantity, moved_at) "
                f"SELECT id, product_id, date, quantity, CURRENT_TIMESTAMP {extra_rows}"
            )
            connection.exec_driver_sql(f"DELETE {extra_rows}")
            logger.warning(
                "Moved %d duplicate daily rows from %s to %s. The earliest row for each "
                "product and day was kept.", count, table, backup,
            )
        connection.exec_driver_sql(
            f"CREATE UNIQUE INDEX IF NOT EXISTS uq_{table}_product_date "
            f"ON {table} (product_id, date)"
        )


# Provide a database session
def get_session():
    with Session(engine) as session:
        yield session
