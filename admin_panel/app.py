from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import json, os, datetime

app = Flask(__name__)
app.secret_key = "it-admin-secret-2024"

DATA_FILE = os.path.join(os.path.dirname(__file__), "users.json")

ROLES = ["Admin", "Editor", "Viewer", "Developer", "Manager"]
LICENSES = ["Basic", "Pro", "Enterprise", "None"]

def load_users():
    if not os.path.exists(DATA_FILE):
        default = [
            {"id": 1, "email": "john@company.com", "name": "John Smith",    "role": "Developer", "license": "Pro",        "active": True,  "created": "2024-01-10"},
            {"id": 2, "email": "jane@company.com", "name": "Jane Doe",      "role": "Manager",   "license": "Enterprise", "active": True,  "created": "2024-01-15"},
            {"id": 3, "email": "bob@company.com",  "name": "Bob Williams",  "role": "Viewer",    "license": "Basic",      "active": False, "created": "2024-02-01"},
        ]
        save_users(default)
        return default
    with open(DATA_FILE) as f:
        return json.load(f)

def save_users(users):
    with open(DATA_FILE, "w") as f:
        json.dump(users, f, indent=2)

def next_id(users):
    return max((u["id"] for u in users), default=0) + 1

# ── Audit log ────────────────────────────────────────────────────────────────
AUDIT = []

def log_action(action, detail):
    AUDIT.insert(0, {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "action": action,
        "detail": detail,
    })

# ── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    users = load_users()
    total   = len(users)
    active  = sum(1 for u in users if u["active"])
    inactive = total - active
    return render_template("dashboard.html", total=total, active=active, inactive=inactive, users=users)

# ── User list ────────────────────────────────────────────────────────────────

@app.route("/users")
def users():
    all_users = load_users()
    return render_template("users.html", users=all_users, roles=ROLES, licenses=LICENSES)

# ── Create user ──────────────────────────────────────────────────────────────

@app.route("/users/create", methods=["GET", "POST"])
def create_user():
    if request.method == "POST":
        email   = request.form.get("email", "").strip()
        name    = request.form.get("name", "").strip()
        role    = request.form.get("role", "Viewer")
        license = request.form.get("license", "Basic")
        users   = load_users()

        if any(u["email"].lower() == email.lower() for u in users):
            flash(f"User {email} already exists.", "error")
            return redirect(url_for("create_user"))

        new_user = {
            "id":      next_id(users),
            "email":   email,
            "name":    name,
            "role":    role,
            "license": license,
            "active":  True,
            "created": datetime.date.today().isoformat(),
        }
        users.append(new_user)
        save_users(users)
        log_action("CREATE USER", f"{email} | role={role} | license={license}")
        flash(f"User {email} created successfully!", "success")
        return redirect(url_for("users"))

    return render_template("create_user.html", roles=ROLES, licenses=LICENSES)

# ── Reset password ───────────────────────────────────────────────────────────

@app.route("/users/reset-password/<int:user_id>", methods=["POST"])
def reset_password(user_id):
    users = load_users()
    user  = next((u for u in users if u["id"] == user_id), None)
    if user:
        log_action("RESET PASSWORD", f"{user['email']}")
        flash(f"Password reset email sent to {user['email']}!", "success")
    else:
        flash("User not found.", "error")
    return redirect(url_for("users"))

# ── Assign license ───────────────────────────────────────────────────────────

@app.route("/users/assign-license/<int:user_id>", methods=["POST"])
def assign_license(user_id):
    users   = load_users()
    license = request.form.get("license", "Basic")
    user    = next((u for u in users if u["id"] == user_id), None)
    if user:
        old = user["license"]
        user["license"] = license
        save_users(users)
        log_action("ASSIGN LICENSE", f"{user['email']} | {old} → {license}")
        flash(f"License updated to {license} for {user['email']}!", "success")
    else:
        flash("User not found.", "error")
    return redirect(url_for("users"))

# ── Toggle active ─────────────────────────────────────────────────────────────

@app.route("/users/toggle/<int:user_id>", methods=["POST"])
def toggle_user(user_id):
    users = load_users()
    user  = next((u for u in users if u["id"] == user_id), None)
    if user:
        user["active"] = not user["active"]
        save_users(users)
        state = "enabled" if user["active"] else "disabled"
        log_action("TOGGLE USER", f"{user['email']} → {state}")
        flash(f"User {user['email']} {state}.", "success")
    return redirect(url_for("users"))

# ── Delete user ───────────────────────────────────────────────────────────────

@app.route("/users/delete/<int:user_id>", methods=["POST"])
def delete_user(user_id):
    users = load_users()
    user  = next((u for u in users if u["id"] == user_id), None)
    if user:
        users = [u for u in users if u["id"] != user_id]
        save_users(users)
        log_action("DELETE USER", f"{user['email']}")
        flash(f"User {user['email']} deleted.", "success")
    return redirect(url_for("users"))

# ── Audit log ─────────────────────────────────────────────────────────────────

@app.route("/audit")
def audit():
    return render_template("audit.html", logs=AUDIT)

# ── JSON API (used by agent to check existence) ───────────────────────────────

@app.route("/api/users")
def api_users():
    return jsonify(load_users())

if __name__ == "__main__":
    app.run(debug=True, port=5000)
