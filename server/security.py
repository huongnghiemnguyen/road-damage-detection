"""Mật khẩu, phiên đăng nhập và phân quyền. Chỉ dùng thư viện chuẩn của Python."""
from __future__ import annotations

import base64
import hashlib
import hmac
import re
import secrets

# scrypt: N=2^14, r=8, p=1 (khuyến nghị OWASP cho scrypt), muối 16 byte, khoá 32 byte.
_N, _R, _P, _DKLEN = 2 ** 14, 8, 1, 32
PASSWORD_MIN = 10
USERNAME_RE = re.compile(r"^[a-z0-9._-]{3,32}$")

ROLES = {
    "quan_tri": "Quản trị",
    "dieu_phoi": "Điều phối",
    "nguoi_xem": "Người xem",
}
# Quyền kiểm tra ở máy chủ cho từng API. Giao diện chỉ ẩn/hiện theo bảng này, không quyết định quyền.
PERMISSIONS = {
    "quan_tri": {"view", "review", "status", "notify", "config", "users", "log"},
    "dieu_phoi": {"view", "review", "status", "notify"},
    "nguoi_xem": {"view"},
}


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=_N, r=_R, p=_P, dklen=_DKLEN)
    return "scrypt${}${}${}${}${}".format(_N, _R, _P, base64.b64encode(salt).decode(), base64.b64encode(dk).decode())


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, n, r, p, salt_b64, dk_b64 = stored.split("$")
        if algo != "scrypt":
            return False
        salt, expected = base64.b64decode(salt_b64), base64.b64decode(dk_b64)
        dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=int(n), r=int(r), p=int(p), dklen=len(expected))
        return hmac.compare_digest(dk, expected)
    except (ValueError, TypeError):
        return False


# Băm giả để thời gian trả lời giống nhau khi tên đăng nhập không tồn tại (tránh dò tên tài khoản).
DUMMY_HASH = hash_password(secrets.token_urlsafe(16))


def password_problem(password: str) -> str | None:
    if not isinstance(password, str) or len(password) < PASSWORD_MIN:
        return f"Mật khẩu cần ít nhất {PASSWORD_MIN} ký tự."
    if len(password) > 128:
        return "Mật khẩu tối đa 128 ký tự."
    if password.isdigit() or password.isalpha():
        return "Mật khẩu cần có cả chữ và số hoặc ký tự đặc biệt."
    return None


def new_token() -> str:
    return secrets.token_urlsafe(32)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def generate_password() -> str:
    alphabet = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(14))
        if any(c.isdigit() for c in pw) and any(c.isalpha() for c in pw):
            return pw


def can(role: str, perm: str) -> bool:
    return perm in PERMISSIONS.get(role, set())
