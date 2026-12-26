import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.core import security


def test_password_hash_verify():
    h = security.get_password_hash("rahasia123")
    assert security.verify_password("rahasia123", h)
    assert not security.verify_password("salah", h)


def test_jwt_roundtrip():
    token = security.create_access_token({"sub": "admin", "role": "admin"})
    payload = security.decode_token(token)
    assert payload is not None
    assert payload["sub"] == "admin"
    assert security.decode_token("invalid.token.value") is None
