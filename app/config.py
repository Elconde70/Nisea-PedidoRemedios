import os


class BaseConfig:
    APP_NAME = os.getenv("APP_NAME", "Pedido de Medicamentos")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    TESTING = False
    DEBUG = False
    TEMPLATES_AUTO_RELOAD = False
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///medicamentos.sqlite")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    TEMPLATES_AUTO_RELOAD = True


class TestingConfig(BaseConfig):
    TESTING = True
    SECRET_KEY = "testing-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(BaseConfig):
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = True


CONFIGS = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(config_name=None):
    name = (config_name or os.getenv("APP_CONFIG") or os.getenv("FLASK_ENV") or "development").lower()
    return CONFIGS.get(name, DevelopmentConfig)
