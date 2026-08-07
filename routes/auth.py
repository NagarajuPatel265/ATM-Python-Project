from flask import render_template, request, redirect, session, flash
from app import app
from database.db import cursor,db

attempts = 3

@app.route("/", methods=["GET", "POST"])
def login():

    global attempts

    if request.method == "POST":

        user_id = request.form["user_id"]
        pin = request.form["pin"]

        if len(pin) != 4 or not pin.isdigit():

            flash("PIN must be exactly 4 digits")

            return render_template("login.html")

        query = """
        SELECT *
        FROM users
        WHERE user_id=%s
        AND pin=%s
        """

        cursor.execute(query, (user_id, pin))

        result = cursor.fetchone()

        if result:

            attempts = 3

            session["user_id"] = user_id

            return redirect("/dashboard")

        else:

            attempts -= 1

            flash(f"Invalid User ID or PIN. Remaining Attempts : {attempts}")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        user_id = request.form["user_id"]

        pin = request.form["pin"]

        balance = request.form["balance"]

        # Validate PIN
        if len(pin) != 4 or not pin.isdigit():

            flash("PIN must be exactly 4 digits.")

            return render_template("register.html")

        # Check Existing User
        check_query = """
        SELECT *
        FROM users
        WHERE user_id=%s
        """

        cursor.execute(check_query, (user_id,))

        user = cursor.fetchone()

        if user:

            flash("User ID already exists.")

            return render_template("register.html")

        # Insert User
        insert_query = """
        INSERT INTO users
        (user_id, pin, balance)
        VALUES(%s,%s,%s)
        """

        cursor.execute(
            insert_query,
            (
                user_id,
                pin,
                float(balance)
            )
        )

        db.commit()

        flash("Account created successfully.")

        return redirect("/")

    return render_template("register.html")

@app.route("/logout")
def logout():

    session.clear()

    flash("Logged out successfully.")

    return redirect("/")