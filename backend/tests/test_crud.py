"""
Unit tests for CRUD operations
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app import crud, schemas, models
from app.auth import get_password_hash


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_user(db):
    """Create a test user"""
    user_data = schemas.UserCreate(
        email="testuser@example.com",
        username="testuser",
        password="TestPassword123!",
        full_name="Test User"
    )
    hashed_password = get_password_hash(user_data.password)
    user = crud.create_user(db, user_data, hashed_password)
    return user


@pytest.fixture
def test_category(db, test_user):
    """Create a test category"""
    category_data = schemas.CategoryCreate(
        name="Work",
        color="#FF5733"
    )
    category = crud.create_category(db, category_data, test_user.id)
    return category


class TestUserCRUD:
    """Test user CRUD operations"""

    def test_create_user(self, db):
        """Test creating a user"""
        user_data = schemas.UserCreate(
            email="newuser@example.com",
            username="newuser",
            password="Password123!",
            full_name="New User"
        )
        hashed_password = get_password_hash(user_data.password)
        user = crud.create_user(db, user_data, hashed_password)

        assert user.email == user_data.email
        assert user.username == user_data.username
        assert user.is_active is True
        assert user.id is not None

    def test_get_user_by_email(self, db, test_user):
        """Test getting user by email"""
        user = crud.get_user_by_email(db, test_user.email)

        assert user is not None
        assert user.email == test_user.email
        assert user.username == test_user.username

    def test_get_user_by_username(self, db, test_user):
        """Test getting user by username"""
        user = crud.get_user_by_username(db, test_user.username)

        assert user is not None
        assert user.username == test_user.username
        assert user.email == test_user.email

    def test_get_nonexistent_user(self, db):
        """Test getting a user that doesn't exist"""
        user = crud.get_user_by_email(db, "nonexistent@example.com")
        assert user is None


class TestTodoCRUD:
    """Test todo CRUD operations"""

    def test_create_todo(self, db, test_user):
        """Test creating a todo"""
        todo_data = schemas.TodoCreate(
            title="Test Todo",
            description="Test Description",
            completed=False
        )
        todo = crud.create_todo(db, todo_data, test_user.id)

        assert todo.title == todo_data.title
        assert todo.description == todo_data.description
        assert todo.completed is False
        assert todo.user_id == test_user.id
        assert todo.id is not None

    def test_create_todo_with_category(self, db, test_user, test_category):
        """Test creating a todo with a category"""
        todo_data = schemas.TodoCreate(
            title="Categorized Todo",
            description="Has a category",
            completed=False,
            category_id=test_category.id
        )
        todo = crud.create_todo(db, todo_data, test_user.id)

        assert todo.category_id == test_category.id
        assert todo.category.name == test_category.name

    def test_get_todos(self, db, test_user):
        """Test getting todos for a user"""
        # Create multiple todos
        for i in range(5):
            todo_data = schemas.TodoCreate(
                title=f"Todo {i}",
                description=f"Description {i}",
                completed=i % 2 == 0  # Alternate completed status
            )
            crud.create_todo(db, todo_data, test_user.id)

        # Get all todos
        todos = crud.get_todos(db, test_user.id)
        assert len(todos) == 5

        # Get with pagination
        todos_limited = crud.get_todos(db, test_user.id, skip=2, limit=2)
        assert len(todos_limited) == 2

    def test_filter_todos_by_completion(self, db, test_user):
        """Test filtering todos by completion status"""
        # Create completed and incomplete todos
        for i in range(6):
            todo_data = schemas.TodoCreate(
                title=f"Todo {i}",
                description=f"Description {i}",
                completed=i < 3  # First 3 completed, last 3 not
            )
            crud.create_todo(db, todo_data, test_user.id)

        # Get completed todos
        completed_todos = crud.get_todos(db, test_user.id, completed=True)
        assert len(completed_todos) == 3
        assert all(todo.completed for todo in completed_todos)

        # Get incomplete todos
        incomplete_todos = crud.get_todos(db, test_user.id, completed=False)
        assert len(incomplete_todos) == 3
        assert all(not todo.completed for todo in incomplete_todos)

    def test_filter_todos_by_category(self, db, test_user, test_category):
        """Test filtering todos by category"""
        # Create todos with and without category
        for i in range(4):
            todo_data = schemas.TodoCreate(
                title=f"Todo {i}",
                description=f"Description {i}",
                completed=False,
                category_id=test_category.id if i < 2 else None
            )
            crud.create_todo(db, todo_data, test_user.id)

        # Get todos by category
        categorized_todos = crud.get_todos(
            db, test_user.id, category_id=test_category.id
        )
        assert len(categorized_todos) == 2
        assert all(todo.category_id == test_category.id for todo in categorized_todos)

    def test_update_todo(self, db, test_user):
        """Test updating a todo"""
        # Create todo
        todo_data = schemas.TodoCreate(
            title="Original Title",
            description="Original Description",
            completed=False
        )
        todo = crud.create_todo(db, todo_data, test_user.id)

        # Update todo
        update_data = schemas.TodoUpdate(
            title="Updated Title",
            completed=True
        )
        updated_todo = crud.update_todo(db, todo.id, test_user.id, update_data)

        assert updated_todo.title == "Updated Title"
        assert updated_todo.description == "Original Description"  # Not updated
        assert updated_todo.completed is True

    def test_delete_todo(self, db, test_user):
        """Test deleting a todo"""
        # Create todo
        todo_data = schemas.TodoCreate(
            title="To Be Deleted",
            description="This will be deleted",
            completed=False
        )
        todo = crud.create_todo(db, todo_data, test_user.id)
        todo_id = todo.id

        # Delete todo
        result = crud.delete_todo(db, todo_id, test_user.id)
        assert result is True

        # Verify deletion
        deleted_todo = crud.get_todo(db, todo_id, test_user.id)
        assert deleted_todo is None

    def test_get_todo_count(self, db, test_user):
        """Test getting todo counts"""
        # Create todos
        for i in range(7):
            todo_data = schemas.TodoCreate(
                title=f"Todo {i}",
                description=f"Description {i}",
                completed=i < 3  # 3 completed, 4 incomplete
            )
            crud.create_todo(db, todo_data, test_user.id)

        # Get total count
        total = crud.get_todo_count(db, test_user.id)
        assert total == 7

        # Get completed count
        completed = crud.get_todo_count(db, test_user.id, completed=True)
        assert completed == 3

        # Get incomplete count
        incomplete = crud.get_todo_count(db, test_user.id, completed=False)
        assert incomplete == 4


