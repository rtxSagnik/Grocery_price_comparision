import mysql.connector

# Database connection
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="SINU@2006",
        database="groceryy"
    )
    cursor = conn.cursor(dictionary=True)
    
    # Check if users exist
    cursor.execute("SELECT COUNT(*) as count FROM Users")
    users = cursor.fetchone()
    print(f"Users count: {users['count']}")
    
    # Check if products exist
    cursor.execute("SELECT COUNT(*) as count FROM Products")
    products = cursor.fetchone()
    print(f"Products count: {products['count']}")
    
    # Check if categories exist
    cursor.execute("SELECT COUNT(*) as count FROM Categories")
    categories = cursor.fetchone()
    print(f"Categories count: {categories['count']}")
    
    # Check if brands exist
    cursor.execute("SELECT COUNT(*) as count FROM Brands")
    brands = cursor.fetchone()
    print(f"Brands count: {brands['count']}")
    
    # Check if stores exist
    cursor.execute("SELECT COUNT(*) as count FROM Stores")
    stores = cursor.fetchone()
    print(f"Stores count: {stores['count']}")
    
    # Try to get some products
    cursor.execute("""
        SELECT 
            p.product_id,
            p.product_name,
            c.category_name,
            b.brand_name
        FROM Products p
        LEFT JOIN Categories c ON p.category_id = c.category_id
        LEFT JOIN Brands b ON p.brand_id = b.brand_id
        LIMIT 5
    """)
    prod_list = cursor.fetchall()
    print(f"\nSample products:")
    for p in prod_list:
        print(p)
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"Error: {e}")
