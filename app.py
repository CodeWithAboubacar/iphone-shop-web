from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db
from models.user import User
from flask_login import login_required
from flask import redirect, url_for
from routes.logs import logs




login_manager = LoginManager()
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))



def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from routes.auth import auth
    app.register_blueprint(auth)
    
    from routes.products import products
    app.register_blueprint(products)

    from routes.sales import sales
    app.register_blueprint(sales)

    from routes.dashboard import dashboard
    app.register_blueprint(dashboard)

    app.register_blueprint(logs)


    @app.route("/")
    @login_required
    def home():
        return redirect(url_for("dashboard.index"))


    with app.app_context():
        db.create_all()

    return app

if __name__ == "__main__":
    app = create_app()
    app.run()