class TestCategoryCRUD:
    """Test category CRUD operations"""

    def test_create_category(self, db, test_user):
        """Test creating a category"""
        category_data = schemas.CategoryCreate(
            name="Personal",
            color="#00FF00"
        )
        category = crud.create_category(db, category_data, test_user.id)

        assert category.name == category_data.name
        assert category.color == category_data.color
        assert category.user_id == test_user.id
        assert category.id is not None

    def test_get_categories(self, db, test_user):
        """Test getting categories"""
        # Create multiple categories
        for i in range(3):
            category_data = schemas.CategoryCreate(
                name=f"Category {i}",
                color=f"#00000{i}"
            )
            crud.create_category(db, category_data, test_user.id)

        # Get all categories
        categories = crud.get_categories(db, test_user.id)
        assert len(categories) == 3

    def test_update_category(self, db, test_user, test_category):
        """Test updating a category"""
        update_data = schemas.CategoryUpdate(
            name="Updated Work",
            color="#0000FF"
        )
        updated_category = crud.update_category(
            db, test_category.id, test_user.id, update_data
        )

        assert updated_category.name == "Updated Work"
        assert updated_category.color == "#0000FF"

    def test_delete_category(self, db, test_user, test_category):
        """Test deleting a category"""
        category_id = test_category.id

        # Create a todo with this category
        todo_data = schemas.TodoCreate(
            title="Categorized Todo",
            description="Has a category",
            completed=False,
            category_id=category_id
        )
        todo = crud.create_todo(db, todo_data, test_user.id)

        # Delete category
        result = crud.delete_category(db, category_id, test_user.id)
        assert result is True

        # Verify category is deleted
        deleted_category = crud.get_category(db, category_id, test_user.id)
        assert deleted_category is None

        # Verify todo's category_id is set to NULL
        db.refresh(todo)
        assert todo.category_id is None


class TestUserIsolation:
    """Test that users can only access their own data"""

    def test_todos_are_user_specific(self, db, test_user):
        """Test that users can't see other users' todos"""
        # Create another user
        user2_data = schemas.UserCreate(
            email="user2@example.com",
            username="user2",
            password="Password123!",
            full_name="User Two"
        )
        hashed_password = get_password_hash(user2_data.password)
        user2 = crud.create_user(db, user2_data, hashed_password)

        # Create todos for both users
        todo1 = crud.create_todo(
            db,
            schemas.TodoCreate(title="User 1 Todo", description="", completed=False),
            test_user.id
        )
        todo2 = crud.create_todo(
            db,
            schemas.TodoCreate(title="User 2 Todo", description="", completed=False),
            user2.id
        )

        # User 1 should only see their todo
        user1_todos = crud.get_todos(db, test_user.id)
        assert len(user1_todos) == 1
        assert user1_todos[0].id == todo1.id

        # User 2 should only see their todo
        user2_todos = crud.get_todos(db, user2.id)
        assert len(user2_todos) == 1
        assert user2_todos[0].id == todo2.id

        # User 1 can't access User 2's todo
        cannot_access = crud.get_todo(db, todo2.id, test_user.id)
        assert cannot_access is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
