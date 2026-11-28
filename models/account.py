"""Lớp Account và các hàm băm mật khẩu."""
import hashlib
import hmac
import os
from datetime import datetime
from typing import Optional

import config


def hash_password(password: str, salt: Optional[bytes] = None) -> tuple:
    """Trả về (salt_hex, hash_hex) bằng PBKDF2-HMAC-SHA256."""
    salt = salt if salt is not None else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt,
                                 config.PBKDF2_ITERATIONS)
    return salt.hex(), digest.hex()


def verify_password(password: str, salt_hex: str, hash_hex: str) -> bool:
    _, digest = hash_password(password, bytes.fromhex(salt_hex))
    return hmac.compare_digest(digest, hash_hex)


class Account:
    def __init__(self, username: str, salt: str, password_hash: str,
                 role: str = config.ROLE_USER, created_at: Optional[str] = None):
        if role not in (config.ROLE_ADMIN, config.ROLE_USER):
            raise ValueError(f"Vai trò không hợp lệ: {role!r}")
        self.username = username
        self._salt = salt
        self._password_hash = password_hash
        self.role = role
        self.created_at = created_at or datetime.now().strftime(config.DATETIME_FMT)

    @classmethod
    def create(cls, username: str, password: str, role: str = config.ROLE_USER) -> "Account":
        salt, pw_hash = hash_password(password)
        return cls(username, salt, pw_hash, role)

    @property
    def is_admin(self) -> bool:
        return self.role == config.ROLE_ADMIN

    @property
    def role_label(self) -> str:
        return config.ROLE_LABELS[self.role]

    def check_password(self, password: str) -> bool:
        return verify_password(password, self._salt, self._password_hash)

    def set_password(self, password: str) -> None:
        self._salt, self._password_hash = hash_password(password)

    def to_dict(self) -> dict:
        return {"username": self.username, "salt": self._salt,
                "password_hash": self._password_hash, "role": self.role,
                "created_at": self.created_at}

    @classmethod
    def from_dict(cls, data: dict) -> "Account":
        return cls(data["username"], data["salt"], data["password_hash"],
                   data.get("role", config.ROLE_USER), data.get("created_at"))
