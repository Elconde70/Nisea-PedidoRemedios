from flask import Flask, render_template

from .config import get_config
from .extensions import db, migrate
from .routes.api import api_bp
from .routes.main import main_bp


def create_app(config_name=None, config_overrides=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(get_config(config_name))
    if config_overrides:
        app.config.update(config_overrides)

    register_extensions(app)
    register_blueprints(app)
    register_error_handlers(app)

    return app


def register_extensions(app):
    db.init_app(app)
    migrate.init_app(app, db)

    from . import models  # noqa: F401


def register_blueprints(app):
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)


def register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "errors/404.html",
            title="Pagina no encontrada",
        ), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template(
            "errors/500.html",
            title="Error interno",
        ), 500
