from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required
from models import db
from models.log import Log
from models.product import Product
from models.sale import Sale
from flask import render_template, send_file
from weasyprint import HTML
from models.sale import Sale
import pandas as pd

sales = Blueprint("sales", __name__, url_prefix="/sales")


@sales.route("/")
@login_required
def list_sales():
    items = Sale.query.order_by(Sale.date.desc()).all()
    return render_template("sales/list.html", sales=items)


@sales.route("/add", methods=["GET", "POST"])
@login_required
def add_sale():
    products = Product.query.all()

    if request.method == "POST":
        product_id = int(request.form["product_id"])
        qty = int(request.form["quantity"])

        product = Product.query.get(product_id)

        if product.quantity < qty:
            flash("Stock insuffisant")
            return redirect(url_for("sales.add_sale"))

        total = product.sell_price * qty
        profit = (product.sell_price - product.buy_price) * qty

        sale = Sale(
            product_id=product_id,
            quantity=qty,
            total_price=total,
            profit=profit
        )

        product.quantity -= qty

        db.session.add(sale)
        log = Log(
    username=current_user.username,
    action=f"Nouvelle vente : {product.name} x {qty}"
)
        db.session.add(log)
        db.session.commit()

        flash("Vente enregistrée")
        return redirect(url_for("sales.list_sales"))

    return render_template("sales/add.html", products=products)

@sales.route("/export")
@login_required
def export_sales():
    items = Sale.query.order_by(Sale.date.desc()).all()

    df = pd.DataFrame([{
        "Date": s.date.strftime("%d/%m/%Y %H:%M"),
        "Produit": f"{s.product.name} {s.product.storage}",
        "Quantité": s.quantity,
        "Total": s.total_price,
        "Bénéfice": s.profit
    } for s in items])

    file_path = "exports/ventes.xlsx"
    df.to_excel(file_path, index=False)

    return send_file(file_path, as_attachment=True)


@sales.route("/invoice/<int:id>")
@login_required
def generate_invoice(id):
    sale = Sale.query.get_or_404(id)
    
    # Générer PDF
    pdf_file = f"factures/facture_{sale.id}.pdf"
    HTML(string=render_template("invoice.html", sale=sale)).write_pdf(pdf_file)
    
    return send_file(pdf_file, as_attachment=True)