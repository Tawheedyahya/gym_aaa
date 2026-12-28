from cryptography.fernet import Fernet

from app.core.config.config import global_settings


def _fernet() -> Fernet:
    key = global_settings.PAYMENT_ENC_KEY
    if not key:
        raise RuntimeError("PAYMENT_ENC_KEY is not set")
    return Fernet(key)


def encrypt(value: str) -> str:
    return _fernet().encrypt(value.encode()).decode()


def decrypt(value: str) -> str:
    return _fernet().decrypt(value.encode()).decode()