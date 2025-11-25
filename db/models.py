"""
Database Models

This file defines the database schema using SQLAlchemy ORM.
It's the Python equivalent of the Prisma schema file from the TypeScript version.

Tables:
- users: Customer/user accounts
- products: Product catalog
- orders: Customer orders
- order_items: Line items in orders (junction table with order-product relationship)
"""

from sqlalchemy import Column, String, Integer, Numeric, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
import uuid

Base = declarative_base()


def generate_uuid():
    return str(uuid.uuid4())


class User(Base):
    """
    User model - represents customer accounts
    
    Relationships:
    - Has many orders
    """
    __tablename__ = 'users'
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    orders = relationship('Order', back_populates='user')


class Product(Base):
    """
    Product model - represents items in the product catalog
    
    Note: description is nullable (related to Bug #4 - API Design Review)
    
    Relationships:
    - Has many order_items
    """
    __tablename__ = 'products'
    
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, nullable=False, index=True)
    description = Column(String, nullable=True)  # Nullable for Bug #4 (API Design Review)
    price = Column(Numeric(10, 2), nullable=False)
    inventory = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    order_items = relationship('OrderItem', back_populates='product')


class Order(Base):
    """
    Order model - represents a customer order
    
    Status values: 'pending', 'completed', 'cancelled'
    
    Relationships:
    - Belongs to one user
    - Has many order_items
    
    Indexes:
    - user_id (for filtering by user - related to Bug #1)
    - created_at (for sorting by date)
    """
    __tablename__ = 'orders'
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    status = Column(String, nullable=False)  # pending, completed, cancelled
    total = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    user = relationship('User', back_populates='orders')
    items = relationship('OrderItem', back_populates='order')


class OrderItem(Base):
    """
    OrderItem model - represents a line item in an order
    
    This is a junction table that connects orders and products,
    with additional quantity and price information.
    
    Note: price is captured at time of purchase (may differ from current product price)
    
    Relationships:
    - Belongs to one order
    - Belongs to one product
    
    Indexes:
    - order_id (for fetching items by order - related to Bug #1)
    - product_id (for product analytics)
    """
    __tablename__ = 'order_items'
    
    id = Column(String, primary_key=True, default=generate_uuid)
    order_id = Column(String, ForeignKey('orders.id'), nullable=False, index=True)
    product_id = Column(String, ForeignKey('products.id'), nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)  # Price at time of purchase
    
    # Relationships
    order = relationship('Order', back_populates='items')
    product = relationship('Product', back_populates='order_items')

