import random
from decimal import Decimal
from db.database import SessionLocal, engine
from db.models import Base, User, Product, Order, OrderItem

# Product names
PRODUCT_NAMES = [
    'Wireless Bluetooth Headphones', 'USB-C Charging Cable', 'Laptop Stand',
    'Mechanical Keyboard', 'Wireless Mouse', 'Monitor Stand', '4K Webcam',
    'External SSD 1TB', 'Phone Case', 'Screen Protector', 'Laptop Backpack',
    'Desk Lamp', 'Ergonomic Chair', 'Standing Desk', 'Cable Management Box',
    'Power Strip', 'Microphone', 'Ring Light', 'Tripod', 'Graphics Tablet',
    'Wireless Earbuds', 'Portable Charger', 'HDMI Cable', 'USB Hub',
    'Docking Station', 'Laptop Sleeve', 'Mouse Pad', 'Wrist Rest',
    'Monitor Arm', 'Desk Organizer', 'Notebook', 'Pen Set', 'Whiteboard',
    'Phone Holder', 'Tablet Stand', 'Smart Watch', 'Fitness Tracker',
    'Water Bottle', 'Coffee Mug', 'Desk Plant', 'Picture Frame',
    'Bookshelf', 'File Cabinet', 'Printer', 'Scanner', 'Shredder',
    'Stapler', 'Paper Clips', 'Sticky Notes', 'Highlighters',
    'Gaming Mouse', 'Gaming Keyboard', 'Gaming Headset', 'Gaming Chair',
    'Controller', 'VR Headset', 'Smart Speaker', 'Smart Bulb',
    'Security Camera', 'Door Bell', 'Smart Lock', 'Air Purifier',
    'Humidifier', 'Fan', 'Heater', 'Blanket', 'Pillow', 'Yoga Mat',
    'Dumbbells', 'Resistance Bands', 'Jump Rope', 'Foam Roller',
    'Protein Shaker', 'Gym Bag', 'Running Shoes', 'Sports Watch',
    'Sunglasses', 'Hat', 'Backpack', 'Travel Mug', 'Lunch Box',
    'Cutting Board', 'Knife Set', 'Blender', 'Toaster', 'Coffee Maker',
    'Air Fryer', 'Instant Pot', 'Mixer', 'Food Scale', 'Measuring Cups',
    'Cookware Set', 'Baking Sheet', 'Cake Pan', 'Muffin Tin', 'Rolling Pin',
    'Can Opener', 'Bottle Opener', 'Wine Glasses', 'Beer Glasses', 'Shot Glasses'
]


def main():
    print('Starting seed...')
    
    db = SessionLocal()
    
    try:
        # Clean existing data
        db.query(OrderItem).delete()
        db.query(Order).delete()
        db.query(Product).delete()
        db.query(User).delete()
        db.commit()
        
        # Create products (with some having null descriptions for Bug 5)
        print('Creating products...')
        products = []
        for i in range(100):
            name_index = i % len(PRODUCT_NAMES)
            name = PRODUCT_NAMES[name_index]
            if i >= len(PRODUCT_NAMES):
                name += f" {i // len(PRODUCT_NAMES) + 1}"
            
            # 20% of products have null descriptions for Bug 5 testing
            description = None
            if random.random() > 0.2:
                description = f"High quality {PRODUCT_NAMES[name_index].lower()}. Perfect for everyday use."
            
            # Some products with low inventory for Bug 4 (race condition testing)
            inventory = random.randint(1, 3) if i < 10 else random.randint(10, 100)
            
            product = Product(
                name=name,
                description=description,
                price=Decimal(random.randint(5, 500)),
                inventory=inventory
            )
            db.add(product)
            products.append(product)
        
        db.commit()
        print(f'Created {len(products)} products')
        
        # Create users
        print('Creating users...')
        users = []
        for i in range(30):
            user = User(
                email=f'user{i + 1}@example.com',
                name=f'User {i + 1}'
            )
            db.add(user)
            users.append(user)
        
        db.commit()
        print(f'Created {len(users)} users')
        
        # Create orders with items
        print('Creating orders...')
        order_count = 0
        for i in range(200):
            user = random.choice(users)
            num_items = random.randint(1, 5)
            total = 0
            
            order = Order(
                user_id=user.id,
                status=random.choice(['pending', 'completed', 'cancelled']),
                total=0  # Will update after items
            )
            db.add(order)
            db.flush()  # Get order.id
            
            for j in range(num_items):
                product = random.choice(products)
                quantity = random.randint(1, 3)
                item_total = float(product.price) * quantity
                total += item_total
                
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    price=product.price
                )
                db.add(order_item)
            
            order.total = Decimal(total)
            order_count += 1
        
        db.commit()
        print(f'Created {order_count} orders')
        
        # Create one user with 100+ orders for Bug 1 (N+1 query) testing
        print('Creating high-volume user for N+1 testing...')
        test_user = User(
            email='heavy.user@example.com',
            name='Heavy User'
        )
        db.add(test_user)
        db.flush()
        
        for i in range(120):
            num_items = random.randint(2, 5)
            total = 0
            
            order = Order(
                user_id=test_user.id,
                status='completed',
                total=0
            )
            db.add(order)
            db.flush()
            
            for j in range(num_items):
                product = random.choice(products)
                quantity = random.randint(1, 2)
                item_total = float(product.price) * quantity
                total += item_total
                
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    price=product.price
                )
                db.add(order_item)
            
            order.total = Decimal(total)
        
        db.commit()
        print(f'Created 120 orders for test user ({test_user.email})')
        
        print('Seed completed!')
        
    except Exception as e:
        print(f'Error: {e}')
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == '__main__':
    main()

