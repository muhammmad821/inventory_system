from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.stock import Stock
from app.models.product import Product

from app.utils.dependencies import get_current_user
from app.utils.rbac import require_role



# STOCK ROUTER

router = APIRouter(
    prefix="/stock",
    tags=["Stock"]
)



# STOCK ENTRY (IN / OUT)

@router.post("/")
def stock_entry(
    product_id: int,
    quantity: int,
    type: str,
    db: Session = Depends(get_db),

    # all roles allowed
    user = Depends(
        require_role(["admin", "manager", "staff"])
    )
):

    
    # VALIDATE QUANTITY
    
    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than 0"
        )

    
    # FIND PRODUCT
    
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    
    # STOCK IN
    
    if type == "IN":

        product.quantity += quantity

    
    # STOCK OUT
    
    elif type == "OUT":

        # Prevent negative stock
        if quantity > product.quantity:
            raise HTTPException(
                status_code=400,
                detail="Not enough stock available"
            )

        product.quantity -= quantity

    else:
        raise HTTPException(
            status_code=400,
            detail="Type must be IN or OUT"
        )

    
    # CREATE STOCK ENTRY
    
    new_entry = Stock(
        product_id=product.id,
        quantity=quantity,
        type=type,
        created_by=user.id
    )

    db.add(new_entry)

    # Save updated product quantity
    db.commit()
    db.refresh(new_entry)

    
    # LOW STOCK WARNING
    
    warning = None

    if product.quantity < product.low_stock_threshold:
        warning = "Low stock warning"

    return {
        "message": f"Stock {type} successful",
        "current_quantity": product.quantity,
        "warning": warning,
        "data": new_entry
    }