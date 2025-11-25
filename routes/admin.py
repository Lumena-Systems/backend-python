from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
import time

from db.database import get_db
from db.models import Product

router = APIRouter()


class ProductImport(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    inventory: int


class BulkImportRequest(BaseModel):
    products: List[ProductImport]


@router.post('/products/import', status_code=201)
async def import_products(
    request: BulkImportRequest,
    db: Session = Depends(get_db)
):
    """
    POST /admin/products/import
    Bulk imports multiple products into the catalog.
    Accepts an array of products, each with: name, description, price, inventory
    Returns the count of imported products and the duration of the operation.
    """
    if not isinstance(request.products, list):
        raise HTTPException(status_code=400, detail='products must be an array')
    
    print(f"Starting import of {len(request.products)} products...")
    start_time = time.time()
    
    created_products = []
    for i, product_data in enumerate(request.products):
        product = Product(
            name=product_data.name,
            description=product_data.description or None,
            price=product_data.price,
            inventory=product_data.inventory
        )
        
        db.add(product)
        db.flush()
        created_products.append(product)
        
        if (i + 1) % 100 == 0:
            print(f"Imported {i + 1}/{len(request.products)} products...")
    
    db.commit()
    
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"Import completed in {duration:.2f} seconds")
    
    return {
        'message': f'Successfully imported {len(created_products)} products',
        'duration': f'{duration:.2f}s',
        'count': len(created_products)
    }


@router.get('/inventory/low')
async def get_low_inventory(
    threshold: int = 10,
    db: Session = Depends(get_db)
):
    """
    GET /admin/inventory/low
    Retrieves products with inventory below a specified threshold.
    Query parameter: threshold (default: 10)
    Returns products sorted by inventory level (lowest first).
    """
    products = db.query(Product).filter(
        Product.inventory <= threshold
    ).order_by(Product.inventory.asc()).all()
    
    return products

