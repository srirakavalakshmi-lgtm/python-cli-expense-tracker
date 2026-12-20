import csv
import datetime
import os

FILE_NAME = "expenses.csv"

MENU = {
    "food": {
        "dosa": 10.0,
        "idly": 15.0,
        "tea": 12.0,
    },
    "travel": {
        "auto": 40.0,
        "bus": 20.0,
    },
}


def get_valid_date(prompt_label="Date"):
    today_str = datetime.date.today().isoformat()
    while True:
        raw_date = input(f"{prompt_label} (YYYY-MM-DD, Enter for {today_str}): ").strip()
        if not raw_date:
            return today_str
        try:
            parsed = datetime.date.fromisoformat(raw_date)
            return parsed.isoformat()
        except ValueError:
            print("Invalid date format! Use YYYY-MM-DD (e.g., 2026-12-18).")


def load_expenses():
    loaded = []
    if not os.path.exists(FILE_NAME):
        return loaded

    today_str = datetime.date.today().isoformat()
    with open(FILE_NAME, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                raw_date = (row.get("date") or "").strip()
                if raw_date:
                    valid_date = datetime.date.fromisoformat(raw_date).isoformat()
                else:
                    valid_date = today_str

                loaded.append({
                    "date": valid_date,
                    "item": row["item"].strip(),
                    "category": row["category"].strip(),
                    "quantity": int(row.get("quantity", 1)),
                    "amount": float(row["amount"]),
                })
            except (KeyError, ValueError, TypeError):
                continue
    return loaded


def save_expenses(expenses):
    with open(FILE_NAME, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=["date", "item", "category", "quantity", "amount"]
        )
        writer.writeheader()
        writer.writerows(expenses)


def print_category_items(category):
    items = list(MENU.get(category, {}).keys())
    print(f"\n--- {category.title()} Items ---")
    if not items:
        print("No preset items.")
        return
    for i, name in enumerate(items, start=1):
        print(f"{i}. {name.title()}")


def resolve_item(category, raw_input):
    cat_menu = MENU.get(category, {})
    items = list(cat_menu.keys())
    cleaned = raw_input.strip().lower()

    if cleaned.isdigit():
        idx = int(cleaned) - 1
        if 0 <= idx < len(items):
            name = items[idx]
            return name, cat_menu[name]
        return cleaned, None

    if cleaned in cat_menu:
        return cleaned, cat_menu[cleaned]

    return cleaned, None


def collect_for_category(category, expenses):
    print(f"\n=== {category.upper()} SECTION ===")
    while True:
        print_category_items(category)
        raw_item = input(
            f"\nEnter {category} item number/name (or Enter to skip/move next): "
        ).strip()

        if not raw_item:
            break

        item_name, preset_price = resolve_item(category, raw_item)

        # Amount
        if preset_price is not None:
            unit_price = preset_price
            print(f"Amount (per item): ₹{unit_price:.2f}")
            override = input("Press Enter to keep amount, or type new amount: ").strip()
            if override:
                try:
                    unit_price = float(override)
                    if unit_price < 0:
                        print("Amount cannot be negative. Keeping preset amount.")
                        unit_price = preset_price
                except ValueError:
                    print("Invalid amount! Keeping preset amount.")
                    unit_price = preset_price
        else:
            while True:
                try:
                    unit_price = float(input("Enter amount: ").strip())
                    if unit_price < 0:
                        print("Amount cannot be negative.")
                        continue
                    break
                except ValueError:
                    print("Invalid amount! Please enter a number.")

        # Quantity
        while True:
            try:
                qty = int(input("Enter quantity: ").strip())
                if qty <= 0:
                    print("Quantity must be greater than 0.")
                    continue
                break
            except ValueError:
                print("Invalid quantity! Please enter a whole number.")

        # Category (numbers-only reject pannum)
        while True:
            cat_override = input(
                f"Category (Enter for '{category.title()}'): "
            ).strip().lower()
            if not cat_override:
                final_category = category
                break
            if cat_override.isdigit():
                print("Category name cannot be a number. Press Enter for default or type a name.")
                continue
            final_category = cat_override
            break

        # Date
        entry_date = get_valid_date("Date")

        total_amount = unit_price * qty
        expenses.append({
            "date": entry_date,
            "item": item_name,
            "category": final_category,
            "quantity": qty,
            "amount": total_amount,
        })
        print(
            f"Added: {entry_date} | {item_name.title()} | Qty: {qty} | "
            f"Category: {final_category.title()} | Total: ₹{total_amount:.2f}"
        )

        more = input(f"Add another {category} item? (y/n): ").strip().lower()
        if more != "y":
            break


def print_expenses(expenses):
    print(f"\n{'No.':<4} {'Date':<10} {'Item':<14} {'Qty':>3} {'Category':<11} {'Amount':>10}")
    print("-" * 58)
    for idx, exp in enumerate(expenses, start=1):
        exp_date = exp.get("date", "")
        item = exp["item"].strip().title()
        qty = exp.get("quantity", 1)
        category = exp["category"].strip().title() or "Uncategorized"
        amount = f"₹{exp['amount']:.2f}"
        print(f"{idx:<4} {exp_date:<10} {item:<14} {qty:>3} {category:<11} {amount:>10}")


expenses = load_expenses()

while True:
    print("\n--- Expense Tracker ---")
    print("1. Add Expenses (Food then Travel)")
    print("2. View Items List (Food & Travel)")
    print("3. View All Expenses")
    print("4. Total & Category Summary")
    print("5. Filter by Category")
    print("6. Filter by Date / Month")
    print("7. Delete Expense")
    print("8. Exit")

    choice = input("Enter choice (1-8): ").strip()

    if choice == "1":
        collect_for_category("food", expenses)
        collect_for_category("travel", expenses)
        save_expenses(expenses)
        print(f"Saved to {FILE_NAME}!")

    elif choice == "2":
        print_category_items("food")
        print_category_items("travel")

    elif choice == "3":
        if not expenses:
            print("No expenses recorded yet.")
        else:
            print_expenses(expenses)

    elif choice == "4":
        if not expenses:
            print("No expenses recorded yet.")
        else:
            total = 0.0
            by_category = {}

            for exp in expenses:
                amt = exp["amount"]
                cat = exp["category"].strip().title() or "Uncategorized"
                total += amt
                by_category[cat] = by_category.get(cat, 0.0) + amt

            print(f"\nTotal Expense: ₹{total:.2f}")
            print(f"Categories ({len(by_category)}): {', '.join(by_category.keys())}")
            print("--- By Category ---")
            for cat, cat_total in by_category.items():
                print(f"- {cat}: ₹{cat_total:.2f}")

    elif choice == "5":
        if not expenses:
            print("No expenses recorded yet.")
        else:
            available_cats = sorted({
                exp["category"].strip().title() or "Uncategorized"
                for exp in expenses
            })
            print("Available categories:", ", ".join(available_cats))
            target = input("Enter category to filter: ").strip().lower()
            matches = [
                exp for exp in expenses
                if exp["category"].strip().lower() == target
            ]
            if not matches:
                print(f"No expenses found for category '{target}'.")
            else:
                print(f"\n--- Expenses in '{target.title()}' ---")
                print_expenses(matches)
                subtotal = sum(exp["amount"] for exp in matches)
                print(f"Subtotal: ₹{subtotal:.2f}")

    elif choice == "6":
        if not expenses:
            print("No expenses recorded yet.")
        else:
            available_months = sorted({
                exp.get("date", "")[:7]
                for exp in expenses
                if exp.get("date")
            })
            if available_months:
                print("Available months:", ", ".join(available_months))

            query = input("Enter date (YYYY-MM-DD) or month (YYYY-MM): ").strip()
            matches = [
                exp for exp in expenses
                if exp.get("date", "") == query or exp.get("date", "").startswith(query)
            ]
            if not matches:
                print(f"No expenses found for '{query}'.")
            else:
                print(f"\n--- Expenses for '{query}' ---")
                print_expenses(matches)
                subtotal = sum(exp["amount"] for exp in matches)
                print(f"Subtotal: ₹{subtotal:.2f}")

    elif choice == "7":
        if not expenses:
            print("No expenses to delete.")
        else:
            print_expenses(expenses)
            try:
                num = int(input("Enter expense number to delete: ").strip())
                if 1 <= num <= len(expenses):
                    removed = expenses.pop(num - 1)
                    save_expenses(expenses)
                    print(f"Deleted: {removed['item'].title()} (₹{removed['amount']:.2f})")
                else:
                    print("Invalid number.")
            except ValueError:
                print("Please enter a valid number.")

    elif choice == "8":
        save_expenses(expenses)
        print("Saved. Exiting... Bye!")
        break
    else:
        print("Invalid choice. Please enter 1 to 8.")
