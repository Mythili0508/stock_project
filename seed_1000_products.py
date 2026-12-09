import db
import random
from datetime import datetime

# Define categories, brands, and suppliers
categories = {
    "Groceries": ["Tata", "ITC", "Fortune", "India Gate", "Tata Sampann", "Local"],
    "Beverage": ["Tata", "Lipton", "Nestle", "HUL", "PepsiCo", "CocaCola"],
    "Snacks": ["Nestle", "Britannia", "Parle", "ITC", "Haldiram's"],
    "Dairy": ["Amul", "Mother Dairy", "Britannia", "ITC"],
    "Personal Care": ["Colgate", "Dove", "Lux", "Clinic Plus", "P&G", "HUL"],
    "Cleaning": ["HUL", "P&G", "Reckitt", "SC Johnson"],
    "Health": ["Boost", "Horlicks", "Cadbury", "Abbott"],
    "Bakery": ["Britannia", "ITC", "Local"],
    "Frozen": ["Pabiben", "Kwality", "Amul"],
    "Confectionery": ["Cadbury", "Nestlé", "ITC", "Parle"],
}

suppliers_list = [
    ("ABC Distributor", "contact1@example.com", "abc@example.com", "", 5, 4.5),
    ("XYZ Supplier", "contact2@example.com", "xyz@example.com", "", 7, 4.0),
    ("Nestle Supply", "nestle@example.com", "orders@example.com", "", 3, 4.8),
    ("Britannia Supply", "britannia@example.com", "britannia@example.com", "", 4, 4.7),
    ("Parle Supply", "parle@example.com", "parle@example.com", "", 5, 4.2),
    ("Amul Distributor", "amul@example.com", "dist@example.com", "", 2, 4.9),
    ("Health Supplier", "health@example.com", "health@example.com", "", 6, 4.1),
    ("Cleaning Supplier", "clean@example.com", "clean@example.com", "", 5, 4.3),
    ("Pepsi Supplier", "pepsi@example.com", "pepsi@example.com", "", 5, 4.4),
    ("Coke Supplier", "coke@example.com", "coke@example.com", "", 5, 4.5),
    ("HUL Supplier", "hul@example.com", "hul@example.com", "", 4, 4.6),
    ("Rice Supplier", "rice@example.com", "rice@example.com", "", 7, 3.9),
    ("Dal Supplier", "dal@example.com", "dal@example.com", "", 6, 4.0),
    ("Local Supplier", "local@example.com", "local@example.com", "", 2, 3.8),
    ("Food Supplier", "food@example.com", "food@example.com", "", 5, 4.2),
    ("Bakery Supplier", "bakery@example.com", "bakery@example.com", "", 2, 4.1),
    ("P&G Supplier", "pg@example.com", "pg@example.com", "", 6, 4.7),
    ("Cadbury Supplier", "cadbury@example.com", "cadbury@example.com", "", 5, 4.5),
]

