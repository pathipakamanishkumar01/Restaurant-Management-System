from datetime import datetime
from urllib.parse import quote
from flask import Blueprint, request, session, jsonify
from data.store import orders, order_counter, calc_order_total, upi_settings

api_orders_bp = Blueprint("api_orders", __name__)

@api_orders_bp.route("/api/orders/online-payments")
def online_payments():
    if session.get("role") not in ("admin", "staff"):
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify([o for o in orders if o["paymentStatus"] in ("online_pending", "online")])

@api_orders_bp.route("/api/orders")
def get_orders():
    if not session.get("role"):
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("role") == "customer":
        cid = session.get("customer_id")
        return jsonify([o for o in orders if o["customerId"] == cid])
    return jsonify(orders)

@api_orders_bp.route("/api/orders", methods=["POST"])
def create_order():
    if session.get("role") != "customer":
        return jsonify({"error": "Unauthorized"}), 401
    d = request.get_json() or {}
    cart = d.get("cart", [])
    if not cart:
        return jsonify({"error": "Cart is empty"}), 400
    res = calc_order_total(cart)
    order_counter[0] += 1
    oid = order_counter[0]
    upi_qr = ""
    if upi_settings["enabled"] and upi_settings["upi_id"]:
        raw = f"upi://pay?pa={upi_settings['upi_id']}&pn={quote(upi_settings['name'])}&am={res['total']}&cu=INR"
        upi_qr = f"https://api.qrserver.com/v1/create-qr-code/?size=220x220&data={quote(raw)}"
    now = datetime.now().strftime("%I:%M %p").lower()
    order = {"id": oid, "name": session.get("name","Guest"), "customerId": session.get("customer_id",""),
             "table": session.get("table","?"), "items": res["bill_lines"],
             "specialNotes": d.get("specialNotes","").strip(),
             "subtotal": res["subtotal"], "discount": res["discount"], "total": res["total"],
             "status": "pending", "served": False, "paymentStatus": "unpaid",
             "upiQrUrl": upi_qr, "time": now, "timestamp": int(datetime.now().timestamp()*1000)}
    orders.insert(0, order)
    return jsonify({"success": True, "orderId": oid,
                    "upiId": upi_settings["upi_id"] if upi_settings["enabled"] else "",
                    **order})

@api_orders_bp.route("/api/orders/<int:oid>/status", methods=["PATCH"])
def update_status(oid):
    if session.get("role") not in ("staff","admin"):
        return jsonify({"error": "Unauthorized"}), 401
    d = request.get_json() or {}
    o = next((x for x in orders if x["id"]==oid), None)
    if not o: return jsonify({"error":"Not found"}), 404
    o["status"] = d.get("status", o["status"])
    if o["status"] == "served": o["served"] = True
    return jsonify({"success": True})

@api_orders_bp.route("/api/orders/<int:oid>/payment", methods=["PATCH"])
def update_payment(oid):
    if session.get("role") not in ("staff","admin"):
        return jsonify({"error": "Unauthorized"}), 401
    d = request.get_json() or {}
    o = next((x for x in orders if x["id"]==oid), None)
    if not o: return jsonify({"error":"Not found"}), 404
    o["paymentStatus"] = d.get("status", o["paymentStatus"])
    return jsonify({"success": True})

@api_orders_bp.route("/api/orders/<int:oid>/payment/initiate", methods=["POST"])
def initiate_payment(oid):
    if session.get("role") != "customer":
        return jsonify({"error": "Unauthorized"}), 401
    cid = session.get("customer_id")
    o = next((x for x in orders if x["id"]==oid and x["customerId"]==cid), None)
    if not o: return jsonify({"error":"Not found"}), 404
    if o["paymentStatus"] != "unpaid":
        return jsonify({"error": "Payment already in progress"}), 400
    upi_qr = o.get("upiQrUrl","")
    if not upi_qr and upi_settings["enabled"] and upi_settings["upi_id"]:
        raw = f"upi://pay?pa={upi_settings['upi_id']}&pn={quote(upi_settings['name'])}&am={o['total']}&cu=INR"
        upi_qr = f"https://api.qrserver.com/v1/create-qr-code/?size=220x220&data={quote(raw)}"
        o["upiQrUrl"] = upi_qr
    o["paymentStatus"] = "online_pending"
    return jsonify({"success": True, "upiQrUrl": upi_qr,
                    "upiId": upi_settings["upi_id"] if upi_settings["enabled"] else "",
                    "amount": o["total"]})
