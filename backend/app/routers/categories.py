"""
Category router - CRUD operations for categories
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from .. import crud, schemas, models
from ..database import get_db
from ..auth import get_current_active_user

router = APIRouter()


@router.get("/", response_model=List[schemas.CategoryResponse])
async def get_categories(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=100, description="Number of items to return"),
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all categories for the current user

    - **skip**: Number of items to skip (pagination)
    - **limit**: Maximum number of items to return (max 100)
    """
    categories = crud.get_categories(
        db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    return categories


@router.post("/", response_model=schemas.CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category: schemas.CategoryCreate,
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a new category

    - **name**: Category name (required, 1-50 characters)
    - **color**: Hex color code (optional, e.g., #FF5733)
    """
    return crud.create_category(db=db, category=category, user_id=current_user.id)


@router.get("/{category_id}", response_model=schemas.CategoryResponse)
async def get_category(
    category_id: int,
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific category by ID

    Returns 404 if category not found or doesn't belong to current user
    """
    category = crud.get_category(db, category_id=category_id, user_id=current_user.id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return category


@router.put("/{category_id}", response_model=schemas.CategoryResponse)
async def update_category(
    category_id: int,
    category_update: schemas.CategoryUpdate,
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update a category

    - All fields are optional
    - Only provided fields will be updated
    - Returns 404 if category not found or doesn't belong to current user
    """
    # Check if category exists and belongs to user
    existing_category = crud.get_category(db, category_id=category_id, user_id=current_user.id)
    if not existing_category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    updated_category = crud.update_category(
        db=db,
        category_id=category_id,
        user_id=current_user.id,
        category_update=category_update
    )

    return updated_category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    current_user: models.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a category

    Note: Todos associated with this category will have their category_id set to NULL

    Returns 404 if category not found or doesn't belong to current user
    """
    success = crud.delete_category(db, category_id=category_id, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return None
