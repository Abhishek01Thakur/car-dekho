"""Unit tests for password hashing and JWT issuance/verification."""

from __future__ import annotations

import uuid

from app.core import security as s


def test_password_hash_roundtrip():
    h = s.hash_password("s3cret-passphrase")
    assert h != "s3cret-passphrase"
    assert s.verify_password("s3cret-passphrase", h)
    assert not s.verify_password("wrong", h)


def test_verify_handles_bad_hash():
    assert s.verify_password("anything", "not-a-bcrypt-hash") is False


def test_access_and_refresh_tokens_are_typed():
    uid = uuid.uuid4()
    access = s.create_access_token(uid)
    refresh = s.create_refresh_token(uid)

    assert s.decode_token(access, "access")["sub"] == str(uid)
    assert s.decode_token(refresh, "refresh")["sub"] == str(uid)
    # Cross-type use is rejected.
    assert s.decode_token(access, "refresh") is None
    assert s.decode_token(refresh, "access") is None


def test_garbage_token_rejected():
    assert s.decode_token("not.a.jwt", "access") is None


def test_refresh_token_hash_is_stable_and_opaque():
    token = s.create_refresh_token(uuid.uuid4())
    h1 = s.hash_refresh_token(token)
    h2 = s.hash_refresh_token(token)
    assert h1 == h2
    assert token not in h1  # raw token not recoverable from the stored hash
