from flask import Blueprint, jsonify, session
from app import db


analytics = Blueprint("analytics", __name__)


@analytics.route("/analytics/expenses-by-category", methods=["GET"])
def expenses_by_category():

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    result = db.session.execute(
        db.text("""
            SELECT
                c.name AS category,
                COALESCE(SUM(t.amount), 0) AS total
            FROM transactions t
            JOIN categories c
                ON t.category_id = c.id
            WHERE t.user_id = :user_id
              AND c.type = 'expense'
            GROUP BY c.id, c.name
            ORDER BY total DESC
        """),
        {
            "user_id": session["user_id"]
        }
    )

    rows = result.mappings().all()

    return jsonify([
        {
            "category": row["category"],
            "total": float(row["total"])
        }
        for row in rows
    ])