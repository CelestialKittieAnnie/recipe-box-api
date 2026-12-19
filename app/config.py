# 2 environment-dependent values (DEBUG, DATABASE) + TESTING flag configured across environments


class Config:
    DEBUG = False
    TESTING = False
    DATABASE = "recipes.db"


class DevelopmentConfig(Config):
    DEBUG = True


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
