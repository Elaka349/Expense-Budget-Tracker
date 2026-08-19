from flask import Blueprint, jsonify, session
from app import db


monthly_analytics = Blueprint(
    "monthly_analytics",
    __name__
)


@monthly_analytics.route(
    "/analytics/monthly",
    methods=["GET"]
)
def monthly_summary():

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    result = db.session.execute(
        db.text("""
            SELECT
                DATE_FORMAT(
                    t.transaction_date,
                    '%Y-%m'
                ) AS month,

                SUM(
                    CASE
                        WHEN c.type = 'income'
                        THEN t.amount
                        ELSE 0
                    END
                ) AS income,

                SUM(
                    CASE
                        WHEN c.type = 'expense'
                        THEN t.amount
                        ELSE 0
                    END
                ) AS expense

            FROM transactions t

            JOIN categories c
                ON t.category_id = c.id

            WHERE t.user_id = :user_id

            GROUP BY
                DATE_FORMAT(
                    t.transaction_date,
                    '%Y-%m'
                )

            ORDER BY month
        """),
        {
            "user_id": session["user_id"]
        }
    )

    rows = result.mappings().all()

    return jsonify([
        {
            "month": row["month"],
            "income": float(row["income"] or 0),
            "expense": float(row["expense"] or 0)
        }
        for row in rows
    ])