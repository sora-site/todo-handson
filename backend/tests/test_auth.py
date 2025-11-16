"""
Unit tests for authentication module
"""
import pytest
from datetime import timedelta
from jose import jwt

from app.auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    get_current_user,
)
from app.security import settings


class TestPasswordHashing:
    """Test password hashing functions"""

    def test_password_hashing(self):
        """Test that password hashing works correctly"""
        password = "TestPassword123!"
        hashed = get_password_hash(password)

        # Hash should not equal plain password
        assert hashed != password

        # Should be able to verify the password
        assert verify_password(password, hashed)

    def test_wrong_password_fails(self):
        """Test that wrong password doesn't verify"""
        password = "CorrectPassword123!"
        wrong_password = "WrongPassword123!"
        hashed = get_password_hash(password)

        assert not verify_password(wrong_password, hashed)

    def test_different_hashes_for_same_password(self):
        """Test that same password generates different hashes (salt)"""
        password = "TestPassword123!"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)

        # Hashes should be different due to salt
        assert hash1 != hash2

        # But both should verify
        assert verify_password(password, hash1)
        assert verify_password(password, hash2)


class TestJWTToken:
    """Test JWT token creation and validation"""

    def test_create_access_token(self):
        """Test creating an access token"""
        data = {"sub": "testuser@example.com", "user_id": 1}
        token = create_access_token(data)

        # Token should be a string
        assert isinstance(token, str)

        # Should be able to decode the token
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        assert payload["sub"] == data["sub"]
        assert payload["user_id"] == data["user_id"]
        assert "exp" in payload  # Expiration should be set

    def test_create_access_token_with_expiration(self):
        """Test creating token with custom expiration"""
        data = {"sub": "testuser@example.com"}
        expires_delta = timedelta(minutes=30)
        token = create_access_token(data, expires_delta=expires_delta)

        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        assert "exp" in payload

    def test_token_contains_all_data(self):
        """Test that token contains all provided data"""
        data = {
            "sub": "testuser@example.com",
            "user_id": 123,
            "username": "testuser"
        }
        token = create_access_token(data)

        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        for key, value in data.items():
            assert payload[key] == value


class TestInputValidation:
    """Test input validation edge cases"""

    def test_empty_password(self):
        """Test that empty password creates hash (even though it shouldn't pass validation)"""
        # Note: This should be caught by Pydantic validation before reaching here
        empty_password = ""
        hashed = get_password_hash(empty_password)
        assert verify_password(empty_password, hashed)

    def test_long_password(self):
        """Test handling of very long passwords"""
        long_password = "a" * 1000
        hashed = get_password_hash(long_password)
        assert verify_password(long_password, hashed)

    def test_special_characters_in_password(self):
        """Test passwords with special characters"""
        special_password = "P@ssw0rd!#$%^&*()_+-=[]{}|;:',.<>?/~`"
        hashed = get_password_hash(special_password)
        assert verify_password(special_password, hashed)

    def test_unicode_password(self):
        """Test passwords with unicode characters"""
        unicode_password = "パスワード123!مرحبا"
        hashed = get_password_hash(unicode_password)
        assert verify_password(unicode_password, hashed)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
