import json

from flask import Blueprint, jsonify, request
from database.db import get_db_connection

schemes_bp = Blueprint("schemes", __name__)

LIST_FIELDS = [
    "benefits",
    "eligibility",
    "exclusions",
    "application_process",
    "documents_required",
    "faqs",
    "extraction_warnings",
    "cleaning_warnings",
]


def convert_scheme(row):
    """Convert a database row into an API-friendly dictionary."""
    scheme = dict(row)

    for field in LIST_FIELDS:
        try:
            scheme[field] = json.loads(scheme[field] or "[]")
        except (json.JSONDecodeError, TypeError):
            scheme[field] = []

    return scheme


@schemes_bp.route("/api/schemes", methods=["GET"])
def get_schemes():
    search = request.args.get("search", "").strip()
    state = request.args.get("state", "").strip()
    verification = request.args.get("verification_status", "").strip()

    query = "SELECT * FROM schemes WHERE 1=1"
    parameters = []

    if search:
        query += """
            AND (
                scheme_name LIKE ?
                OR description LIKE ?
                OR eligibility LIKE ?
            )
        """
        term = f"%{search}%"
        parameters.extend([term, term, term])

    if state:
        query += " AND state = ?"
        parameters.append(state)

    if verification:
        query += " AND verification_status = ?"
        parameters.append(verification)

    query += " ORDER BY scheme_name"

    connection = get_db_connection()

    try:
        rows = connection.execute(query, parameters).fetchall()
        schemes = [convert_scheme(row) for row in rows]

        return jsonify({
            "success": True,
            "count": len(schemes),
            "data": schemes,
            "message": "Schemes retrieved successfully"
        }), 200

    finally:
        connection.close()


@schemes_bp.route("/api/schemes/<int:scheme_id>", methods=["GET"])
def get_scheme(scheme_id):
    connection = get_db_connection()

    try:
        row = connection.execute(
            "SELECT * FROM schemes WHERE id = ?",
            (scheme_id,)
        ).fetchone()

        if row is None:
            return jsonify({
                "success": False,
                "data": None,
                "message": "Scheme not found"
            }), 404

        return jsonify({
            "success": True,
            "data": convert_scheme(row),
            "message": "Scheme retrieved successfully"
        }), 200

    finally:
        connection.close()
