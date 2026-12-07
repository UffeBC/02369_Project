# Database design

The database stores the bakery's product catalogue and what happens to each product every day: how much was baked, sold and left over at closing, and when it sold out. It is a single SQLite file (`backend/bakery.db`), defined by the SQLModel classes in `backend/app/models.py`.

## Diagram

```
category (id, name UNIQUE, leftover_target_percent)
   ▲ category_id
product (id, name, category_id, active)
   ▲ product_id ─────────┬────────────────────┬───────────────────┐
productionrecord      dailysales           leftover            selloutrecord
id, date, quantity    PK(product_id, date) id, date, quantity  id, sold_out_at
```

## Tables

| Table | One row means | Written by |
| --- | --- | --- |
| `category` | A product group, with an optional leftover target in % | `/api/categories` |
| `product` | A product. Disabled products (`active = false`) keep their history | `/api/products` |
| `productionrecord` | How many of a product were baked on a date | `/api/production` |
| `dailysales` | How many of a product were sold on a date | `/api/sales`, `/api/production/daily-log` |
| `leftover` | How many of a product were left at closing on a date | `/api/leftovers` |
| `selloutrecord` | The moment a product sold out | `/api/sellouts` |
| `productionrecord_duplicates`, `leftover_duplicates` | A duplicate daily row that was moved out of the main table during an upgrade, with `moved_at`. Only created if duplicates were found. | `initialize_database` (see "Duplicates in older databases") |

## Decisions

| # | Question | Decision | Status |
| --- | --- | --- | --- |
| D1 | Should the database enforce foreign keys? | Yes. Turn on `PRAGMA foreign_keys` for every connection. | Agreed |
| D2 | One row per product per day for production and leftovers? | Yes. Add a unique constraint on `(product_id, date)`, as `dailysales` already has. | Agreed |
| D3 | Separate daily tables, or one combined table? | Keep them separate. They are entered at different times by different people. | Agreed |
| D4 | What happens when a category that still has products is deleted? | Block the delete with HTTP 409. | Agreed |
| D5 | Is leftover the same as produced minus sold? | No. Leftover is stored separately, because items can be reused or donated. | Agreed |
| D6 | Which timezone defines "a day"? | Europe/Copenhagen, as the statistics already use. | Agreed |

## How the rules are enforced

| Decision | Where |
| --- | --- |
| D1 Foreign keys | `enable_foreign_keys` in `backend/app/database.py` switches them on for every connection. |
| D2 One row per day | Unique indexes on `(product_id, date)` in `backend/app/models.py`. `enforce_one_row_per_day` in `database.py` adds them to older databases. See "Duplicates in older databases" below. |
| D4 Category delete | `delete_category` in `backend/app/routers/categories.py` returns 409 while products use the category. |
| D6 Copenhagen days | `backend/app/bakery_time.py`, used by sell-outs and statistics. |

The tests in `backend/tests/test_database.py`, `test_categories.py` and `test_sellouts.py` check each rule.

### Duplicates in older databases

Databases created before D2 can hold more than one production or leftover row for the same product and day. The first backend start after the upgrade:

1. keeps the **earliest** row for each product and day, which is the one the API edited and the statistics counted;
2. **moves** the other rows to a backup table, `productionrecord_duplicates` or `leftover_duplicates`, with the time they were moved (`moved_at`). Nothing is deleted;
3. logs a warning in the backend window saying how many rows were moved.

The frontend showed the **latest** row for such days, so a number on screen can change after the upgrade. If it looks wrong, find the other value in the backup table and correct the day in the Daily log. The backup tables are only created when duplicates exist.

## Changing the schema safely

`SQLModel.metadata.create_all` creates missing tables but never changes existing ones. Everyone keeps their own `bakery.db`, so every schema change needs an upgrade step. Otherwise older databases fail with errors such as `no such column`.

`initialize_database()` in `backend/app/database.py` runs on every backend start and upgrades older databases. To change the schema:

1. **Change the model** in `models.py`. New databases get the change from `create_all`.
2. **Add an upgrade step** to `initialize_database()` for existing databases:
   - New column: check the existing columns, then `ALTER TABLE ... ADD COLUMN`. Give it a default so existing rows stay valid.
   - New unique rule: move rows that break it to a backup table, then `CREATE UNIQUE INDEX IF NOT EXISTS`. Never delete data outright.
   - Renaming or removing a column, or changing its type: SQLite's `ALTER TABLE` cannot do this. Discuss it with the team first, because the table must be rebuilt.
3. **Make the step safe to repeat.** It runs on every start, so it must do nothing when the database is already up to date.
4. **Test the upgrade**, not only the new schema: create an old-style database in a test, run `initialize_database()` twice, and check that the data survived. `test_upgrade_moves_old_duplicates_to_backup_and_adds_constraint` is an example.

If upgrade steps become frequent or need table rebuilds, switch to a migration tool such as Alembic.

The database file is always `backend/bakery.db`, whichever folder the backend starts from. Set the `DATABASE_URL` environment variable to use another database.
