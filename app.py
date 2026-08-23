from flask import Flask, render_template, request, redirect, send_file
import sqlite3
import matplotlib.pyplot as plt
import csv
app = Flask(__name__)

# Create Database
def create_database():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            amount REAL,
            category TEXT,
            date TEXT
        )
    """)

    conn.commit()
    conn.close()

create_database()


@app.route("/")
def home():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM expenses")
    total_expenses = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(amount) FROM expenses")
    total_amount = cursor.fetchone()[0]

    if total_amount is None:
        total_amount = 0

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        GROUP BY category
    """)
    category_summary = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        total_expenses=total_expenses,
        total_amount=total_amount,
        category_summary=category_summary
    )


@app.route("/add", methods=["GET", "POST"])
def add_expense():

    if request.method == "POST":

        name = request.form["name"]
        amount = request.form["amount"]
        category = request.form["category"]
        date = request.form["date"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO expenses (name, amount, category, date) VALUES (?, ?, ?, ?)",
            (name, amount, category, date)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("add_expense.html")


@app.route("/view")
def view_expenses():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses")
    expenses = cursor.fetchall()

    conn.close()

    return render_template("view_expenses.html", expenses=expenses)


@app.route("/delete/<int:id>")
def delete_expense(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM expenses WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    return redirect("/view")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_expense(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        amount = request.form["amount"]
        category = request.form["category"]
        date = request.form["date"]

        cursor.execute("""
            UPDATE expenses
            SET name = ?, amount = ?, category = ?, date = ?
            WHERE id = ?
        """, (name, amount, category, date, id))

        conn.commit()
        conn.close()

        return redirect("/view")

    cursor.execute("SELECT * FROM expenses WHERE id = ?", (id,))
    expense = cursor.fetchone()

    conn.close()

    return render_template("edit_expense.html", expense=expense)
@app.route("/search", methods=["GET", "POST"])
def search():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":

        keyword = request.form["keyword"]

        cursor.execute(
            "SELECT * FROM expenses WHERE name LIKE ? OR category LIKE ?",
            ('%' + keyword + '%', '%' + keyword + '%')
        )

        expenses = cursor.fetchall()

        conn.close()

        return render_template("view_expenses.html", expenses=expenses)

    conn.close()

    return redirect("/view")
@app.route("/chart")
def chart():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        GROUP BY category
    """)

    data = cursor.fetchall()
    conn.close()

    categories = [row[0] for row in data]
    amounts = [row[1] for row in data]

    import matplotlib.pyplot as plt

    plt.figure(figsize=(6,4))
    plt.bar(categories, amounts)
    plt.title("Expense by Category")
    plt.xlabel("Category")
    plt.ylabel("Amount")

    plt.savefig("static/chart.png")
    plt.close()

    return render_template("chart.html")
@app.route("/export")
def export():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses")
    expenses = cursor.fetchall()

    conn.close()

    with open("expenses.csv", "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(["ID", "Name", "Amount", "Category", "Date"])

        writer.writerows(expenses)

    return send_file("expenses.csv", as_attachment=True)
if __name__ == "__main__":
    app.run(debug=True)