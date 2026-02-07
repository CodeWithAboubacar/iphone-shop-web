from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from models.user import User
from models.product import Product
from models.customer import Customer
from models.sale import Sale
from models.log import Log

