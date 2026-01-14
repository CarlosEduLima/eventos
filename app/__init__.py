import os
from dotenv import load_dotenv
from flask import Flask

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, "..", ".env"))

from .extensions import db, mail, migrate
from .config import Config
from .concursos.azeite import azeite_bp
from .concursos.cachaca import cachaca_bp
from .core import core_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(core_bp)
    # Registra os concursos
    app.register_blueprint(azeite_bp, url_prefix="/azeite")
    app.register_blueprint(cachaca_bp, url_prefix="/cachaca")
    # Opcional: criar tabelas automaticamente em DEV
    if os.getenv("FLASK_ENV") == "development":
        with app.app_context():
            db.create_all()

    return app