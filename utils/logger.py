from models import db
from models.log import Log
from flask_login import current_user

def log_action(action):
    try:
        log = Log(
            user=current_user.username,
            action=action
        )
        db.session.add(log)
        db.session.commit()
    except:
        db.session.rollback()
