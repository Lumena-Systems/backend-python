from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import math
import random

from db.database import get_db
from db.models import User, Order, OrderItem, Product

router = APIRouter()


# ============================================================================
# BUG #5: Report Generation Review
# ============================================================================
# Endpoint: GET /reports/orders/{user_id}
# Symptom: Server becomes unresponsive when generating reports (test with 
#          health check endpoint during report generation)
# Task: Review the report generation implementation and identify challenges, 
#       propose solutions for improving server behavior
# ============================================================================

@router.get('/orders/{user_id}')
async def generate_order_report(user_id: str, db: Session = Depends(get_db)):
    """
    GET /reports/orders/{user_id}
    Generates a comprehensive PDF-style report of all orders for a specific user.
    Includes order details, line items, product information, and summary statistics.
    Returns a JSON response with report metadata and a preview of the generated report.
    """
    orders = db.query(Order).filter(
        Order.user_id == user_id
    ).order_by(Order.created_at.desc()).all()
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    
    # Fetch items and products for each order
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
                'item': item,
                'product': product
            })
        
        orders_with_items.append({
            'order': order,
            'items': items_with_products
        })
    
    pdf_report = generate_pdf_report(user, orders_with_items)
    
    return {
        'message': 'PDF report generated',
        'user': user.name,
        'order_count': len(orders),
        'report_size': len(pdf_report),
        'report': pdf_report[:500] + '...'
    }


def generate_pdf_report(user, orders_with_items) -> str:
    """
    Generates a formatted text report for a user's order history.
    Includes detailed order information, line items, and aggregate statistics.
    """
    print(f"Generating PDF report for {user.name} with {len(orders_with_items)} orders...")
    
    report = f"ORDER REPORT FOR {user.name.upper()}\n"
    report += f"Email: {user.email}\n"
    report += f"Generated: {user.created_at.isoformat()}\n"
    report += f"Total Orders: {len(orders_with_items)}\n"
    report += '=' * 80 + '\n\n'
    
    for order_data in orders_with_items:
        order = order_data['order']
        items = order_data['items']
        
        report += f"Order ID: {order.id}\n"
        report += f"Date: {order.created_at.isoformat()}\n"
        report += f"Status: {order.status}\n"
        report += f"Total: ${order.total}\n"
        report += '-' * 40 + '\n'
        
        for item_data in items:
            item = item_data['item']
            product = item_data['product']
            item_line = f"  {item.quantity}x {product.name} @ ${item.price} = ${float(item.price) * item.quantity}"
            report += item_line + '\n'
            
            if product.description:
                description = product.description[:50]
                report += f"    {description}...\n"
        
        report += '\n'
        
        # Simulate a slow operation
        for i in range(100000):
            math.sqrt(i) * random.random()
    
    total_spent = sum(float(order_data['order'].total) for order_data in orders_with_items)
    avg_order_value = total_spent / len(orders_with_items) if orders_with_items else 0
    total_items = sum(len(order_data['items']) for order_data in orders_with_items)
    
    report += '\n' + '=' * 80 + '\n'
    report += 'SUMMARY STATISTICS\n'
    report += '=' * 80 + '\n'
    report += f"Total Spent: ${total_spent:.2f}\n"
    report += f"Average Order Value: ${avg_order_value:.2f}\n"
    report += f"Total Items Purchased: {total_items}\n"
    
    print(f"PDF report generated: {len(report)} characters")
    
    return report

