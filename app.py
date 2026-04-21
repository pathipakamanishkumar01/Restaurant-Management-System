import os
from flask import Flask, render_template, session, redirect, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "fancy-cafe-secret-2024")

from routes.auth import auth_bp
from routes.api_orders import api_orders_bp
from routes.api_menu import api_menu_bp
from routes.api_inventory import api_inventory_bp
from routes.api_staff import api_staff_bp
from routes.api_admin import api_admin_bp

for bp in (auth_bp, api_orders_bp, api_menu_bp, api_inventory_bp, api_staff_bp, api_admin_bp):
    app.register_blueprint(bp)

@app.route("/")
def index():
    role = session.get("role")
    if role == "admin":    return redirect(url_for("admin_page"))
    if role == "staff":    return redirect(url_for("staff_page"))
    if role == "customer": return redirect(url_for("customer_page"))
    return render_template("login.html")

@app.route("/customer")
def customer_page():
    if session.get("role") != "customer": return redirect(url_for("index"))
    return render_template("customer.html", name=session.get("name"), table=session.get("table"))

@app.route("/staff")
def staff_page():
    if session.get("role") != "staff": return redirect(url_for("index"))
    return render_template("staff.html", name=session.get("name"), staff_role=session.get("staff_role"))

@app.route("/admin")
def admin_page():
    if session.get("role") != "admin": return redirect(url_for("index"))
    return render_template("admin.html", name=session.get("name"))

if __name__ == "__main__":
    app.run(debug=True, port=5000)
