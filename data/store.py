from datetime import date
from urllib.parse import quote

ADMIN_CREDS = {"admin": "admin123", "manish": "manish123"}
STAFF_MEMBERS = {
    "chef01":   {"name": "Ravi Kumar",   "password": "staff123", "role": "Kitchen"},
    "waiter01": {"name": "Meera Sharma", "password": "staff123", "role": "Service"},
    "waiter02": {"name": "Arjun Singh",  "password": "staff123", "role": "Service"},
}
CUSTOMERS = {
    "anjali": {"name": "Anjali", "password": "cafe123"},
    "rahul":  {"name": "Rahul",  "password": "cafe123"},
    "priya":  {"name": "Priya",  "password": "cafe123"},
    "amit":   {"name": "Amit",   "password": "cafe123"},
}
DAILY_PAY = {"chef01": 800, "waiter01": 600, "waiter02": 600}
TABLES = [str(i) for i in range(1, 13)]
ADDONS = [
    {"id": "extra_shot",   "name": "Extra Shot",   "emoji": "☕", "price": 30},
    {"id": "oat_milk",     "name": "Oat Milk",     "emoji": "🌾", "price": 20},
    {"id": "extra_sugar",  "name": "Extra Sugar",  "emoji": "🍬", "price": 0},
    {"id": "no_sugar",     "name": "No Sugar",     "emoji": "🚫", "price": 0},
    {"id": "extra_cheese", "name": "Extra Cheese", "emoji": "🧀", "price": 25},
    {"id": "hot_sauce",    "name": "Hot Sauce",    "emoji": "🌶️", "price": 10},
]
menu = {
    "1": {"name": "Cappuccino",  "emoji": "☕", "price": 120, "category": "hot"},
    "2": {"name": "Latte",       "emoji": "🥛", "price": 140, "category": "hot"},
    "3": {"name": "Cold Coffee", "emoji": "🧊", "price": 160, "category": "cold"},
    "4": {"name": "Sandwich",    "emoji": "🥪", "price": 100, "category": "food"},
    "5": {"name": "Pizza",       "emoji": "🍕", "price": 250, "category": "food"},
    "6": {"name": "Burger",      "emoji": "🍔", "price": 180, "category": "food"},
}
menu_counter = [6]
orders = []
order_counter = [0]
inventory = [
    {"id": "1", "name": "Coffee Beans",   "emoji": "☕", "quantity": 5.0,  "unit": "kg",  "threshold": 1.0},
    {"id": "2", "name": "Milk",           "emoji": "🥛", "quantity": 10.0, "unit": "L",   "threshold": 2.0},
    {"id": "3", "name": "Sandwich Rolls", "emoji": "🥪", "quantity": 20,   "unit": "pcs", "threshold": 5},
    {"id": "4", "name": "Pizza Base",     "emoji": "🍕", "quantity": 8,    "unit": "pcs", "threshold": 3},
    {"id": "5", "name": "Burger Buns",    "emoji": "🍔", "quantity": 12,   "unit": "pcs", "threshold": 4},
    {"id": "6", "name": "Sugar",          "emoji": "🍬", "quantity": 3.0,  "unit": "kg",  "threshold": 0.5},
    {"id": "7", "name": "Oat Milk",       "emoji": "🌾", "quantity": 4.0,  "unit": "L",   "threshold": 1.0},
    {"id": "8", "name": "Cheese Slices",  "emoji": "🧀", "quantity": 15,   "unit": "pcs", "threshold": 4},
]
attendance = {}
payouts = {}
upi_settings = {"upi_id": "", "name": "Fancy Cafe", "enabled": False}
discount_settings = {"threshold": 500, "percent": 10, "enabled": True}

def today_str():
    return date.today().isoformat()

def calc_order_total(cart):
    subtotal = 0
    bill_lines = []
    for item in cart:
        item_id = str(item.get("itemId", item.get("item_id", "")))
        qty = int(item.get("qty", 1))
        menu_item = menu.get(item_id)
        if not menu_item:
            continue
        cost = menu_item["price"] * qty
        addon_names = []
        for aid in item.get("addons", []):
            a = next((x for x in ADDONS if x["id"] == aid), None)
            if a:
                cost += a["price"] * qty
                addon_names.append(f"{a['emoji']} {a['name']}")
        subtotal += cost
        bill_lines.append({"name": menu_item["name"], "emoji": menu_item["emoji"],
                           "qty": qty, "price": menu_item["price"], "cost": cost, "addons": addon_names})
    discount = 0
    if discount_settings["enabled"] and subtotal > discount_settings["threshold"]:
        discount = round(subtotal * discount_settings["percent"] / 100)
    return {"subtotal": subtotal, "discount": discount, "total": subtotal - discount, "bill_lines": bill_lines}
