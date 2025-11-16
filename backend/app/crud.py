"""
CRUD (Create, Read, Update, Delete) operations for database models
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from . import models, schemas


# ========================================
# User CRUD Operations
# ========================================

def get_user(db: Session, user_id: int) -> Optional[models.User]:
    """Get a user by ID"""
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    """Get a user by email"""
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    """Get a user by username"""
    return db.query(models.User).filter(models.User.username == username).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[models.User]:
    """Get all users with pagination"""
    return db.query(models.User).offset(skip).limit(limit).all()


def create_user(db: Session, user: schemas.UserCreate, hashed_password: str) -> models.User:
    """Create a new user"""
    db_user = models.User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
        is_active=True
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user_update: dict) -> Optional[models.User]:
    """Update a user"""
    db_user = get_user(db, user_id)
    if db_user:
        for key, value in user_update.items():
            setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """Delete a user"""
    db_user = get_user(db, user_id)
    if db_user:
        db.delete(db_user)
        db.commit()
        return True
    return False


# ========================================
# Category CRUD Operations
# ========================================

def get_category(db: Session, category_id: int, user_id: int) -> Optional[models.Category]:
    """Get a category by ID for a specific user"""
    return db.query(models.Category).filter(
        and_(models.Category.id == category_id, models.Category.user_id == user_id)
    ).first()


def get_categories(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[models.Category]:
    """Get all categories for a specific user with pagination"""
    return db.query(models.Category).filter(
        models.Category.user_id == user_id
    ).offset(skip).limit(limit).all()


def create_category(db: Session, category: schemas.CategoryCreate, user_id: int) -> models.Category:
    """Create a new category"""
    db_category = models.Category(
        name=category.name,
        color=category.color,
        user_id=user_id
    )
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category


def update_category(
    db: Session,
    category_id: int,
    user_id: int,
    category_update: schemas.CategoryUpdate
) -> Optional[models.Category]:
    """Update a category"""
    db_category = get_category(db, category_id, user_id)
    if db_category:
        update_data = category_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_category, key, value)
        db.commit()
        db.refresh(db_category)
    return db_category


def delete_category(db: Session, category_id: int, user_id: int) -> bool:
    """Delete a category"""
    db_category = get_category(db, category_id, user_id)
    if db_category:
        db.delete(db_category)
        db.commit()
        return True
    return False


# ========================================
# Todo CRUD Operations
# ========================================

def get_todo(db: Session, todo_id: int, user_id: int) -> Optional[models.Todo]:
    """Get a todo by ID for a specific user"""
    return db.query(models.Todo).filter(
        and_(models.Todo.id == todo_id, models.Todo.user_id == user_id)
    ).first()


def get_todos(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    completed: Optional[bool] = None,
    category_id: Optional[int] = None
) -> List[models.Todo]:
    """Get todos for a specific user with optional filters"""
    query = db.query(models.Todo).filter(models.Todo.user_id == user_id)

    # Filter by completion status
    if completed is not None:
        query = query.filter(models.Todo.completed == completed)

    # Filter by category
    if category_id is not None:
        query = query.filter(models.Todo.category_id == category_id)

    return query.offset(skip).limit(limit).all()


def create_todo(db: Session, todo: schemas.TodoCreate, user_id: int) -> models.Todo:
    """Create a new todo"""
    db_todo = models.Todo(
        title=todo.title,
        description=todo.description,
        completed=todo.completed,
        category_id=todo.category_id,
        user_id=user_id
    )
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo


def update_todo(
    db: Session,
    todo_id: int,
    user_id: int,
    todo_update: schemas.TodoUpdate
) -> Optional[models.Todo]:
    """Update a todo"""
    db_todo = get_todo(db, todo_id, user_id)
    if db_todo:
        update_data = todo_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_todo, key, value)
        db.commit()
        db.refresh(db_todo)
    return db_todo


def delete_todo(db: Session, todo_id: int, user_id: int) -> bool:
    """Delete a todo"""
    db_todo = get_todo(db, todo_id, user_id)
    if db_todo:
        db.delete(db_todo)
        db.commit()
        return True
    return False


def delete_all_todos(db: Session, user_id: int) -> int:
    """Delete all todos for a user. Returns the number of deleted todos."""
    result = db.query(models.Todo).filter(models.Todo.user_id == user_id).delete()
    db.commit()
    return result


def get_todo_count(db: Session, user_id: int, completed: Optional[bool] = None) -> int:
    """Get the count of todos for a user"""
    query = db.query(models.Todo).filter(models.Todo.user_id == user_id)

    if completed is not None:
        query = query.filter(models.Todo.completed == completed)

    return query.count()
