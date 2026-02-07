from models import db
from datetime import datetime

class Log(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user = db.Column(db.String(100))
    username = db.Column(db.String(100), nullable=False)
    action = db.Column(db.String(255))
    date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Log {self.username} {self.action}>"
