from flask import render_template, session, redirect
from app import app

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/")

    return render_template(
        "dashboard.html",
        user=session["user_id"]
    )