from flask import render_template, session, redirect
from app import app
from database.db import cursor

@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]

    cursor.execute(
        "SELECT user_id, balance FROM users WHERE user_id=%s",
        (user_id,)
    )

    user = cursor.fetchone()

    return render_template("profile.html", user=user)