# backend/app/core/crypto.py
import os
from typing import Optional
from cryptography.fernet import Fernet, InvalidToken

FERNET_KEY = os.getenv("FERNET_KEY")  # set this in your .env (base64 urlsafe key)

if not FERNET_KEY:
    # For development only: generate a key and print a warning.
    # PRODUCTION: always set FERNET_KEY in your environment and keep it secret.
    print("WARNING: FERNET_KEY not set. Generating ephemeral key (not for prod).")
    FERNET_KEY = Fernet.generate_key().decode()

fernet = Fernet(FERNET_KEY.encode())


def encrypt_bytes(data: bytes) -> bytes:
    return fernet.encrypt(data)


def decrypt_bytes(token: bytes) -> bytes:
    try:
        return fernet.decrypt(token)
    except InvalidToken:
        raise ValueError("Invalid encrypted data")
