from flask import render_template, session, redirect, flash, request
from app import app
from database.db import cursor,db
from datetime import datetime

@app.route("/balance")
def balance():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]

    query = """
    SELECT balance
    FROM users
    WHERE user_id=%s
    """

    cursor.execute(query, (user_id,))
    result = cursor.fetchone()

    balance = result["balance"]

    return render_template(
        "balance.html",
        user=user_id,
        balance=balance
    )
@app.route("/deposit", methods=["GET", "POST"])
def deposit():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]

    if request.method == "POST":

        amount = request.form["amount"]

        if amount == "":
            flash("Please enter amount")
            return render_template("deposit.html")

        amount = float(amount)

        query = """
        UPDATE users
        SET balance = balance + %s
        WHERE user_id=%s
        """

        cursor.execute(
            query,
            (amount, user_id)
        )

        db.commit()

        transaction_time = datetime.now()

        transaction_query = """
        INSERT INTO transactions
        (user_id, transaction_type, amount, transaction_time)
        VALUES(%s,%s,%s,%s)
        """

        cursor.execute(
            transaction_query,
            (
                user_id,
                "Deposit",
                amount,
                transaction_time
            )
        )

        db.commit()

        flash(f"₹{amount} deposited successfully.")

        return redirect("/balance")
    return render_template("deposit.html")


@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]

    if request.method == "POST":

        amount = request.form["amount"]

        if amount == "":
            flash("Please enter amount")
            return render_template("withdraw.html")

        amount = float(amount)

        # Get Current Balance
        balance_query = """
        SELECT balance
        FROM users
        WHERE user_id=%s
        """

        cursor.execute(balance_query, (user_id,))
        result = cursor.fetchone()

        balance = result["balance"]

        # Check Balance
        if amount > balance:

            flash("Insufficient Balance")

            return render_template("withdraw.html")

        # Update Balance
        update_query = """
        UPDATE users
        SET balance = balance - %s
        WHERE user_id=%s
        """

        cursor.execute(update_query, (amount, user_id))
        db.commit()

        # Save Transaction
        transaction_query = """
        INSERT INTO transactions
        (user_id, transaction_type, amount, transaction_time)
        VALUES(%s,%s,%s,%s)
        """

        cursor.execute(
            transaction_query,
            (
                user_id,
                "Withdraw",
                amount,
                datetime.now()
            )
        )

        db.commit()

        flash(f"₹{amount} withdrawn successfully.")

        return redirect("/balance")

    return render_template("withdraw.html")

@app.route("/transfer", methods=["GET", "POST"])
def transfer():

    if "user_id" not in session:
        return redirect("/")

    sender_id = session["user_id"]

    if request.method == "POST":

        receiver_id = request.form["receiver_id"]
        amount = float(request.form["amount"])

        # Cannot transfer to yourself
        if sender_id == receiver_id:

            flash("You cannot transfer money to your own account.")

            return render_template("transfer.html")

        # Check receiver exists
        receiver_query = """
        SELECT *
        FROM users
        WHERE user_id=%s
        """

        cursor.execute(receiver_query, (receiver_id,))
        receiver = cursor.fetchone()

        if receiver is None:

            flash("Receiver account not found.")

            return render_template("transfer.html")

        # Get sender balance
        balance_query = """
        SELECT balance
        FROM users
        WHERE user_id=%s
        """

        cursor.execute(balance_query, (sender_id,))
        result = cursor.fetchone()

        balance = result["balance"]

        # Check balance
        if amount > balance:

            flash("Insufficient Balance.")

            return render_template("transfer.html")

        # Deduct sender balance
        deduct_query = """
        UPDATE users
        SET balance = balance - %s
        WHERE user_id=%s
        """

        cursor.execute(
            deduct_query,
            (amount, sender_id)
        )

        # Add receiver balance
        add_query = """
        UPDATE users
        SET balance = balance + %s
        WHERE user_id=%s
        """

        cursor.execute(
            add_query,
            (amount, receiver_id)
        )

        # Save sender transaction
        transaction_query = """
        INSERT INTO transactions
        (user_id, transaction_type, amount, transaction_time)
        VALUES(%s,%s,%s,%s)
        """

        cursor.execute(
            transaction_query,
            (
                sender_id,
                "Transfer",
                amount,
                datetime.now()
            )
        )

        db.commit()

        flash("Money transferred successfully.")

        return redirect("/balance")

    return render_template("transfer.html")

@app.route("/history")
def history():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]

    # Get Current Balance
    balance_query = """
    SELECT balance
    FROM users
    WHERE user_id=%s
    """

    cursor.execute(balance_query, (user_id,))
    balance = cursor.fetchone()["balance"]

    # Get Last 5 Transactions
    transaction_query = """
    SELECT transaction_type,
           amount,
           transaction_time
    FROM transactions
    WHERE user_id=%s
    ORDER BY transaction_time DESC
    LIMIT 5
    """

    cursor.execute(transaction_query, (user_id,))
    transactions = cursor.fetchall()

    return render_template(
        "history.html",
        balance=balance,
        transactions=transactions
    )

@app.route("/pin-change", methods=["GET", "POST"])
def pin_change():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]

    if request.method == "POST":

        current_pin = request.form["current_pin"]
        new_pin = request.form["new_pin"]
        confirm_pin = request.form["confirm_pin"]

        # PIN Validation
        if len(new_pin) != 4 or not new_pin.isdigit():

            flash("PIN must be exactly 4 digits.")

            return render_template("pin_change.html")

        # Get Current PIN
        query = """
        SELECT pin
        FROM users
        WHERE user_id=%s
        """

        cursor.execute(query, (user_id,))
        db_pin = cursor.fetchone()["pin"]

        # Verify Current PIN
        if current_pin != db_pin:

            flash("Current PIN is incorrect.")

            return render_template("pin_change.html")

        # Match PIN
        if new_pin != confirm_pin:

            flash("New PIN and Confirm PIN do not match.")

            return render_template("pin_change.html")

        # Update PIN
        update_query = """
        UPDATE users
        SET pin=%s
        WHERE user_id=%s
        """

        cursor.execute(
            update_query,
            (
                new_pin,
                user_id
            )
        )

        db.commit()

        flash("PIN changed successfully.")

        return redirect("/dashboard")

    return render_template("pin_change.html")