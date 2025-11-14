# Expense Manager (Modern UI)

A beginner-friendly, single-file Python expense manager with a clean, modern UI using `customtkinter`. This project demonstrates how to build a simple desktop GUI app that stores data in a local SQLite database and visualizes spending with `matplotlib` — perfect for a concise YouTube tutorial or a hands-on coding session.

---

## Features

- Single-file app: all logic is in `Expense_Manager.py` for easy learning and quick edits.
- Add / Update / Delete expenses (Date, Category, Description, Amount).
- Keyword Search across categories and descriptions.
- Per-category budgets with warnings when limits are exceeded.
- Monthly summary report and category-wise bar chart using `matplotlib`.
- Uses SQLite (`Expenses.db`) so there's no external database setup.
- Modern look via `customtkinter` (configurable theme and color).

---

## Contents

- `Expense_Manager.py` — main application (UI, DB setup, and business logic).
- `Expenses.db` — created automatically on first run (SQLite database file).

---

## Quick Setup (Windows PowerShell)

1. Make sure you have Python 3.8+ installed.
2. Install dependencies:

```powershell
pip install customtkinter matplotlib
```

3. Run the app from the project folder:

```powershell
python "Expense_Manager.py"
```

The app will create `Expenses.db` automatically in the same folder when it first runs.

---

## How the App Works (High-Level)

- On startup the script creates two SQLite tables if they don't exist:
  - `Expenses(ID, DATE, CATEGORY, DESCRIPTION, AMOUNT)`
  - `Budgets(CATEGORY, BUDGET_LIMIT)`
- `add_expense()` handles validation and inserts a new expense record.
- `check_budget_warning()` checks budgets and shows a warning dialog if the spent amount for a category exceeds the configured limit.
- `load_records()` refreshes the treeview and supports optional keyword search.
- `show_expense_graph()` aggregates totals per category and plots a bar chart using `matplotlib`.

---

## Suggested Demo Flow for Video Viewers (no timestamps)

- Show how to install dependencies and run the script.
- Walk through the UI: adding an expense, editing it, deleting it.
- Demonstrate setting a budget for a category and show the warning when exceeded.
- Use the search feature and show how the list filters.
- Open the monthly report and the category bar chart to demonstrate visualization.
- Brief code walkthrough pointing to these functions: `add_expense`, `check_budget_warning`, `load_records`, and `show_expense_graph`.

---

## Customization Tips (quick wins)

- Theme & colors: change the appearance via `ctk.set_appearance_mode("Light"|"Dark"|"System")` and `ctk.set_default_color_theme("blue"|"dark-blue"|"green")` at the top of `Expense_Manager.py`.
- Currency symbol: the monthly report prints `₹` — edit that string in `show_monthly_report()` if you prefer another currency symbol.
- Validate dates: currently dates are accepted as text in `YYYY-MM-DD` format; for stricter validation, parse with `datetime.strptime()` when adding or updating records.
- Export data: add a CSV export feature by selecting from the `Expenses` table and writing rows with Python's `csv` module.

---

## Troubleshooting

- `ModuleNotFoundError: No module named 'customtkinter'` — run the `pip install` command above in the same Python environment you use to run the app.
- Graphs do not appear or the window closes immediately — try running from a standard terminal (not some restricted IDE consoles) and ensure `matplotlib` is installed.
- Permission errors creating `Expenses.db` — run the app from a directory where your user account has write permission.

---

## Contributing

You're welcome to fork and customize this project. Good first contributions for viewers:

- Add CSV export/import.
- Add monthly or category filters in the UI.
- Add data backup/restore functionality.
- Add per-account tracking (cash, card, bank) and multi-currency support.

If you'd like, I can add a `LICENSE` file (MIT recommended) and a short CONTRIBUTING guide.

---

## License

This project does not include a license file by default. Use `MIT` if you want to allow viewers to reuse and modify the code freely. I can add a `LICENSE` file for you if you want.

---

## Notes for the Creator / YouTube Host

- Keep the tutorial focused and short: show install, run, add/update/delete, budgets, and the graph.
- Use live coding for one feature change (e.g., change theme or the currency symbol) to demonstrate how viewers can customize the app quickly.
- Offer next steps for more advanced videos: CSV export, cloud sync, or packaging into an executable with `pyinstaller`.

---