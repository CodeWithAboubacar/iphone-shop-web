from flask import Blueprint, render_template, send_file
from flask_login import login_required
from models.log import Log
import pandas as pd


logs = Blueprint("logs", __name__, url_prefix="/logs")

@logs.route("/")
@login_required
def index():
    items = Log.query.order_by(Log.date.desc()).all()
    return render_template("logs/list.html", logs=items)

@logs.route("/export")
@login_required
def export_logs():
    logs_data = Log.query.order_by(Log.date.desc()).all()

    df = pd.DataFrame([{
        "Utilisateur": l.username,
        "Action": l.action,
        "Date": l.date.strftime("%d/%m/%Y %H:%M")
    } for l in logs_data])

    file_path = "exports/logs.xlsx"
    df.to_excel(file_path, index=False)

    return send_file(file_path, as_attachment=True)
