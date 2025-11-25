from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
from decimal import Decimal
import math

from db.database import get_db
from db.models import Product

router = APIRouter()


class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    inventory: int


@router.get('/')
async def list_products(
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    GET /products
    Retrieves a paginated list of all products in the catalog.
    Supports pagination via query parameters: ?page=1&limit=20
    Returns products sorted by creation date (newest first).
    """
    skip = (page - 1) * limit
    
    products = db.query(Product).order_by(
        Product.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    total = db.query(Product).count()
    
    return {
        'products': products,
        'pagination': {
            'page': page,
            'limit': limit,
            'total': total,
            'pages': math.ceil(total / limit)
        }
    }


@router.get('/{id}')
async def get_product(id: str, db: Session = Depends(get_db)):
    """
    GET /products/{id}
    Retrieves a single product by its ID.
    Returns 404 if the product is not found.
    """
    product = db.query(Product).filter(Product.id == id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail='Product not found')
    
    return product


# ============================================================================
# BUG #2: Product Creation Error Handling
# ============================================================================
# Endpoint: POST /products
# Symptom: Error messages inconsistent, sometimes unclear to clients
# Test: Send invalid data (missing fields, wrong types, etc.)
# Task: Review error handling and suggest improvements for better 
#       developer/client experience
# ============================================================================
# BUG #4: API Design Review
# ============================================================================
# Endpoint: POST /products
# Context: 20% of products have null descriptions; business wants 
#          descriptions required for all new products
# Task: Review the current implementation approach and provide feedback on 
#       the strategy, including improvements and considerations for 
#       long-term maintainability
# ============================================================================

@router.post('/', status_code=201)
async def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    """
    POST /products
    Creates a new product in the catalog.
    Accepts: name, description (optional), price, inventory
    Returns the created product with status 201.
    """
    try:
        product = Product(
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            inventory=product_data.inventory
        )
        
        db.add(product)
        db.commit()
        db.refresh(product)
        
        return product
    except Exception as error:
        # Returning raw SQLAlchemy error to client
        db.rollback()
        raise HTTPException(status_code=500, detail=str(error))

