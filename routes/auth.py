from flask import Blueprint, request, session, jsonify
from data.store import ADMIN_CREDS, STAFF_MEMBERS, CUSTOMERS

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/api/auth/login", methods=["POST"])
def login():
    d = request.get_json() or {}
    role = d.get("role", "")
    username = d.get("username", "").strip().lower()
    password = d.get("password", "")
    table = d.get("table", "")

    if role == "admin":
        if username in ADMIN_CREDS and ADMIN_CREDS[username] == password:
            session.clear()
            session.update({"role": "admin", "name": username.capitalize()})
            return jsonify({"success": True, "role": "admin", "name": session["name"]})
        return jsonify({"error": "Invalid admin credentials"}), 401

    if role == "staff":
        s = STAFF_MEMBERS.get(username)
        if s and s["password"] == password:
            session.clear()
            session.update({"role": "staff", "staff_id": username, "name": s["name"], "staff_role": s["role"]})
            return jsonify({"success": True, "role": "staff", "name": s["name"], "staffId": username, "staffRole": s["role"]})
        return jsonify({"error": "Invalid staff credentials"}), 401

    if role == "customer":
        c = CUSTOMERS.get(username)
        if c and c["password"] == password:
            if not table:
                return jsonify({"error": "Please select a table"}), 400
            session.clear()
            session.update({"role": "customer", "customer_id": username, "name": c["name"], "table": table})
            return jsonify({"success": True, "role": "customer", "name": c["name"], "customerId": username, "table": table})
        return jsonify({"error": "Invalid customer credentials"}), 401

    return jsonify({"error": "Invalid role"}), 400

@auth_bp.route("/api/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True})

@auth_bp.route("/api/auth/me")
def me():
    if not session.get("role"):
        return jsonify({"error": "Not authenticated"}), 401
    return jsonify({"role": session.get("role"), "name": session.get("name"),
                    "staffId": session.get("staff_id"), "staffRole": session.get("staff_role"),
                    "customerId": session.get("customer_id"), "table": session.get("table")})
