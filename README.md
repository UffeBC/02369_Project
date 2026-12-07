# Marias Bageri

Marias Bageri is a course project for Software Processes and Patterns (DTU 02369). The product is being developed for the bakery; the current codebase is an early full-stack foundation with a product list backed by a local database.

## Open the demo

[Open the bakery demo](https://uffebc.github.io/02369_Project/) once the first GitHub Pages deployment succeeds. It opens in read-only Demo mode with the simulated bakery records and runs without the Python backend.

To publish it, merge the workflow into the repository's default branch, then select **Settings → Pages → Source → GitHub Actions**. Run **Publish bakery demo** from the **Actions** tab. The deployment provides the clickable URL on the workflow run and in **Settings → Pages**.

To preview the same build locally, run `npm run build:demo` and then `npm run preview` in `frontend`.

## Current functionality

- The web app displays bakery products returned by the backend.
- The API can list, create, and delete products.
- Product records currently contain an ID and a name.
- SQLite tables are created automatically when the backend starts.
- A health endpoint is available for checking that the API is running.

The product-planning and waste-reduction workflows are not implemented in this starter version yet.

## Technology

- **Frontend:** React, TypeScript, and Vite
- **Backend:** Python, FastAPI, and SQLModel
- **Database:** SQLite

## Run on Windows

Install [Node.js](https://nodejs.org/) (including npm) and Python 3, then run `start_marias_bakery.bat` from the project root. The launcher creates a Python virtual environment, installs the dependencies, starts both servers, and opens the app and API documentation.

The launcher keeps the backend and frontend in separate terminal windows. Leave both running while using the app.

## Run manually

Open two terminals from the project root.

In the first terminal, set up and start the backend:

```bash
cd backend
python -m venv .venv
```

Activate the environment (`.venv\\Scripts\\activate` in Windows Command Prompt, `.venv\\Scripts\\Activate.ps1` in PowerShell, or `source .venv/bin/activate` on macOS/Linux), then run:

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

In the second terminal, start the frontend:

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. Vite forwards requests under `/api` to the backend at `http://127.0.0.1:8000`.

## API endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Returns API health status |
| `GET` | `/api/products` | Lists products |
| `GET` | `/api/products/{product_id}` | Returns one product, or `404` if it does not exist |
| `POST` | `/api/products` | Creates a product from `{"name": "...", "category_id": 1}` (category optional). Names are trimmed, at most 100 characters, and must be unique regardless of case. |
| `PATCH` | `/api/products/{product_id}` | Edits a product's `name` and/or `category_id`. Only the fields sent are changed, and the same name rules as creating apply. |
| `PATCH` | `/api/products/{product_id}/availability` | Enables or disables a product with `{"active": true}` or `{"active": false}`. Product history is preserved. |
| `PUT` | `/api/production/daily-log` | Saves a day's production and sales entries together |
| `GET` | `/api/statistics/weekdays` | Totals for production, recorded closing leftovers, and sell-out events by product and weekday |

Weekday statistics accept optional `product_id`, `start_date`, and `end_date` filters.
Dates are inclusive and use `YYYY-MM-DD`. Weekdays run from Monday (`1`) to Sunday (`7`)
in Copenhagen time. Each row represents a product and weekday with at least one record.
Missing production or closing totals are `null`. A confirmed zero stays `0`.
The day counts show how many dates contributed to each total, and disabled products keep their history.

Interactive API documentation is available at <http://127.0.0.1:8000/docs> while the backend is running.

The SQLite database file is `backend/bakery.db`, whichever folder the backend is started from. It is created automatically on startup, and older databases are upgraded to the current schema. See [docs/database-design.md](docs/database-design.md) for the data model and how to change it safely.
