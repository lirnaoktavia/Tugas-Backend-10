import logging
import os

from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.models.pertanian_models import db
from app.routes.lahan_routes import lahan_bp
from app.routes.petani_routes import petani_bp
from app.routes.tanaman_routes import tanaman_bp
from app.routes.validation_routes import val_bp  # [BARU Pertemuan 10]
from app.utils.error_handlers import register_error_handlers  # [BARU Pertemuan 10]


def configure_logging():
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler("logs/app_error.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


def create_app():
    configure_logging()
    app = Flask(__name__)
    app.config.from_object(Config)

    # Aktifkan CORS agar permintaan fetch() dari Live Server diizinkan
    CORS(app)
    db.init_app(app)

    # Registrasi seluruh Blueprint (Pertanian & Pertemuan 10)
    app.register_blueprint(petani_bp)
    app.register_blueprint(lahan_bp)
    app.register_blueprint(tanaman_bp)
    app.register_blueprint(val_bp)

    # Aktifkan Global Error Handlers (400, 404, 405, 500) secara terpusat
    register_error_handlers(app)

    with app.app_context():
        db.create_all()
        app.config["MYSQL_ACTIVE"] = True

    return app
