from flask import Blueprint, session, jsonify
from data.store import attendance, payouts, today_str

api_staff_bp = Blueprint("api_staff", __name__)

@api_staff_bp.route("/api/staff/checkin", methods=["POST"])
def checkin():
    if session.get("role") != "staff":
        return jsonify({"error": "Unauthorized"}), 401
    sid = session.get("staff_id")
    td = today_str()
    attendance.setdefault(sid, {}).setdefault(td, {})["checkIn"] = __import__("datetime").datetime.now().strftime("%I:%M %p")
    return jsonify({"success": True})

@api_staff_bp.route("/api/staff/checkout", methods=["POST"])
def checkout():
    if session.get("role") != "staff":
        return jsonify({"error": "Unauthorized"}), 401
    sid = session.get("staff_id")
    td = today_str()
    attendance.setdefault(sid, {}).setdefault(td, {})["checkOut"] = __import__("datetime").datetime.now().strftime("%I:%M %p")
    return jsonify({"success": True})

@api_staff_bp.route("/api/staff/attendance")
def get_attendance():
    if session.get("role") not in ("admin","staff"):
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify(attendance)

@api_staff_bp.route("/api/staff/payouts")
def get_payouts():
    if session.get("role") not in ("admin","staff"):
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify(payouts)
