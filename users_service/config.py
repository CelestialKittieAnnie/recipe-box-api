import os

from dotenv import load_dotenv

load_dotenv()


class UsersConfig:
    JWT_SECRET = os.environ["JWT_SECRET"]
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.abspath('users_service/users.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
