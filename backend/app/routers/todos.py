"""
Todo router - CRUD operations for todos
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from .. import crud, schemas, models
from ..database import get_db
from ..auth import get_current_active_user

router = APIRouter()


@router.get("/", response_model=List[schemas.TodoResponse])
async def get_todos(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=100, description="Number of items to return"),
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all todos for the current user

    - **skip**: Number of items to skip (pagination)
    - **limit**: Maximum number of items to return (max 100)
    - **completed**: Filter by completion status (true/false)
    - **category_id**: Filter by category ID
    """
    todos = crud.get_todos(
        db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        completed=completed,
        category_id=category_id
    )
    return todos


@router.post("/", response_model=schemas.TodoResponse, status_code=status.HTTP_201_CREATED)
async def create_todo(
    todo: schemas.TodoCreate,
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a new todo

    - **title**: Todo title (required, 1-200 characters)
    - **description**: Todo description (optional, max 1000 characters)
    - **completed**: Completion status (default: false)
    - **category_id**: Associated category ID (optional)
    """
    # Verify category belongs to user if provided
    if todo.category_id is not None:
        category = crud.get_category(db, category_id=todo.category_id, user_id=current_user.id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

    return crud.create_todo(db=db, todo=todo, user_id=current_user.id)


@router.get("/{todo_id}", response_model=schemas.TodoResponse)
async def get_todo(
    todo_id: int,
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific todo by ID

    Returns 404 if todo not found or doesn't belong to current user
    """
    todo = crud.get_todo(db, todo_id=todo_id, user_id=current_user.id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    return todo


@router.put("/{todo_id}", response_model=schemas.TodoResponse)
async def update_todo(
    todo_id: int,
    todo_update: schemas.TodoUpdate,
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update a todo

    - All fields are optional
    - Only provided fields will be updated
    - Returns 404 if todo not found or doesn't belong to current user
    """
    # Check if todo exists and belongs to user
    existing_todo = crud.get_todo(db, todo_id=todo_id, user_id=current_user.id)
    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    # Verify category belongs to user if provided
    if todo_update.category_id is not None:
        category = crud.get_category(db, category_id=todo_update.category_id, user_id=current_user.id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

    updated_todo = crud.update_todo(
        db=db,
        todo_id=todo_id,
        user_id=current_user.id,
        todo_update=todo_update
    )

    return updated_todo


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: int,
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a todo

    Returns 404 if todo not found or doesn't belong to current user
    """
    success = crud.delete_todo(db, todo_id=todo_id, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )
    return None


@router.get("/stats/count", response_model=dict)
async def get_todo_stats(
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get todo statistics for current user

    Returns:
    - total: Total number of todos
    - completed: Number of completed todos
    - pending: Number of pending todos
    """
    total = crud.get_todo_count(db, user_id=current_user.id)
    completed = crud.get_todo_count(db, user_id=current_user.id, completed=True)
    pending = crud.get_todo_count(db, user_id=current_user.id, completed=False)

    return {
        "total": total,
        "completed": completed,
        "pending": pending
    }
