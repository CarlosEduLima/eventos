from . import core_bp
from flask import render_template

@core_bp.route("/")
def index():
    return render_template("home.html")
