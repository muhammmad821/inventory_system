from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.category import Category
from app.utils.dependencies import get_current_user
from app.utils.rbac import require_role
from app.models.product import Product

# CATEGORY ROUTER

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


# CREATE CATEGORY (ADMIN + MANAGER)

@router.post("/")
def create_category(
    name: str,
    description: str = None,
    db: Session = Depends(get_db),

    # RBAC: only admin and manager can create
    user = Depends(require_role(["admin", "manager"]))
):

    # Check if category already exists
    existing = db.query(Category).filter(Category.name == name).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Category already exists"
        )

    # Create new category object
    new_category = Category(
        name=name,
        description=description
    )

    # Save to database
    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return {
        "message": "Category created successfully",
        "data": new_category
    }



# GET ALL CATEGORIES (ANY LOGGED-IN USER)


@router.get("/")
def get_categories(
    db: Session = Depends(get_db),

    # must be logged in (JWT required)
    user = Depends(get_current_user)
):

    categories = db.query(Category).all()

    return {
        "message": "Categories fetched successfully",
        "data": categories
    }



# DELETE CATEGORY (ADMIN ONLY)


@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),

    # RBAC: only admin allowed
    user = Depends(require_role(["admin"]))
):

    # Find category
    category = db.query(Category).filter(Category.id == category_id).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )


# DELETE CATEGORY (ADMIN ONLY)

@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    user = Depends(require_role(["admin"]))
):

    # Find category
    category = db.query(Category).filter(
        Category.id == category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    
    # CHECK IF PRODUCTS EXIST
    
    existing_products = db.query(Product).filter(
        Product.category_id == category_id
    ).first()

    if existing_products:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete category because products exist in it"
        )

    
    # DELETE CATEGORY
    
    db.delete(category)
    db.commit()

    return {
        "message": "Category deleted successfully"
    }