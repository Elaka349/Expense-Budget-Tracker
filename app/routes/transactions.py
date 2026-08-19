from flask import Blueprint, request, jsonify, session
from app import db


transactions = Blueprint("transactions", __name__)


@transactions.route("/transactions", methods=["GET"])
def get_transactions():

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    user_id = session["user_id"]

    # Optional filters
    category = request.args.get("category")
    transaction_type = request.args.get("type")
    month = request.args.get("month")
    search = request.args.get("search")

    query = """
        SELECT
            t.id,
            t.user_id,
            t.category_id,
            c.name AS category,
            c.type AS transaction_type,
            t.amount,
            t.description,
            t.transaction_date,
            t.created_at
        FROM transactions t
        JOIN categories c
            ON t.category_id = c.id
        WHERE t.user_id = :user_id
    """

    params = {
        "user_id": user_id
    }

    # Filter by category
    if category:
        query += """
            AND c.name = :category
        """
        params["category"] = category

    # Filter by income / expense
    if transaction_type in ["income", "expense"]:
        query += """
            AND c.type = :transaction_type
        """
        params["transaction_type"] = transaction_type

    # Filter by month
    if month:
        query += """
            AND DATE_FORMAT(
                t.transaction_date,
                '%Y-%m'
            ) = :month
        """
        params["month"] = month

    # Search description/category
    if search:
        query += """
            AND (
                t.description LIKE :search
                OR c.name LIKE :search
            )
        """
        params["search"] = f"%{search}%"

    query += """
        ORDER BY
            t.transaction_date DESC,
            t.id DESC
    """

    result = db.session.execute(
        db.text(query),
        params
    )

    rows = result.mappings().all()

    return jsonify([
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "category_id": row["category_id"],
            "category": row["category"],
            "type": row["transaction_type"],
            "amount": float(row["amount"]),
            "description": row["description"],
            "transaction_date": str(row["transaction_date"]),
            "created_at": str(row["created_at"])
        }
        for row in rows
    ])


@transactions.route("/transactions", methods=["POST"])
def add_transaction():

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    data = request.get_json() or {}

    required_fields = [
        "category_id",
        "amount",
        "description",
        "transaction_date"
    ]

    for field in required_fields:

        if field not in data:
            return jsonify({
                "error": f"Missing field: {field}"
            }), 400

    try:

        amount = float(data["amount"])

        if amount <= 0:
            return jsonify({
                "error": "Amount must be greater than 0"
            }), 400

    except (TypeError, ValueError):

        return jsonify({
            "error": "Invalid amount"
        }), 400

    db.session.execute(
        db.text("""
            INSERT INTO transactions
            (
                user_id,
                category_id,
                amount,
                description,
                transaction_date
            )
            VALUES
            (
                :user_id,
                :category_id,
                :amount,
                :description,
                :transaction_date
            )
        """),
        {
            "user_id": session["user_id"],
            "category_id": data["category_id"],
            "amount": amount,
            "description": data["description"],
            "transaction_date": data["transaction_date"]
        }
    )

    db.session.commit()

    return jsonify({
        "message": "Transaction added successfully"
    }), 201


@transactions.route(
    "/transactions/<int:transaction_id>",
    methods=["PUT"]
)
def update_transaction(transaction_id):

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    data = request.get_json() or {}

    required_fields = [
        "category_id",
        "amount",
        "description",
        "transaction_date"
    ]

    for field in required_fields:

        if field not in data:
            return jsonify({
                "error": f"Missing field: {field}"
            }), 400

    try:

        amount = float(data["amount"])

        if amount <= 0:
            return jsonify({
                "error": "Amount must be greater than 0"
            }), 400

    except (TypeError, ValueError):

        return jsonify({
            "error": "Invalid amount"
        }), 400

    result = db.session.execute(
        db.text("""
            UPDATE transactions
            SET
                category_id = :category_id,
                amount = :amount,
                description = :description,
                transaction_date = :transaction_date
            WHERE id = :transaction_id
              AND user_id = :user_id
        """),
        {
            "category_id": data["category_id"],
            "amount": amount,
            "description": data["description"],
            "transaction_date": data["transaction_date"],
            "transaction_id": transaction_id,
            "user_id": session["user_id"]
        }
    )

    db.session.commit()

    if result.rowcount == 0:
        return jsonify({
            "error": "Transaction not found"
        }), 404

    return jsonify({
        "message": "Transaction updated successfully"
    })


@transactions.route(
    "/transactions/<int:transaction_id>",
    methods=["DELETE"]
)
def delete_transaction(transaction_id):

    if "user_id" not in session:
        return jsonify({
            "error": "Please login first"
        }), 401

    result = db.session.execute(
        db.text("""
            DELETE FROM transactions
            WHERE id = :transaction_id
              AND user_id = :user_id
        """),
        {
            "transaction_id": transaction_id,
            "user_id": session["user_id"]
        }
    )

    db.session.commit()

    if result.rowcount == 0:
        return jsonify({
            "error": "Transaction not found"
        }), 404

    return jsonify({
        "message": "Transaction deleted successfully"
    })