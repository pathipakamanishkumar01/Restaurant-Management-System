from flask import Blueprint, request, session, jsonify
from data.store import menu, menu_counter

api_menu_bp = Blueprint("api_menu", __name__)

@api_menu_bp.route("/api/menu")
def get_menu():
    if not session.get("role"):
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify([{"id": k, **v} for k, v in menu.items()])

@api_menu_bp.route("/api/menu", methods=["POST"])
def add_item():
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    d = request.get_json() or {}
    menu_counter[0] += 1
    iid = str(menu_counter[0])
    menu[iid] = {"name": d.get("name",""), "emoji": d.get("emoji","🍽️"),
                  "price": float(d.get("price",0)), "category": d.get("category","food")}
    return jsonify({"success": True, "id": iid})

@api_menu_bp.route("/api/menu/<iid>", methods=["PATCH"])
def update_item(iid):
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    if iid not in menu: return jsonify({"error": "Not found"}), 404
    d = request.get_json() or {}
    for k in ("name","emoji","category"):
        if k in d: menu[iid][k] = d[k]
    if "price" in d: menu[iid]["price"] = float(d["price"])
    return jsonify({"success": True})

@api_menu_bp.route("/api/menu/<iid>", methods=["DELETE"])
def delete_item(iid):
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    if iid not in menu: return jsonify({"error": "Not found"}), 404
    del menu[iid]
    return jsonify({"success": True})
