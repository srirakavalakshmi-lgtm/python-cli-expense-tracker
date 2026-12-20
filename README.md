# python-cli-expense-tracker
Menu-driven Python CLI Expense Tracker with CSV persistence, preset Food &amp; Travel menus, input validation, and date/month filtering.
# Python CLI Expense Tracker

A menu-driven command-line expense tracker built in Python with CSV persistence, preset category menus (`Food` and `Travel`), automatic `unit_price * quantity` calculations, input validation, and date/month filtering. Developed and tested in **Pydroid 3** on mobile.

## Features

- **Guided Category-Wise Entry**: Collects expenses sequentially for **Food** (`Dosa`, `Idly`, `Tea`) and **Travel** (`Auto`, `Bus`), supporting selection by item number or name, custom items, and optional unit-price overrides.
- **Automated Calculations**: Computes total amounts using `unit_price * quantity` and defaults to the current date (`YYYY-MM-DD`) when skipped.
- **Input Validation**: Uses `try/except` blocks for numeric fields, rejects non-positive quantities/negative amounts, and blocks digits-only category overrides.
- **Tabular Reporting**: Displays formatted tables for all records, overall totals, category-wise breakdowns, and filtered subtotals.
- **Category & Date/Month Filtering**: Filter records by category name or query by exact date (`YYYY-MM-DD`) or month (`YYYY-MM`).
- **Record Deletion & CSV Persistence**: Delete entries by index and automatically persist changes to `expenses.csv` via `csv.DictWriter` and `csv.DictReader`.

## CSV Format (`expenses.csv`)

Records are stored with the following header and ISO-8601 dates:

```csv
date,item,category,quantity,amount
2026-12-18,dosa,food,1,10.0
2026-12-18,auto,travel,1,40.0
