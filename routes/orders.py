from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from decimal import Decimal

from db.database import get_db
from db.models import Order, OrderItem, Product

router = APIRouter()


class CheckoutItem(BaseModel):
    product_id: str
    quantity: int


class CheckoutRequest(BaseModel):
    user_id: str
    items: List[CheckoutItem]


# ============================================================================
# BUG #1: Slow Order Queries
# ============================================================================
# Endpoint: GET /orders/{user_id}
# Symptom: 5-10 second response times for users with many orders
# Test user: heavy.user@example.com (120 orders)
# ============================================================================

@router.get('/{user_id}')
async def get_user_orders(user_id: str, db: Session = Depends(get_db)):
    """
    GET /orders/{user_id}
    Retrieves all orders for a specific user.
    Returns orders with their items and product details, sorted by creation date (newest first).
    """
    orders = db.query(Order).filter(
        Order.user_id == user_id
    ).order_by(Order.created_at.desc()).all()
    
    orders_with_items = []
    for order in orders:
        items = db.query(OrderItem).filter(
            OrderItem.order_id == order.id
        ).all()
        
        items_with_products = []
        for item in items:
            product = db.query(Product).filter(
                Product.id == item.product_id
            ).first()
            items_with_products.append({
                'id': item.id,
                'order_id': item.order_id,
                'product_id': item.product_id,
                'quantity': item.quantity,
                'price': float(item.price),
                'product': {
                    'id': product.id,
                    'name': product.name,
                    'description': product.description,
                    'price': float(product.price),
                    'inventory': product.inventory
                }
            })
        
        orders_with_items.append({
            'id': order.id,
            'user_id': order.user_id,
            'status': order.status,
            'total': float(order.total),
            'created_at': order.created_at.isoformat(),
            'items': items_with_products
        })
    
    return orders_with_items


# ============================================================================
# BUG #3: Inventory Overselling Issue
# ============================================================================
# Endpoint: POST /orders/checkout
# Symptom: Users report purchasing items that show as out of stock; 
#          inventory occasionally goes negative
# Test: Run ./tests/test-concurrent-checkouts.sh to simulate busy traffic
# Expected: Inventory never goes negative, orders fail gracefully when 
#           stock is insufficient
# ============================================================================

@router.post('/checkout', status_code=201)
async def checkout(
    request: CheckoutRequest,
    db: Session = Depends(get_db)
):
    """
    POST /orders/checkout
    Processes a checkout request and creates a new order.
    Accepts: user_id and an array of items (each with product_id and quantity)
    Validates inventory availability, decrements inventory, and creates the order.
    Returns the created order with status 201.
    """
    total = 0
    order_items = []
    
    for item in request.items:
        product = db.query(Product).filter(
            Product.id == item.product_id
        ).first()
        
        if not product:
            raise HTTPException(
                status_code=404,
                detail=f'Product {item.product_id} not found'
            )
        
        if product.inventory < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f'Insufficient inventory for {product.name}. Available: {product.inventory}, Requested: {item.quantity}'
            )
        
        # Update inventory
        product.inventory = product.inventory - item.quantity
        db.add(product)
        
        total += float(product.price) * item.quantity
        order_items.append({
            'product_id': product.id,
            'quantity': item.quantity,
            'price': product.price
        })
    
    # Create order
    order = Order(
        user_id=request.user_id,
        status='pending',
        total=total
    )
    db.add(order)
    db.flush()  # Get order.id without committing
    
    # Create order items
    for item_data in order_items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item_data['product_id'],
            quantity=item_data['quantity'],
            price=item_data['price']
        )
        db.add(order_item)
    
    db.commit()
    db.refresh(order)
    
    # Fetch items with products for response
    items = db.query(OrderItem).filter(
        OrderItem.order_id == order.id
    ).all()
    
    items_with_products = []
    for item in items:
        product = db.query(Product).filter(
            Product.id == item.product_id
        ).first()
        items_with_products.append({
            'id': item.id,
            'product_id': item.product_id,
            'quantity': item.quantity,
            'price': float(item.price),
            'product': {
                'id': product.id,
                'name': product.name,
                'price': float(product.price)
            }
        })
    
    return {
        'id': order.id,
        'user_id': order.user_id,
        'status': order.status,
        'total': float(order.total),
        'created_at': order.created_at.isoformat(),
        'items': items_with_products
    }

