from flask import Blueprint, request, session, jsonify
from data.store import orders, inventory, attendance, payouts, upi_settings, discount_settings, today_str, DAILY_PAY

api_admin_bp = Blueprint("api_admin", __name__)

@api_admin_bp.route("/api/admin/summary")
def summary():
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    td = today_str()
    today_orders = [o for o in orders if o.get("timestamp", 0) >= __import__("datetime").datetime.combine(__import__("datetime").date.today(), __import__("datetime").time.min).timestamp() * 1000]
    staff_present = sum(1 for sid, days in attendance.items() if td in days and days[td].get("checkIn") and not days[td].get("checkOut"))
    low_inv = sum(1 for i in inventory if i["quantity"] <= i["threshold"])
    return jsonify({"totalOrders": len(orders), "pendingOrders": sum(1 for o in orders if o["status"]=="pending"),
                    "todayRevenue": sum(o["total"] for o in today_orders), "unpaidCount": sum(1 for o in orders if o["paymentStatus"]=="unpaid"),
                    "lowInventoryCount": low_inv, "staffPresent": staff_present})

@api_admin_bp.route("/api/admin/payouts", methods=["POST"])
def mark_payout():
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    d = request.get_json() or {}
    sid = d.get("staffId","")
    dt = d.get("date", today_str())
    paid = d.get("paid", True)
    payouts.setdefault(sid, {})[dt] = {"amount": DAILY_PAY.get(sid, 0), "paid": paid}
    return jsonify({"success": True})

@api_admin_bp.route("/api/admin/upi-settings")
def get_upi():
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify(upi_settings)

@api_admin_bp.route("/api/admin/upi-settings", methods=["PATCH"])
def update_upi():
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    d = request.get_json() or {}
    for k in ("upi_id","name","enabled"):
        if k in d: upi_settings[k] = d[k]
    if "upiId" in d: upi_settings["upi_id"] = d["upiId"]
    return jsonify({"success": True})

@api_admin_bp.route("/api/admin/discount-settings")
def get_discount():
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify(discount_settings)

@api_admin_bp.route("/api/admin/discount-settings", methods=["PATCH"])
def update_discount():
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    d = request.get_json() or {}
    for k in ("threshold","percent","enabled"):
        if k in d: discount_settings[k] = d[k]
    return jsonify({"success": True})
