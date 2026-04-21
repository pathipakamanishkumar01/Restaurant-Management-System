from flask import Blueprint, request, session, jsonify
from data.store import inventory

api_inventory_bp = Blueprint("api_inventory", __name__)

@api_inventory_bp.route("/api/inventory")
def get_inventory():
    if not session.get("role"):
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify(inventory)

@api_inventory_bp.route("/api/inventory/<iid>", methods=["PATCH"])
def update_item(iid):
    if session.get("role") not in ("admin","staff"):
        return jsonify({"error": "Unauthorized"}), 401
    item = next((i for i in inventory if i["id"]==iid), None)
    if not item: return jsonify({"error": "Not found"}), 404
    d = request.get_json() or {}
    if "quantity" in d: item["quantity"] = float(d["quantity"])
    return jsonify({"success": True})
