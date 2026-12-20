import os

from dotenv import load_dotenv

load_dotenv()


class GatewayConfig:
    USERS_SERVICE_URL = os.environ.get("USERS_SERVICE_URL", "http://127.0.0.1:5001")
    RECIPES_SERVICE_URL = os.environ.get("RECIPES_SERVICE_URL", "http://127.0.0.1:5002")
    INTERNAL_SERVICE_TOKEN = os.environ["INTERNAL_SERVICE_TOKEN"]
    REQUEST_TIMEOUT = 2.0
