import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="2605",
    database="atm_System"
)

cursor = db.cursor(dictionary=True)