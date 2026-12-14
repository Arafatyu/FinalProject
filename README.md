# Final Project

Develop an Advanced Feature and Finalize the Application

**Docker Hub:** https://hub.docker.com/r/ayusifu/FinalProject

## New Feature: Usage Statistics (Report/History)

For the advanced feature I added a **Report/History** feature that gives each user a summary of their calculation history. It requires no database schema changes, so there are no new Alembic migrations to run.

**What it does**

- Adds an authenticated endpoint, `GET /calculations/stats`, that returns statistics for the logged-in user only:
  - total number of calculations
  - number of calculations per operation type
  - average number of operands
  - average, minimum and maximum result
  - most-used operation
- Adds a **Usage Statistics** card to the dashboard that refreshes automatically after every add, edit or delete.
- Returns zeroed values for new users and `401` for unauthenticated requests. Statistics are isolated per user.

**Where it lives**

| Layer | File |
|---|---|
| Statistics logic | `app/reports.py` |
| Response schema | `app/schemas/stats.py` |
| Route | `app/main.py` (`GET /calculations/stats`) |
| UI | `templates/dashboard.html` |
| Unit tests | `tests/unit/test_reports.py` |
| Integration tests | `tests/integration/test_stats.py` |
| E2E tests | `tests/e2e/test_stats_ui.py` |

**Example response**

```json
{
  "total_calculations": 3,
  "calculations_by_type": {"addition": 2, "multiplication": 1},
  "average_operands": 2.3333,
  "average_result": 23.0,
  "min_result": 3,
  "max_result": 60,
  "most_used_type": "addition"
}
```

## Installation Instructions

```bash
git clone git@github.com:Arafatyu/FinalProject.git
cd FinalProject
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install
```

## Running the Application

```bash
docker compose up --build
```

Then open http://localhost:8000/

## Run Tests

```bash
playwright install chromium      # one-time browser download

pytest tests/unit -v --no-cov                    # unit tests
pytest tests/integration -v --no-cov             # integration tests
pytest tests/e2e/test_bread_ui.py -v --no-cov    # Playwright BREAD E2E tests
pytest tests/e2e/test_stats_ui.py -v --no-cov    # Playwright statistics E2E tests
pytest                                           # everything, with coverage
```

## Database Migrations

The usage statistics feature reads existing data and changes no tables, so no Alembic migration is required.