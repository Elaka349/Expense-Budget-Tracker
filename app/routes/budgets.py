from flask import Blueprint, request, jsonify, session
from app import db


budgets = Blueprint("budgets", __name__)


@budgets.route("/budgets", methods=["GET"])
def get_budgets():

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    user_id = session["user_id"]

    result = db.session.execute(
        db.text("""
            SELECT
                b.id,
                b.category_id,
                c.name AS category,
                b.monthly_limit,
                b.month,

                COALESCE(
                    (
                        SELECT SUM(t.amount)
                        FROM transactions t
                        WHERE t.user_id = b.user_id
                          AND t.category_id = b.category_id
                          AND DATE_FORMAT(
                              t.transaction_date,
                              '%Y-%m'
                          ) = b.month
                    ),
                    0
                ) AS spent

            FROM budgets b

            JOIN categories c
                ON b.category_id = c.id

            WHERE b.user_id = :user_id

            ORDER BY b.month DESC, c.name
        """),
        {
            "user_id": user_id
        }
    )

    rows = result.mappings().all()

    return jsonify([
        {
            "id": row["id"],
            "category_id": row["category_id"],
            "category": row["category"],
            "monthly_limit": float(row["monthly_limit"]),
            "month": row["month"],
            "spent": float(row["spent"])
        }
        for row in rows
    ])


@budgets.route("/budgets", methods=["POST"])
def create_budget():

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    data = request.get_json() or {}

    category_id = data.get("category_id")
    monthly_limit = data.get("monthly_limit")
    month = data.get("month")

    if not category_id or monthly_limit is None or not month:
        return jsonify({
            "error": "Category, monthly limit and month are required"
        }), 400

    try:
        monthly_limit = float(monthly_limit)

        if monthly_limit <= 0:
            return jsonify({
                "error": "Monthly limit must be greater than 0"
            }), 400

    except (TypeError, ValueError):
        return jsonify({
            "error": "Invalid monthly limit"
        }), 400

    try:

        db.session.execute(
            db.text("""
                INSERT INTO budgets
                (
                    user_id,
                    category_id,
                    monthly_limit,
                    month
                )
                VALUES
                (
                    :user_id,
                    :category_id,
                    :monthly_limit,
                    :month
                )
            """),
            {
                "user_id": session["user_id"],
                "category_id": category_id,
                "monthly_limit": monthly_limit,
                "month": month
            }
        )

        db.session.commit()

        return jsonify({
            "message": "Budget created successfully"
        }), 201

    except Exception:

        db.session.rollback()

        return jsonify({
            "error": "A budget for this category and month may already exist"
        }), 409


@budgets.route(
    "/budgets/<int:budget_id>",
    methods=["DELETE"]
)
def delete_budget(budget_id):

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    result = db.session.execute(
        db.text("""
            DELETE FROM budgets
            WHERE id = :budget_id
              AND user_id = :user_id
        """),
        {
            "budget_id": budget_id,
            "user_id": session["user_id"]
        }
    )

    db.session.commit()

    if result.rowcount == 0:
        return jsonify({
            "error": "Budget not found"
        }), 404

    return jsonify({
        "message": "Budget deleted successfully"
    })