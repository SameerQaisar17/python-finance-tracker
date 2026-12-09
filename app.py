import os
import secrets
import sqlite3
from datetime import date, datetime

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)

from database import get_connection, create_tables

app = Flask(__name__)
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY", secrets.token_hex(32)
)

CATEGORIES = [
    "Food", "Shopping", "Transport",
    "Entertainment", "Bills", "Health",
    "Education", "Salary", "Freelance", "Other"
]


def current_month():
    return date.today().strftime("%Y-%m")


def get_monthly_data(month):
    conn = get_connection()

    totals = conn.execute("""
        SELECT
            COALESCE(SUM(CASE
                WHEN transaction_type = 'income'
                THEN amount ELSE 0 END), 0) AS income,
            COALESCE(SUM(CASE
                WHEN transaction_type = 'expense'
                THEN amount ELSE 0 END), 0) AS expenses
        FROM transactions
        WHERE substr(transaction_date, 1, 7) = ?
    """, (month,)).fetchone()

    budget = conn.execute(
        "SELECT amount FROM budgets WHERE month = ?",
        (month,)
    ).fetchone()

    conn.close()

    income = totals["income"]
    expenses = totals["expenses"]
    budget_amount = budget["amount"] if budget else 0

    return {
        "income": income,
        "expenses": expenses,
        "balance": income - expenses,
        "budget": budget_amount,
        "remaining_budget": budget_amount - expenses
    }


@app.route("/")
def index():
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
def dashboard():
    month = current_month()
    data = get_monthly_data(month)

    conn = get_connection()

    transactions = conn.execute("""
        SELECT * FROM transactions
        WHERE substr(transaction_date, 1, 7) = ?
        ORDER BY transaction_date DESC, id DESC
        LIMIT 5
    """, (month,)).fetchall()

    category_data = conn.execute("""
        SELECT category, SUM(amount) AS total
        FROM transactions
        WHERE transaction_type = 'expense'
        AND substr(transaction_date, 1, 7) = ?
        GROUP BY category
        ORDER BY total DESC
    """, (month,)).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        data=data,
        transactions=transactions,
        category_data=category_data,
        month=month,
        categories=CATEGORIES
    )


@app.route("/add", methods=["POST"])
def add_transaction():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "")
    transaction_type = request.form.get("transaction_type", "")
    transaction_date = request.form.get("transaction_date", "")
    amount_text = request.form.get("amount", "")

    try:
        amount = float(amount_text)
        parsed_date = datetime.strptime(
            transaction_date, "%Y-%m-%d"
        ).date()

        if amount <= 0 or amount > 1000000000:
            raise ValueError

        if not title or len(title) > 100:
            raise ValueError

        if category not in CATEGORIES:
            raise ValueError

        if transaction_type not in ("income", "expense"):
            raise ValueError

    except (ValueError, TypeError):
        flash("Please enter valid transaction details.", "error")
        return redirect(url_for("dashboard"))

    conn = get_connection()

    conn.execute("""
        INSERT INTO transactions
        (title, amount, category, transaction_type, transaction_date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        title,
        amount,
        category,
        transaction_type,
        parsed_date.isoformat()
    ))

    conn.commit()
    conn.close()

    flash("Transaction added successfully!", "success")
    return redirect(url_for("dashboard"))


@app.route("/transactions")
def transactions():
    conn = get_connection()

    all_transactions = conn.execute("""
        SELECT * FROM transactions
        ORDER BY transaction_date DESC, id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "transactions.html",
        transactions=all_transactions
    )


@app.route("/edit/<int:transaction_id>", methods=["GET", "POST"])
def edit_transaction(transaction_id):
    conn = get_connection()

    transaction = conn.execute(
        "SELECT * FROM transactions WHERE id = ?",
        (transaction_id,)
    ).fetchone()

    if not transaction:
        conn.close()
        flash("Transaction not found.", "error")
        return redirect(url_for("transactions"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "")
        transaction_type = request.form.get("transaction_type", "")
        transaction_date = request.form.get("transaction_date", "")

        try:
            amount = float(request.form.get("amount", ""))
            parsed_date = datetime.strptime(
                transaction_date, "%Y-%m-%d"
            ).date()

            if amount <= 0 or amount > 1000000000:
                raise ValueError

            if not title or len(title) > 100:
                raise ValueError

            if category not in CATEGORIES:
                raise ValueError

            if transaction_type not in ("income", "expense"):
                raise ValueError

        except (ValueError, TypeError):
            conn.close()
            flash("Invalid transaction details.", "error")
            return redirect(
                url_for("edit_transaction", transaction_id=transaction_id)
            )

        conn.execute("""
            UPDATE transactions
            SET title = ?, amount = ?, category = ?,
                transaction_type = ?, transaction_date = ?
            WHERE id = ?
        """, (
            title, amount, category,
            transaction_type, parsed_date.isoformat(),
            transaction_id
        ))

        conn.commit()
        conn.close()

        flash("Transaction updated successfully!", "success")
        return redirect(url_for("transactions"))

    conn.close()

    return render_template(
        "index.html",
        edit_mode=True,
        transaction=transaction,
        categories=CATEGORIES
    )


@app.route("/delete/<int:transaction_id>", methods=["POST"])
def delete_transaction(transaction_id):
    conn = get_connection()

    conn.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()

    flash("Transaction deleted successfully!", "success")
    return redirect(url_for("transactions"))


@app.route("/budget", methods=["POST"])
def set_budget():
    try:
        amount = float(request.form.get("budget", ""))

        if amount <= 0 or amount > 1000000000:
            raise ValueError

    except (ValueError, TypeError):
        flash("Please enter a valid budget.", "error")
        return redirect(url_for("dashboard"))

    month = current_month()

    conn = get_connection()

    conn.execute("""
        INSERT INTO budgets (month, amount)
        VALUES (?, ?)
        ON CONFLICT(month)
        DO UPDATE SET amount = excluded.amount
    """, (month, amount))

    conn.commit()
    conn.close()

    flash("Monthly budget updated!", "success")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    create_tables()
    app.run(debug=True)