from flask import Flask, render_template, request, redirect
import csv
from datetime import datetime

app = Flask(__name__)

# ---------------- DAILY CASH FUNCTIONS ----------------
def get_total_cash(today):
    """Get cash available for today. Returns 0 if no entry."""
    try:
        with open("data/balance.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if "date" in row and row["date"] == today:
                    return float(row["total_cash"])
    except FileNotFoundError:
        pass
    return 0  # default if file missing or no entry for today

def update_total_cash(today, amount):
    """Update cash for today; create new entry if not exists."""
    rows = []
    found = False
    try:
        with open("data/balance.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if "date" in row and row["date"] == today:
                    row["total_cash"] = str(amount)
                    found = True
                rows.append(row)
    except FileNotFoundError:
        pass

    if not found:
        rows.append({"date": today, "total_cash": str(amount)})

    with open("data/balance.csv", "w", newline="") as file:
        fieldnames = ["date", "total_cash"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

# ---------------- ROUTES ----------------
@app.route("/")
def dashboard():
    expenses = []
    total_today = 0
    today = datetime.now().strftime("%Y-%m-%d")

    # Read expenses
    try:
        with open("data/expenses.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                expenses.append(row)
                if row.get("date") == today:
                    total_today += float(row["amount"])
    except FileNotFoundError:
        pass

    # Get today's cash and balance
    total_cash = get_total_cash(today)
    balance = total_cash - total_today

    return render_template(
        "dashboard.html",
        expenses=expenses,
        total_today=total_today,
        total_cash=total_cash,
        balance=balance
    )

@app.route("/set-cash", methods=["POST"])
def set_cash():
    cash = float(request.form["cash"])
    today = datetime.now().strftime("%Y-%m-%d")
    update_total_cash(today, cash)
    return redirect("/")

@app.route("/add-expense", methods=["POST"])
def add_expense():
    amount = request.form["amount"]
    category = request.form["category"]
    note = request.form["note"]
    date = datetime.now().strftime("%Y-%m-%d")

    # Add header if file doesn't exist
    try:
        with open("data/expenses.csv", "r") as f:
            pass
    except FileNotFoundError:
        with open("data/expenses.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["date", "amount", "category", "note"])

    # Append expense
    with open("data/expenses.csv", "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([date, amount, category, note])

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
