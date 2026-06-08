from __future__ import annotations

import os
from pathlib import Path

from flask import Flask
from flask_migrate import Migrate
from flask_socketio import SocketIO
from sqlalchemy import text

from config import DevelopmentConfig, config_by_name
from models import db
from routes.api import api_bp
from routes.main import main_bp
from sockets.chat_events import register_chat_events


socketio = SocketIO(cors_allowed_origins="*", async_mode="threading")
migrate = Migrate()


def _prepare_sqlite_path(app: Flask) -> None:
    database_uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if not database_uri.startswith("sqlite:///") or database_uri == "sqlite:///:memory:":
        return

    database_path = Path(database_uri.replace("sqlite:///", "", 1))
    database_path.parent.mkdir(parents=True, exist_ok=True)


def _ensure_sqlite_history_columns(app: Flask) -> None:
    database_uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if not database_uri.startswith("sqlite:///") or database_uri == "sqlite:///:memory:":
        return

    with db.engine.connect() as connection:
        table_exists = connection.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='messages'")
        ).fetchone()
        if not table_exists:
            return

        columns = {
            row[1]
            for row in connection.execute(text("PRAGMA table_info(messages)")).fetchall()
        }
        if "sender" not in columns:
            connection.execute(
                text("ALTER TABLE messages ADD COLUMN sender VARCHAR(80) NOT NULL DEFAULT 'Sistema'")
            )
        if "recipient" not in columns:
            connection.execute(
                text("ALTER TABLE messages ADD COLUMN recipient VARCHAR(80) NOT NULL DEFAULT 'Laboratorio'")
            )
        connection.commit()


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)
    selected_config = config_name or os.environ.get("FLASK_CONFIG", "development")
    app.config.from_object(config_by_name.get(selected_config, DevelopmentConfig))
    _prepare_sqlite_path(app)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    socketio.init_app(app)
    register_chat_events(socketio)

    if app.config.get("AUTO_CREATE_DB"):
        with app.app_context():
            db.create_all()
            _ensure_sqlite_history_columns(app)

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    socketio.run(
        app,
        host="127.0.0.1",
        port=port,
        debug=app.config["DEBUG"],
        allow_unsafe_werkzeug=True,
        use_reloader=False,
    )
