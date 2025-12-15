from flask import Flask, render_template, request, redirect
import csv
from datetime import datetime

app = Flask(__name__)

# =====================================================
# DAILY CASH FUNCTIONS
# =====================================================
def get_total_cash(today):
    try:
        with open("data/balance.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row.get("date") == today:
                    return float(row["total_cash"])
    except FileNotFoundError:
        pass
    return 0

def update_total_cash(today, amount):
    rows = []
    found = False

    try:
        with open("data/balance.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row.get("date") == today:
                    row["total_cash"] = str(amount)
                    found = True
                rows.append(row)
    except FileNotFoundError:
        pass

    if not found:
        rows.append({"date": today, "total_cash": str(amount)})

    with open("data/balance.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["date", "total_cash"])
        writer.writeheader()
        writer.writerows(rows)

# =====================================================
# DASHBOARD
# =====================================================
@app.route("/")
def dashboard():
    today = datetime.now().strftime("%Y-%m-%d")

    # ---------- EXPENSES ----------
    expenses = []
    total_today = 0

    try:
        with open("data/expenses.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                expenses.append(row)
                if row.get("date") == today:
                    total_today += float(row["amount"])
    except FileNotFoundError:
        pass

    total_cash = get_total_cash(today)
    balance = total_cash - total_today

    # ---------- STUDY ----------
    today_study_hours = 0
    subject_summary = {}

    try:
        with open("data/study.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                hours = float(row["hours"])

                if row["date"] == today:
                    today_study_hours += hours

                subject = row["subject"]
                subject_summary[subject] = subject_summary.get(subject, 0) + hours
    except FileNotFoundError:
        pass

    return render_template(
        "dashboard.html",
        total_today=total_today,
        total_cash=total_cash,
        balance=balance,
        today_study_hours=today_study_hours,
        subject_summary=subject_summary,
        expenses=expenses
    )

# =====================================================
# CASH ENTRY
# =====================================================
@app.route("/set-cash", methods=["POST"])
def set_cash():
    cash = float(request.form["cash"])
    today = datetime.now().strftime("%Y-%m-%d")
    update_total_cash(today, cash)
    return redirect("/")

# =====================================================
# ADD EXPENSE
# =====================================================
@app.route("/add-expense", methods=["POST"])
def add_expense():
    amount = request.form["amount"]
    category = request.form["category"]
    note = request.form["note"]
    date = datetime.now().strftime("%Y-%m-%d")

    # Ensure expenses.csv exists
    try:
        with open("data/expenses.csv", "r"):
            pass
    except FileNotFoundError:
        with open("data/expenses.csv", "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["date", "amount", "category", "note"])

    with open("data/expenses.csv", "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([date, amount, category, note])

    return redirect("/")

# =====================================================
# ADD STUDY LOG (DAY 2)
# =====================================================
@app.route("/add-study", methods=["POST"])
def add_study():
    subject = request.form["subject"]
    hours = request.form["hours"]
    level = request.form["level"]
    date = datetime.now().strftime("%Y-%m-%d")

    # Ensure study.csv exists
    try:
        with open("data/study.csv", "r"):
            pass
    except FileNotFoundError:
        with open("data/study.csv", "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["date", "subject", "hours", "level"])

    with open("data/study.csv", "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([date, subject, hours, level])

    return redirect("/")

# =====================================================
if __name__ == "__main__":
    app.run(debug=True)