product_templates = {
    "Groceries": [
        "Salt", "Rice", "Wheat Flour", "Sugar", "Toor Dal", "Moong Dal", "Chana Dal",
        "Masur Dal", "Oil", "Ghee", "Honey", "Spice Mix", "Turmeric Powder", "Red Chili",
        "Coriander Powder", "Cumin Seeds", "Mustard Seeds", "Fenugreek", "Asafoetida",
        "Black Pepper", "Cardamom", "Cloves", "Cinnamon", "Bay Leaves", "Curry Leaves Dried",
        "Gram Flour", "Rice Flour", "Corn Flour", "Semolina", "Maida Flour"
    ],
    "Beverage": [
        "Tea", "Coffee", "Hot Chocolate Mix", "Milk Powder", "Cold Coffee", "Iced Tea Mix",
        "Juice Mix", "Energy Drink Mix", "Coconut Water", "Buttermilk Mix", "Lassi Mix",
        "Kheer Mix", "Green Tea", "Herbal Tea", "Masala Tea Mix"
    ],
    "Snacks": [
        "Noodles", "Biscuits", "Wafers", "Crackers", "Popcorn", "Chips", "Namkeen Mix",
        "Chikhalwali", "Mixture", "Chakli", "Mathri", "Khakhra", "Granola Bars",
        "Cereal Bars", "Trail Mix", "Puffed Rice Cakes", "Corn Puffs"
    ],
    "Dairy": [
        "Milk", "Yogurt", "Paneer", "Butter", "Cheese", "Cream", "Condensed Milk",
        "Ghee", "Buttermilk", "Curd", "Khimpya", "Paneer Doda"
    ],
    "Personal Care": [
        "Toothpaste", "Soap Bar", "Shampoo", "Conditioner", "Body Wash", "Face Wash",
        "Moisturizer", "Sunscreen", "Toothbrush", "Deodorant", "Razor", "Shaving Cream",
        "Hair Oil", "Face Cream", "Lip Balm", "Nail Polish", "Nail Cutter"
    ],
    "Cleaning": [
        "Detergent Powder", "Liquid Detergent", "Fabric Softener", "Floor Cleaner",
        "Bathroom Cleaner", "Glass Cleaner", "Air Freshener", "Disinfectant",
        "Bleach", "Laundry Bar", "Dish Soap", "Surface Cleaner", "Mop Cleaner"
    ],
    "Health": [
        "Energy Drink", "Protein Powder", "Vitamin Tablets", "Mineral Supplement",
        "Calcium Milk", "Glucose Mix", "Syrup", "Tonic", "Antibiotic Ointment",
        "Pain Relief Gel", "Multivitamin", "Iron Supplement"
    ],
    "Bakery": [
        "Bread", "Bun", "Cake Mix", "Batter Mix", "Yeast", "Baking Soda",
        "Baking Powder", "Vanilla Extract", "Chocolate Chips"
    ],
    "Frozen": [
        "Ice Cream", "Frozen Vegetables", "Frozen Paneer", "Frozen Fries",
        "Frozen Momos", "Frozen Pizza", "Frozen Samosa"
    ],
    "Confectionery": [
        "Chocolate Bar", "Candy", "Lollipop", "Toffee", "Fudge", "Mints",
        "Gummy Bears", "Chewing Gum", "Wafer Chocolate"
    ]
}

def generate_sku(category, index):
    """Generate unique SKU"""
    return f"{category[:3].upper()}-{index:05d}"

def seed_database():
    db.init_db()
    print("Database initialized")
    
    # Insert suppliers
    supplier_ids = {}
    for sup_name, contact, email, phone, lead_time, score in suppliers_list:
        sid = db.add_supplier(sup_name, contact, email, phone, lead_time, score)
        supplier_ids[sup_name] = sid
    print(f"✅ Added {len(suppliers_list)} suppliers")
    
    # Generate 1000 products
    product_id = 1
    total_added = 0
    for category, products in product_templates.items():
        brands = categories[category]
        supplier_names = list(supplier_ids.keys())
        
        for i in range(100):  # ~1000 total across all categories
            product_name = random.choice(products)
            brand = random.choice(brands)
            full_name = f"{brand} {product_name}"
            sku = generate_sku(category, product_id)
            
            # Realistic price based on category
            price_ranges = {
                "Groceries": (20, 500),
                "Beverage": (40, 400),
                "Snacks": (10, 150),
                "Dairy": (50, 400),
                "Personal Care": (30, 300),
                "Cleaning": (50, 250),
                "Health": (200, 500),
                "Bakery": (20, 100),
                "Frozen": (100, 400),
                "Confectionery": (10, 150),
            }
            price = random.randint(*price_ranges.get(category, (50, 300)))
            stock = random.randint(20, 250)
            reorder_thresh = random.randint(10, stock // 2)
            
            try:
                db.add_product(sku, full_name, category, price, stock, reorder_thresh)
                total_added += 1
            except Exception as e:
                print(f"Error adding {sku}: {e}")
            
            product_id += 1
            
            # Progress indicator
            if total_added % 100 == 0:
                print(f"   Progress: {total_added} products added...")
    
    print(f"✅ Added {total_added} products")
    
    # Display summary
    all_products = db.list_products()
    print(f"\n📊 Database Summary:")
    print(f"   Total products: {len(all_products)}")
    categories_count = {}
    for p in all_products:
        cat = p["category"]
        categories_count[cat] = categories_count.get(cat, 0) + 1
    
    for cat, count in sorted(categories_count.items()):
        print(f"   {cat}: {count}")

if __name__ == "__main__":
    seed_database()
    print("\n✅ Database seeding complete!")
