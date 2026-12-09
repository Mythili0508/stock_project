import db

# Initialize database connection
db.init_db()
conn = db.get_conn()

# Delete product ID 944
cursor = conn.execute("DELETE FROM products WHERE id = 944")
conn.commit()

# Verify deletion
result = conn.execute("SELECT * FROM products WHERE id = 944").fetchone()
conn.close()

if result is None:
    print("✓ Product ID 944 successfully deleted from database")
else:
    print("✗ Failed to delete product ID 944")
