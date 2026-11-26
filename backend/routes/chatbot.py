
import json
import re

from flask import Blueprint, jsonify, request
from database.db import get_db_connection


chatbot_bp = Blueprint("chatbot", __name__)

STOP_WORDS = {
    "a", "an", "the", "is", "are", "am", "was", "were",
    "do", "does", "did", "can", "could", "would", "should",
    "i", "me", "my", "we", "our", "you", "your", "they",
    "for", "of", "to", "in", "on", "at", "and", "or",
    "what", "which", "who", "how", "where", "when",
    "tell", "about", "please", "any", "there", "have",
    "has", "had", "get", "find", "looking", "want"
}


def parse_json(value, default=None):
    """Safely parse JSON stored in SQLite."""
    if default is None:
        default = []

    if not value:
        return default

    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return default


def flatten_value(value):
    """Convert nested data into searchable text."""
    if isinstance(value, dict):
        return " ".join(flatten_value(v) for v in value.values())

    if isinstance(value, list):
        return " ".join(flatten_value(v) for v in value)

    return str(value or "")


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())

    return [
        word for word in words
        if len(word) > 1 and word not in STOP_WORDS
    ]


def build_original_record(row):
    record = dict(row)

    return {
        "id": record["id"],
        "name": record["scheme_name"],
        "category": record.get("category") or "",
        "authority": record.get("department") or "",
        "jurisdiction": record.get("applicable_states") or record.get("state") or "",
        "description": record.get("description") or "",
        "benefits": parse_json(record.get("benefits")),
        "eligibility": parse_json(record.get("eligibility")),
        "documents": parse_json(record.get("documents_required")),
        "application_url": record.get("application_url"),
        "official_source_url": record.get("official_source_url"),
        "verification_status": record.get("verification_status") or "unknown",
        "review_status": "original_record",
        "reuse_permission_status": record.get("data_reuse_status") or "unknown",
        "source_type": "original"
    }


def build_staging_record(row):
    record = dict(row)

    return {
        "id": record["id"],
        "name": record["scheme_name"],
        "category": record.get("scheme_category") or "",
        "authority": record.get("issuing_authority") or "",
        "jurisdiction": parse_json(
            record.get("jurisdiction_json")
        ),
        "description": record.get("benefit_summary") or "",
        "benefits": record.get("benefit_summary") or "",
        "benefit_value": record.get("benefit_value_estimate") or "",
        "eligibility": parse_json(
            record.get("eligibility_json"), {}
        ),
        "documents": parse_json(
            record.get("documents_json")
        ),
        "application_url": record.get("application_url"),
        "official_source_url": None,
        "verification_status": (
            record.get("verification_status")
            or "unknown"
        ),
        "review_status": record.get("review_status") or "unknown",
        "reuse_permission_status": (
            record.get("reuse_permission_status") or "unknown"
        ),
        "source_type": "imported"
    }


def searchable_text(record):
    """Build searchable text from a scheme record."""
    values = [
        record.get("name"),
        record.get("category"),
        record.get("authority"),
        record.get("jurisdiction"),
        record.get("description"),
        record.get("benefits"),
        record.get("eligibility"),
        record.get("documents")
    ]

    return " ".join(flatten_value(value) for value in values).lower()


def calculate_score(query, query_tokens, record):
    """Basic keyword relevance scoring."""
    text = searchable_text(record)
    name = str(record.get("name") or "").lower()
    category = str(record.get("category") or "").lower()

    score = 0

    for token in set(query_tokens):
        if token in name:
            score += 6
        elif token in category:
            score += 4
        elif token in text:
            score += 2

    normalized_query = " ".join(tokenize(query))

    if normalized_query and normalized_query in name:
        score += 10
    elif normalized_query and normalized_query in text:
        score += 4

    return score


@chatbot_bp.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({
            "success": False,
            "message": "Please enter a question."
        }), 400

    if len(message) > 500:
        return jsonify({
            "success": False,
            "message": "Please keep your question below 500 characters."
        }), 400

    query_tokens = tokenize(message)

    if not query_tokens:
        return jsonify({
            "success": True,
            "answer": (
                "Please tell me a little more. "
                "For example, you can ask about scholarships, "
                "health schemes or farmer benefits."
            ),
            "schemes": []
        }), 200

    connection = get_db_connection()

    try:
        original_rows = connection.execute("""
            SELECT *
            FROM schemes
        """).fetchall()

        staging_rows = connection.execute("""
            SELECT *
            FROM yojana_staging
            WHERE api_is_active = 1
        """).fetchall()

        records = []

        for row in original_rows:
            records.append(build_original_record(row))

        for row in staging_rows:
            records.append(build_staging_record(row))

        ranked = []

        for record in records:
            score = calculate_score(
                message,
                query_tokens,
                record
            )

            if score > 0:
                record["relevance_score"] = score
                ranked.append(record)

        ranked.sort(
            key=lambda item: item["relevance_score"],
            reverse=True
        )

        results = ranked[:5]

        if not results:
            answer = (
                "I couldn't find a clear match in the current "
                "SevaConnect scheme database. Try using a scheme "
                "name, category, state or keyword such as "
                "'scholarship', 'farmer' or 'health'."
            )
        else:
            answer = (
                f"I found {len(results)} potentially relevant "
                "scheme record(s) in the SevaConnect database. "
                "Please review their eligibility and verification "
                "status before relying on the information."
            )

        return jsonify({
            "success": True,
            "answer": answer,
            "schemes": results,
            "count": len(results),
            "message": "Chat response generated successfully."
        }), 200

    finally:
        connection.close()
