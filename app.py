from flask import Flask, render_template, request, redirect, send_file
import csv
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)

# =====================================================
# DAILY CASH FUNCTIONS
# =====================================================
def get_total_cash(today):
    try:
        with open("data/balance.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["date"] == today:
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
                if row["date"] == today:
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
# HABIT FUNCTIONS
# =====================================================
def read_habits():
    habits = []
    try:
        with open("data/habits.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                habits.append(row)
    except FileNotFoundError:
        with open("data/habits.csv", "w", newline="") as file:
            writer = csv.DictWriter(
                file, fieldnames=["habit", "date", "completed", "streak"]
            )
            writer.writeheader()
    return habits


def write_habits(habits):
    with open("data/habits.csv", "w", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=["habit", "date", "completed", "streak"]
        )
        writer.writeheader()
        writer.writerows(habits)


# =====================================================
# DASHBOARD
# =====================================================
@app.route("/")
def dashboard():
    today = datetime.now().strftime("%Y-%m-%d")

    # ---------- EXPENSES ----------
    expenses = []
    total_today = 0
    category_summary = {}

    try:
        with open("data/expenses.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                expenses.append(row)
                if row["date"] == today:
                    amt = float(row["amount"])
                    total_today += amt
                    category_summary[row["category"]] = (
                        category_summary.get(row["category"], 0) + amt
                    )
    except FileNotFoundError:
        pass

    total_cash = get_total_cash(today)
    balance = total_cash - total_today

    # ---------- STUDY ----------
    today_study_hours = 0
    subject_summary = {}
    study_by_date = {}

    try:
        with open("data/study.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                hours = float(row["hours"])
                subject_summary[row["subject"]] = (
                    subject_summary.get(row["subject"], 0) + hours
                )
                if row["date"] == today:
                    today_study_hours += hours
                study_by_date[row["date"]] = (
                    study_by_date.get(row["date"], 0) + hours
                )
    except FileNotFoundError:
        pass

    best_study_day = max(study_by_date, key=study_by_date.get, default="N/A")

    # ---------- HABITS ----------
    habits = read_habits()
    longest_streak = max([int(h["streak"]) for h in habits], default=0)

    most_spent_category = (
        max(category_summary, key=category_summary.get)
        if category_summary
        else "N/A"
    )

    return render_template(
        "dashboard.html",
        total_today=total_today,
        total_cash=total_cash,
        balance=balance,
        today_study_hours=today_study_hours,
        best_study_day=best_study_day,
        most_spent_category=most_spent_category,
        expenses=expenses,
        habits=habits,
        longest_streak=longest_streak,
        subject_summary=subject_summary,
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
    date = datetime.now().strftime("%Y-%m-%d")
    amount = request.form["amount"]
    category = request.form["category"]
    note = request.form["note"]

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
# ADD STUDY
# =====================================================
@app.route("/add-study", methods=["POST"])
def add_study():
    date = datetime.now().strftime("%Y-%m-%d")
    subject = request.form["subject"]
    hours = request.form["hours"]
    level = request.form["level"]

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
# HABIT ROUTES
# =====================================================
@app.route("/add-habit", methods=["POST"])
def add_habit():
    habit_name = request.form["habit"]
    habits = read_habits()
    habits.append(
        {"habit": habit_name, "date": "", "completed": "False", "streak": "0"}
    )
    write_habits(habits)
    return redirect("/")


@app.route("/complete-habit/<habit_name>")
def complete_habit(habit_name):
    habits = read_habits()
    today = datetime.now().date()

    for h in habits:
        if h["habit"] == habit_name:
            if h["date"] == today.strftime("%Y-%m-%d"):
                return redirect("/")

            streak = int(h["streak"])
            if h["date"]:
                last_date = datetime.strptime(h["date"], "%Y-%m-%d").date()
                if last_date == today - timedelta(days=1):
                    streak += 1
                else:
                    streak = 1
            else:
                streak = 1

            h["date"] = today.strftime("%Y-%m-%d")
            h["completed"] = "True"
            h["streak"] = str(streak)

    write_habits(habits)
    return redirect("/")


# =====================================================
# PDF REPORT
# =====================================================
@app.route("/download-pdf")
def download_pdf():
    file_path = "TeenLife_Report.pdf"
    c = canvas.Canvas(file_path, pagesize=A4)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "TeenLife OS – Daily Report")

    y = 760
    c.setFont("Helvetica", 12)

    try:
        with open("data/expenses.csv", newline="") as file:
            reader = csv.DictReader(file)
            for i, e in enumerate(reader):
                if i == 10:
                    break
                c.drawString(
                    50, y, f"{e['date']} | {e['category']} | ₹{e['amount']}"
                )
                y -= 20
    except FileNotFoundError:
        c.drawString(50, y, "No expenses found")

    c.save()
    return send_file(file_path, as_attachment=True)


# =====================================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
