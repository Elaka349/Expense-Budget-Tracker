from flask import Blueprint, jsonify, session
from app import db


dashboard = Blueprint("dashboard", __name__)


@dashboard.route("/dashboard/summary", methods=["GET"])
def dashboard_summary():

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    user_id = session["user_id"]

    result = db.session.execute(
        db.text("""
            SELECT
                COALESCE(
                    SUM(
                        CASE
                            WHEN c.type = 'income'
                            THEN t.amount
                            ELSE 0
                        END
                    ),
                    0
                ) AS total_income,

                COALESCE(
                    SUM(
                        CASE
                            WHEN c.type = 'expense'
                            THEN t.amount
                            ELSE 0
                        END
                    ),
                    0
                ) AS total_expense

            FROM transactions t

            JOIN categories c
                ON t.category_id = c.id

            WHERE t.user_id = :user_id
        """),
        {
            "user_id": user_id
        }
    ).mappings().first()

    total_income = float(result["total_income"] or 0)
    total_expense = float(result["total_expense"] or 0)

    balance = total_income - total_expense

    savings_rate = 0

    if total_income > 0:
        savings_rate = (balance / total_income) * 100

    return jsonify({
        "total_income": round(total_income, 2),
        "total_expense": round(total_expense, 2),
        "balance": round(balance, 2),
        "savings_rate": round(savings_rate, 2)
    })