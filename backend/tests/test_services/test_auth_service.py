"""Tests for authentication service functions."""

import pytest
from datetime import datetime, timedelta
from jose import jwt

from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.config import settings


def test_hash_password():
    """Test that password is hashed and not plaintext."""
    password = "MySecurePassword123!"
    hashed = get_password_hash(password)

    # Hash should be different from original password
    assert hashed != password

    # Hash should be a string
    assert isinstance(hashed, str)

    # Hash should be of expected bcrypt length
    assert len(hashed) > 50


def test_hash_password_different_hashes():
    """Test that same password produces different hashes (salt)."""
    password = "MySecurePassword123!"
    hash1 = get_password_hash(password)
    hash2 = get_password_hash(password)

    # Different hashes due to different salts
    assert hash1 != hash2


def test_verify_password_correct():
    """Test that correct password verifies successfully."""
    password = "MySecurePassword123!"
    hashed = get_password_hash(password)

    assert verify_password(password, hashed) is True


def test_verify_password_wrong():
    """Test that wrong password fails verification."""
    password = "MySecurePassword123!"
    wrong_password = "WrongPassword123!"
    hashed = get_password_hash(password)

    assert verify_password(wrong_password, hashed) is False


def test_verify_password_empty():
    """Test that empty password fails verification."""
    password = "MySecurePassword123!"
    hashed = get_password_hash(password)

    assert verify_password("", hashed) is False


def test_create_access_token():
    """Test creating a valid JWT access token."""
    data = {"sub": 123}
    token = create_access_token(data)

    # Token should be a string
    assert isinstance(token, str)

    # Token should have 3 parts (header.payload.signature)
    assert len(token.split(".")) == 3

    # Decode and verify token
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    assert payload["sub"] == 123
    assert payload["type"] == "access"
    assert "exp" in payload


def test_create_access_token_expiration():
    """Test that access token has correct expiration."""
    data = {"sub": 123}
    token = create_access_token(data)

    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    exp_timestamp = payload["exp"]
    exp_datetime = datetime.utcfromtimestamp(exp_timestamp)

    # Should expire in approximately access_token_expire_minutes
    expected_exp = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    time_diff = abs((exp_datetime - expected_exp).total_seconds())

    # Allow 5 seconds difference for test execution time
    assert time_diff < 5


def test_create_access_token_custom_expiration():
    """Test creating access token with custom expiration."""
    data = {"sub": 123}
    custom_delta = timedelta(minutes=60)
    token = create_access_token(data, expires_delta=custom_delta)

    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    exp_timestamp = payload["exp"]
    exp_datetime = datetime.utcfromtimestamp(exp_timestamp)

    expected_exp = datetime.utcnow() + custom_delta
    time_diff = abs((exp_datetime - expected_exp).total_seconds())

    assert time_diff < 5


def test_create_refresh_token():
    """Test creating a valid JWT refresh token."""
    data = {"sub": 123}
    token = create_refresh_token(data)

    # Token should be a string
    assert isinstance(token, str)

    # Token should have 3 parts
    assert len(token.split(".")) == 3

    # Decode and verify token
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    assert payload["sub"] == 123
    assert payload["type"] == "refresh"
    assert "exp" in payload


def test_create_refresh_token_expiration():
    """Test that refresh token has correct expiration."""
    data = {"sub": 123}
    token = create_refresh_token(data)

    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    exp_timestamp = payload["exp"]
    exp_datetime = datetime.utcfromtimestamp(exp_timestamp)

    # Should expire in approximately refresh_token_expire_days
    expected_exp = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
    time_diff = abs((exp_datetime - expected_exp).total_seconds())

    # Allow 5 seconds difference
    assert time_diff < 5


def test_decode_token_valid():
    """Test decoding a valid token."""
    data = {"sub": 123, "email": "test@example.com"}
    token = create_access_token(data)

    payload = decode_token(token)

    assert payload is not None
    assert payload["sub"] == 123
    assert payload["type"] == "access"


def test_decode_token_invalid():
    """Test decoding an invalid token returns None."""
    invalid_token = "invalid.token.here"

    payload = decode_token(invalid_token)

    assert payload is None


def test_decode_token_expired():
    """Test decoding an expired token returns None."""
    data = {"sub": 123}
    # Create token that expires immediately
    token = create_access_token(data, expires_delta=timedelta(seconds=-1))

    payload = decode_token(token)

    assert payload is None


def test_decode_token_wrong_secret():
    """Test that token signed with different secret cannot be decoded."""
    data = {"sub": 123}
    # Create token with different secret
    wrong_token = jwt.encode(data, "wrong-secret-key", algorithm=settings.algorithm)

    payload = decode_token(wrong_token)

    assert payload is None


def test_token_types_are_different():
    """Test that access and refresh tokens have different types."""
    data = {"sub": 123}
    access_token = create_access_token(data)
    refresh_token = create_refresh_token(data)

    access_payload = jwt.decode(access_token, settings.secret_key, algorithms=[settings.algorithm])
    refresh_payload = jwt.decode(refresh_token, settings.secret_key, algorithms=[settings.algorithm])

    assert access_payload["type"] == "access"
    assert refresh_payload["type"] == "refresh"
    assert access_payload["type"] != refresh_payload["type"]
