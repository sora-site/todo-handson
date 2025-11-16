"""
Integration tests for the complete API workflow
Tests the full user journey: register -> login -> CRUD operations
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app import models

# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


# Override the database dependency
app.dependency_overrides[get_db] = override_get_db

# Create test client
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop after"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


class TestIntegrationFlow:
    """Test the complete integration flow"""

    def test_complete_user_journey(self):
        """Test complete user journey from registration to todo management"""

        # ========================================
        # 1. User Registration
        # ========================================
        register_data = {
            "email": "testuser@example.com",
            "username": "testuser",
            "password": "SecurePass123!",
            "full_name": "Test User"
        }

        response = client.post("/api/v1/auth/register", json=register_data)
        assert response.status_code == 201, f"Registration failed: {response.json()}"
        user_data = response.json()
        assert user_data["email"] == register_data["email"]
        assert user_data["username"] == register_data["username"]
        assert "id" in user_data
        print("✓ User registration successful")

        # ========================================
        # 2. User Login
        # ========================================
        login_data = {
            "username": register_data["email"],  # OAuth2 uses 'username' field
            "password": register_data["password"]
        }

        response = client.post(
            "/api/v1/auth/login",
            data=login_data,  # Use form data for OAuth2
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 200, f"Login failed: {response.json()}"
        token_data = response.json()
        assert "access_token" in token_data
        assert token_data["token_type"] == "bearer"

        access_token = token_data["access_token"]
        auth_headers = {"Authorization": f"Bearer {access_token}"}
        print("✓ User login successful")

        # ========================================
        # 3. Get Current User
        # ========================================
        response = client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        current_user = response.json()
        assert current_user["email"] == register_data["email"]
        print("✓ Get current user successful")

        # ========================================
        # 4. Create Category
        # ========================================
        category_data = {
            "name": "Work",
            "color": "#FF5733"
        }

        response = client.post(
            "/api/v1/categories/",
            json=category_data,
            headers=auth_headers
        )
        assert response.status_code == 201
        category = response.json()
        assert category["name"] == category_data["name"]
        category_id = category["id"]
        print("✓ Category creation successful")

        # ========================================
        # 5. Create Todo
        # ========================================
        todo_data = {
            "title": "Complete integration tests",
            "description": "Write comprehensive integration tests for the API",
            "completed": False,
            "category_id": category_id
        }

        response = client.post(
            "/api/v1/todos/",
            json=todo_data,
            headers=auth_headers
        )
        assert response.status_code == 201
        todo = response.json()
        assert todo["title"] == todo_data["title"]
        assert todo["completed"] == False
        todo_id = todo["id"]
        print("✓ Todo creation successful")

        # ========================================
        # 6. Get All Todos
        # ========================================
        response = client.get("/api/v1/todos/", headers=auth_headers)
        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 1
        assert todos[0]["id"] == todo_id
        print("✓ Get all todos successful")

        # ========================================
        # 7. Get Single Todo
        # ========================================
        response = client.get(f"/api/v1/todos/{todo_id}", headers=auth_headers)
        assert response.status_code == 200
        todo = response.json()
        assert todo["title"] == todo_data["title"]
        print("✓ Get single todo successful")

        # ========================================
        # 8. Update Todo
        # ========================================
        update_data = {
            "title": "Complete integration tests - Updated",
            "completed": True
        }

        response = client.put(
            f"/api/v1/todos/{todo_id}",
            json=update_data,
            headers=auth_headers
        )
        assert response.status_code == 200
        updated_todo = response.json()
        assert updated_todo["title"] == update_data["title"]
        assert updated_todo["completed"] == True
        print("✓ Todo update successful")

        # ========================================
        # 9. Get Todo Stats
        # ========================================
        response = client.get("/api/v1/todos/stats/count", headers=auth_headers)
        assert response.status_code == 200
        stats = response.json()
        assert stats["total"] == 1
        assert stats["completed"] == 1
        assert stats["pending"] == 0
        print("✓ Todo stats successful")

        # ========================================
        # 10. Filter Todos by Completion Status
        # ========================================
        response = client.get(
            "/api/v1/todos/?completed=true",
            headers=auth_headers
        )
        assert response.status_code == 200
        completed_todos = response.json()
        assert len(completed_todos) == 1
        print("✓ Todo filtering successful")

        # ========================================
        # 11. Delete Todo
        # ========================================
        response = client.delete(f"/api/v1/todos/{todo_id}", headers=auth_headers)
        assert response.status_code == 204
        print("✓ Todo deletion successful")

        # Verify deletion
        response = client.get(f"/api/v1/todos/{todo_id}", headers=auth_headers)
        assert response.status_code == 404
        print("✓ Todo deletion verified")

        # ========================================
        # 12. Delete Category
        # ========================================
        response = client.delete(
            f"/api/v1/categories/{category_id}",
            headers=auth_headers
        )
        assert response.status_code == 204
        print("✓ Category deletion successful")

        print("\n✓ All integration tests passed!")

    def test_authentication_errors(self):
        """Test authentication error handling"""

        # Test accessing protected endpoint without token
        response = client.get("/api/v1/todos/")
        assert response.status_code == 401
        print("✓ Unauthorized access blocked")

        # Test invalid credentials
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "invalid@example.com", "password": "wrong"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 401
        print("✓ Invalid credentials rejected")

    def test_duplicate_registration(self):
        """Test duplicate user registration"""

        user_data = {
            "email": "duplicate@example.com",
            "username": "duplicate",
            "password": "SecurePass123!",
            "full_name": "Duplicate User"
        }

        # First registration should succeed
        response = client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == 201

        # Second registration with same email should fail
        response = client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()
        print("✓ Duplicate email registration blocked")

    def test_validation_errors(self):
        """Test input validation"""

        # Test invalid email format
        response = client.post("/api/v1/auth/register", json={
            "email": "invalid-email",
            "username": "testuser",
            "password": "password123",
            "full_name": "Test User"
        })
        assert response.status_code == 422
        print("✓ Invalid email format rejected")

        # Test short password
        response = client.post("/api/v1/auth/register", json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "short",
            "full_name": "Test User"
        })
        assert response.status_code == 422
        print("✓ Short password rejected")


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "-s"])
