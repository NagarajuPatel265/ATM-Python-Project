from flask import Flask,render_template
app = Flask(__name__)
app.secret_key = "atm_secret_key"
from routes.auth import *
from routes.dashboard import *
from routes.transactions import *
from routes.profile import *
if __name__ == "__main__":
    app.run(debug=True)