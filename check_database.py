import db

db.init_db()
prods = db.list_products()
supps = db.list_suppliers()

print(f"📊 INVENTORY DATABASE SUMMARY")
print("=" * 100)
print(f"\nTotal Products: {len(prods)}")
print(f"Total Suppliers: {len(supps)}")

print("\n📦 Products by Category:")
cat_count = {}
for p in prods:
    cat = p.get("category", "Unknown")
    cat_count[cat] = cat_count.get(cat, 0) + 1

for cat in sorted(cat_count.keys()):
    print(f"  {cat:20} : {cat_count[cat]:4} products")

print("\n🏭 Suppliers:")
for s in supps[:10]:
    print(f"  {s['name']:25} | Lead: {s['lead_time_days']}d | Score: {s['reliability_score']}")

print(f"\n📋 Sample Products:")
print("-" * 100)
print(f"{'ID':3} | {'SKU':12} | {'Name':38} | {'Category':15} | {'Price':7} | {'Stock':5} | {'Reorder':7}")
print("-" * 100)

for p in prods[:10]:
    name = p['name'][:38]
    print(f"{p['id']:3} | {p['sku']:12} | {name:38} | {p['category']:15} | {p['unit_price']:7.0f} | {p['stock']:5} | {p['reorder_threshold']:7}")

print("   ... (990 more products)")
print("-" * 100)

# Category breakdown
print("\n📊 Category Distribution:")
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

cats = sorted(cat_count.keys())
counts = [cat_count[c] for c in cats]

plt.figure(figsize=(12, 6))
plt.bar(cats, counts, color='steelblue')
plt.title('Product Distribution by Category')
plt.xlabel('Category')
plt.ylabel('Count')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('product_distribution.png')
print("✅ Chart saved: product_distribution.png")

print("\n✅ Database ready for testing!")
