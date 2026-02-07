from flask import Blueprint, render_template
from flask_login import login_required
from models.product import Product
from models.sale import Sale
from models import db
from sqlalchemy import func

dashboard = Blueprint("dashboard", __name__, url_prefix="/dashboard")

@dashboard.route("/")
@login_required
def index():
    # Stats générales
    total_sales = Sale.query.count()
    total_revenue = db.session.query(func.sum(Sale.total_price)).scalar() or 0
    total_profit = db.session.query(func.sum(Sale.profit)).scalar() or 0
    low_stock = Product.query.filter(Product.quantity <= 2).all()

    # Données pour Chart.js : ventes par produit
    products = Product.query.all()
    chart_labels = [p.name + " " + p.storage for p in products]
    chart_data = [sum(s.quantity for s in Sale.query.filter_by(product_id=p.id)) for p in products]

    return render_template(
        "dashboard.html",
        total_sales=total_sales,
        total_revenue=total_revenue,
        total_profit=total_profit,
        low_stock=low_stock,
        chart_labels=chart_labels,
        chart_data=chart_data
    )
