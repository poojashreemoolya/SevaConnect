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

def get_scheme_documents(connection, scheme_id):
    """Retrieve structured document records for one scheme."""
    rows = connection.execute("""
        SELECT
            id,
            document_name,
            document_category,
            is_mandatory,
            conditions,
            notes,
            verification_status
        FROM scheme_documents
        WHERE scheme_id = ?
        ORDER BY display_order, id
    """, (scheme_id,)).fetchall()

    return [dict(row) for row in rows]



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

     
        scheme = convert_scheme(row)

        scheme["scheme_documents"] = get_scheme_documents(
            connection,
            scheme_id
        )

        return jsonify({
            "success": True,
            "data": scheme,
            "message": "Scheme retrieved successfully"
        }), 200

    finally:
        connection.close()

def convert_staging_scheme(row):
    """Convert an imported staging record into an API-friendly dictionary."""
    scheme = dict(row)

    json_fields = {
        "jurisdictions": "jurisdiction_json",
        "eligibility": "eligibility_json",
        "documents": "documents_json",
    }

    for output_field, database_field in json_fields.items():
        try:
            scheme[output_field] = json.loads(
                scheme.pop(database_field) or (
                    "{}" if output_field == "eligibility" else "[]"
                )
            )
        except (json.JSONDecodeError, TypeError):
            scheme[output_field] = (
                {} if output_field == "eligibility" else []
            )

    # These records have not yet been officially verified.
    scheme["is_verified"] = False

    return scheme


@schemes_bp.route("/api/staging-schemes", methods=["GET"])
def get_staging_schemes():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    state = request.args.get("state", "").strip()
    jurisdiction = request.args.get("jurisdiction", "").strip()

    try:
        page = max(1, int(request.args.get("page", 1)))
        limit = min(3000, max(1, int(request.args.get("limit", 24))))
    except ValueError:
        return jsonify({
            "success": False,
            "message": "Page and limit must be valid numbers."
        }), 400

    conditions = ["1=1"]
    parameters = []

    if search:
        term = f"%{search}%"
        conditions.append("""
            (
                scheme_name LIKE ?
                OR scheme_category LIKE ?
                OR issuing_authority LIKE ?
                OR benefit_summary LIKE ?
                OR benefit_value_estimate LIKE ?
            )
        """)
        parameters.extend([term] * 5)

    if category:
        conditions.append("scheme_category = ?")
        parameters.append(category)

    if state:
        conditions.append(
            "(jurisdiction_json LIKE ? OR jurisdiction_json LIKE ?)"
        )
        parameters.extend([
            f'%"{state}"%',
            '%"All"%'
        ])

    if jurisdiction == "nationwide":
        conditions.append('jurisdiction_json LIKE ?')
        parameters.append('%"All"%')
    elif jurisdiction == "unspecified":
        conditions.append(
            "(jurisdiction_json IS NULL OR jurisdiction_json = '[]' "
            "OR jurisdiction_json = '')"
        )

    where_clause = " AND ".join(conditions)
    offset = (page - 1) * limit

    connection = get_db_connection()

    try:
        total = connection.execute(
            f"SELECT COUNT(*) FROM yojana_staging WHERE {where_clause}",
            parameters
        ).fetchone()[0]

        rows = connection.execute(
            f"""
            SELECT
                id,
                external_scheme_id,
                scheme_name,
                scheme_category,
                issuing_authority,
                jurisdiction_json,
                eligibility_json,
                benefit_summary,
                benefit_value_estimate,
                documents_json,
                application_url,
                review_status,
                verification_status,
                jurisdiction_status,
                reuse_permission_status,
                match_status
            FROM yojana_staging
            WHERE {where_clause}
            ORDER BY scheme_name
            LIMIT ? OFFSET ?
            """,
            parameters + [limit, offset]
        ).fetchall()

        schemes = [convert_staging_scheme(row) for row in rows]

        return jsonify({
            "success": True,
            "count": len(schemes),
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit,
            "data": schemes,
            "message": "Imported scheme records retrieved successfully."
        }), 200

    finally:
        connection.close()


@schemes_bp.route("/api/staging-schemes/<int:staging_id>", methods=["GET"])
def get_staging_scheme(staging_id):
    connection = get_db_connection()

    try:
        row = connection.execute(
            """
            SELECT
                id,
                external_scheme_id,
                scheme_name,
                scheme_category,
                issuing_authority,
                jurisdiction_json,
                eligibility_json,
                benefit_summary,
                benefit_value_estimate,
                documents_json,
                application_url,
                review_status,
                verification_status,
                jurisdiction_status,
                reuse_permission_status,
                match_status,
                match_notes
            FROM yojana_staging
            WHERE id = ?
            """,
            (staging_id,)
        ).fetchone()

        if row is None:
            return jsonify({
                "success": False,
                "data": None,
                "message": "Imported scheme record not found."
            }), 404

        scheme = convert_staging_scheme(row)

        return jsonify({
            "success": True,
            "data": scheme,
            "message": "Imported scheme record retrieved successfully."
        }), 200

    finally:
        connection.close()

