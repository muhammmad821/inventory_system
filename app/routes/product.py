from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.product import Product
from app.models.category import Category
from app.utils.dependencies import get_current_user
from app.utils.rbac import require_role


# PRODUCT ROUTER

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


# CREATE PRODUCT

@router.post("/")
def create_product(
    name: str,
    sku: str,
    category_id: int,
    price: float,
    quantity: int = 0,
    low_stock_threshold: int = 5,
    db: Session = Depends(get_db),

    # RBAC: admin + manager only
    user = Depends(require_role(["admin", "manager"]))
):

    # 1. Validate price
    if price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Price must be greater than 0"
        )

    # 2. Validate quantity
    if quantity < 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity cannot be negative"
        )

    # 3. Check category exists
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    # 4. Check SKU uniqueness
    existing_sku = db.query(Product).filter(Product.sku == sku).first()
    if existing_sku:
        raise HTTPException(
            status_code=400,
            detail="SKU already exists"
        )

    # 5. Check duplicate product name
    duplicate_name = db.query(Product).filter(Product.name == name).first()
    if duplicate_name:
        raise HTTPException(
            status_code=400,
            detail="Product name already exists"
        )

    # 6. Create product
    new_product = Product(
        name=name,
        sku=sku,
        category_id=category_id,
        price=price,
        quantity=quantity,
        low_stock_threshold=low_stock_threshold
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return {
        "message": "Product created successfully",
        "data": new_product
    }




# GET PRODUCTS
# SEARCH + FILTER + LOW STOCK + PAGINATION

@router.get("/")
def get_products(
    search: str = None,
    category_id: int = None,
    low_stock: bool = False,

    # Pagination
    page: int = 1,
    limit: int = 10,

    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):

    
    # BASE QUERY
    
    query = db.query(Product)

    
    # SEARCH BY NAME
    
    if search:
        query = query.filter(
            Product.name.contains(search)
        )

    
    # FILTER BY CATEGORY
    
    if category_id:
        query = query.filter(
            Product.category_id == category_id
        )

    
    # LOW STOCK FILTER
    
    if low_stock:
        query = query.filter(
            Product.quantity < Product.low_stock_threshold
        )

    
    # PAGINATION LOGIC
    
    skip = (page - 1) * limit

    products = query.offset(skip).limit(limit).all()

    return {
        "message": "Products fetched successfully",
        "page": page,
        "limit": limit,
        "data": products
    }



# UPDATE PRODUCT

@router.put("/{product_id}")
def update_product(
    product_id: int,
    name: str = None,
    price: float = None,
    db: Session = Depends(get_db),
    user = Depends(require_role(["admin", "manager"]))
):

    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    if name:
        product.name = name

    if price is not None:
        if price <= 0:
            raise HTTPException(
                status_code=400,
                detail="Price must be greater than 0"
            )
        product.price = price

    db.commit()
    db.refresh(product)

    return {
        "message": "Product updated successfully",
        "data": product
    }



# DELETE PRODUCT

@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    user = Depends(require_role(["admin"]))
):

    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(product)
    db.commit()

    return {
        "message": "Product deleted successfully"
    }