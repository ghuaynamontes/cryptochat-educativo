from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


from models.message import Message  # noqa: E402,F401
from models.user import User  # noqa: E402,F401
