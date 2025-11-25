import os
from flask import Flask, render_template, request, redirect, session, url_for
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "your_secret_key_here"

# Supabase credentials
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


# ---------------- MIDDLEWARE ----------------
@app.before_request
def require_login():
    if request.endpoint == "static":
        return

    public_routes = ["home", "signup", "login", "logout"]

    if request.endpoint not in public_routes and "user_email" not in session:
        return redirect(url_for("login"))


# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        name = request.form.get("name")

        try:
            supabase.auth.sign_up({"email": email, "password": password})
            return "Signup successful! Check your email to confirm."
        except Exception as e:
            return f"Signup Error: {str(e)}"

    return render_template("signup.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        try:
            login_res = supabase.auth.sign_in_with_password(
                {"email": email, "password": password}
            )

            if login_res.user:
                session["user_email"] = email
                return redirect("/dashboard")
            else:
                return "Invalid email or password."
        except Exception as e:
            return f"Login Error: {str(e)}"

    return render_template("login.html")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ---------------- DASHBOARD (protected) ----------------
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", email=session["user_email"])


# ---------------- MAIN ----------------
if __name__ == "__main__":
    app.run(debug=True)
