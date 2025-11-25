#!/bin/bash

# Test concurrent checkouts to expose race condition in inventory management
# This simulates multiple users trying to buy the same low-inventory product

echo "Testing concurrent checkouts..."
echo "This test simulates race conditions in inventory management"
echo ""

# Get a product with low inventory
PRODUCT_ID=$(curl -s http://localhost:3000/admin/inventory/low?threshold=5 | python3 -c "import sys, json; print(json.load(sys.stdin)[0]['id'])" 2>/dev/null)

if [ -z "$PRODUCT_ID" ]; then
    echo "Error: Could not find a low-inventory product"
    echo "Make sure the server is running and seeded: python seed.py"
    exit 1
fi

echo "Testing with product ID: $PRODUCT_ID"
echo ""

# Get a user ID (first user)
USER_ID=$(curl -s http://localhost:3000/orders/user1@example.com 2>/dev/null | python3 -c "import sys, json; data = json.load(sys.stdin); print(data[0]['user_id'] if data else '')" 2>/dev/null)

if [ -z "$USER_ID" ]; then
    echo "Warning: Using placeholder user ID"
    USER_ID="user-123"
fi

# Run 10 concurrent checkout requests
echo "Launching 10 concurrent checkout requests..."
for i in {1..10}; do
    curl -X POST http://localhost:3000/orders/checkout \
      -H "Content-Type: application/json" \
      -d "{\"user_id\": \"$USER_ID\", \"items\": [{\"product_id\": \"$PRODUCT_ID\", \"quantity\": 1}]}" \
      -s -o /dev/null -w "Request $i: HTTP %{http_code}\n" &
done

wait

echo ""
echo "Test complete. Check if inventory went negative:"
echo "GET http://localhost:3000/products/$PRODUCT_ID"
curl -s http://localhost:3000/products/$PRODUCT_ID | python3 -m json.tool

echo ""
echo "Expected: Inventory should never be negative"
echo "If inventory is negative, there's a race condition bug!"

