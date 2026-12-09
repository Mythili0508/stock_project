import db
import random

# Initialize database
db.init_db()

print("🧪 Testing Auto Procurement System")
print("=" * 50)

# Get some products
products = db.list_products()
if not products:
    print("❌ No products found. Run seed_1000_products.py first")
    exit()

# Pick a few products to test
test_products = products[:3]  # First 3 products
print(f"📦 Testing with {len(test_products)} products:")

for p in test_products:
    print(f"  • {p['name']} (Stock: {p['stock']}, Threshold: {p['reorder_threshold']})")

print("\n🛒 Simulating sales to trigger low stock...")

# Simulate sales that will bring products below threshold
for p in test_products:
    # Calculate how many to sell to go below threshold
    sell_quantity = max(1, p['stock'] - p['reorder_threshold'] + 1)
    print(f"  Selling {sell_quantity} units of {p['name']}...")

    if db.record_sale(p['id'], sell_quantity):
        # Check new stock
        updated_product = db.get_product(p['id'])
        print(f"    ✅ Sale recorded. New stock: {updated_product['stock']}")

        if updated_product['stock'] <= updated_product['reorder_threshold']:
            print(f"    ⚠️  LOW STOCK ALERT: {updated_product['name']} needs reordering!")
        else:
            print(f"    ✅ Still above threshold")
    else:
        print(f"    ❌ Sale failed")

print("\n📋 Checking low stock products...")
low_stock = db.get_low_stock_products()
if low_stock:
    print(f"⚠️  Found {len(low_stock)} products below reorder threshold:")
    for p in low_stock:
        print(f"  • {p['name']}: {p['stock']} ≤ {p['reorder_threshold']}")
else:
    print("✅ No products below reorder threshold")

print("\n🔄 Testing auto procurement suggestions...")

# Test procurement suggestions
suppliers = db.list_suppliers()
if suppliers:
    best_supplier = suppliers[0]
    print(f"🏭 Best supplier: {best_supplier['name']} (Lead time: {best_supplier['lead_time_days']} days)")

    for p in low_stock:
        # Simple suggestion: reorder to double the threshold
        suggestion = p['reorder_threshold'] * 2
        reason = f"Auto reorder: Stock {p['stock']} ≤ {p['reorder_threshold']}"

        if db.create_purchase_order(p['id'], best_supplier['id'], suggestion, reason):
            print(f"  ✅ Created PO for {p['name']}: {suggestion} units from {best_supplier['name']}")
        else:
            print(f"  ❌ Failed to create PO for {p['name']}")
else:
    print("❌ No suppliers found")

print("\n📦 Checking purchase orders...")
orders = db.list_purchase_orders()
if orders:
    print(f"📋 Found {len(orders)} purchase orders:")
    for o in orders[-3:]:  # Show last 3
        product = db.get_product(o['product_id'])
        supplier = next((s for s in suppliers if s['id'] == o['supplier_id']), None)
        print(f"  • {product['name'] if product else 'Unknown'} | Qty: {o['quantity']} | Status: {o['status']} | ETA: {o['estimated_arrival'][:10]}")
else:
    print("📋 No purchase orders found")

print("\n✅ Auto procurement test complete!")
print("\n💡 Now go to the Sales tab in the app and:")
print("   1. Add products to cart")
print("   2. Record sales")
print("   3. See automatic low stock alerts and procurement suggestions!")
print("   4. Check Auto Procurement tab for order management")