"""Authentication utilities for recipe-box-api."""

from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(plaintext_password: str) -> str:
    return generate_password_hash(plaintext_password)


def verify_password(stored_hash: str, candidate_password: str) -> bool:
    return check_password_hash(stored_hash, candidate_password)
