from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models import db
from models.product import Product
import pandas as pd
from flask import send_file
from models.product import Product
from models.sale import Sale
from utils.logger import log_action
from flask_login import current_user
from models.log import Log


products = Blueprint("products", __name__, url_prefix="/products")


@products.route("/")
@login_required
def list_products():
    items = Product.query.all()
    return render_template("products/list.html", products=items)


@products.route("/add", methods=["GET", "POST"])
@login_required
def add_product():
    if request.method == "POST":
        product = Product(
            name=request.form["name"],
            storage=request.form["storage"],
            condition=request.form["condition"],
            buy_price=float(request.form["buy_price"]),
            sell_price=float(request.form["sell_price"]),
            quantity=int(request.form["quantity"])
        )
        
        db.session.add(product)
        log = Log(
           username=current_user.username,
           action=f"Ajout produit : {product.name} {product.storage}"
)
        db.session.add(log)
        db.session.commit()
        log_action(f"Ajout produit : {product.name}")
        flash("Produit ajouté avec succès")
        return redirect(url_for("products.list_products"))

    return render_template("products/add.html")


@products.route("/delete/<int:id>")
@login_required
def delete_product(id):
    product = Product.query.get_or_404(id)

    sale_exists = Sale.query.filter_by(product_id=id).first()

    if sale_exists:
        flash("❌ Impossible de supprimer : ce produit est déjà lié à des ventes.", "danger")
        return redirect(url_for("products.index"))

    # LOG
    log = Log(
        username=current_user.username,
        action=f"Suppression produit : {product.name} {product.storage}"
    )
   
    db.session.add(log)
    db.session.delete(product)
    db.session.commit()

    flash("✅ Produit supprimé avec succès", "success")
    return redirect(url_for("products.index"))




@products.route("/export")
@login_required
def export_products():
    products = Product.query.all()
    
    # Convertir en DataFrame
    df = pd.DataFrame([{
        "Nom": p.name,
        "Stock": p.quantity,
        "Stockage": p.storage,
        "Condition": p.condition,
        "Prix d'achat": p.buy_price,
        "Prix de vente": p.sell_price
    } for p in products])
    
    # Sauvegarder en Excel
    file_path = "exports/products.xlsx"
    df.to_excel(file_path, index=False)
    
    return send_file(file_path, as_attachment=True)