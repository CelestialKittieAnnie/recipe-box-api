import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    JWT_SECRET = os.environ["JWT_SECRET"]
    DATABASE = os.environ["DATABASE_PATH"]
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.abspath(os.environ['DATABASE_PATH'])}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
    TESTING = False


class DevelopmentConfig(Config):
    pass


class TestingConfig(Config):
    TESTING = True
    DATABASE = "test_recipes.db"


class ProductionConfig(Config):
    DEBUG = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
