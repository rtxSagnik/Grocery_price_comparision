import mysql.connector
from mysql.connector import Error

try:
    # Connect to MySQL without selecting a database
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="SINU@2006"
    )
    cursor = conn.cursor()
    
    # Drop the old database
    print("Dropping old database...")
    cursor.execute("DROP DATABASE IF EXISTS groceryy")
    conn.commit()
    print("Old database dropped.")
    
    # Create the new database
    print("Creating new database...")
    cursor.execute("CREATE DATABASE IF NOT EXISTS groceryy")
    conn.commit()
    print("Database created.")
    
    # Switch to the new database
    cursor.execute("USE groceryy")
    
    # Read the SQL file
    print("Reading SQL file...")
    with open('database/database.sql', 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # Remove the CREATE DATABASE line since we already created it
    sql_content = sql_content.replace('CREATE DATABASE  groceryy;', '')
    sql_content = sql_content.replace('USE groceryy;', '')
    
    # Parse statements respecting DELIMITER changes
    statements = []
    current_statement = ""
    in_procedure = False
    
    for line in sql_content.split('\n'):
        line_stripped = line.strip()
        
        # Track if we're in a stored procedure/trigger
        if 'DELIMITER' in line_stripped:
            in_procedure = True
            continue
        
        if '$$' in line_stripped and in_procedure:
            in_procedure = False
            current_statement += line + "\n"
            continue
        
        current_statement += line + "\n"
        
        if line_stripped.endswith(';') and not in_procedure:
            statements.append(current_statement)
            current_statement = ""
    
    if current_statement.strip():
        statements.append(current_statement)
    
    successful = 0
    failed = 0
    
    for i, statement in enumerate(statements):
        statement = statement.strip()
        if not statement or statement.startswith('--') or statement.startswith('/*'):
            continue
        
        try:
            if 'DELIMITER' in statement:
                # Skip delimiter changes
                continue
            
            cursor.execute(statement)
            successful += 1
        except Error as e:
            failed += 1
            print(f"Error on statement {i}: {str(e)[:100]}")
            # Continue with next statement
    
    conn.commit()
    print(f"\nDatabase recreation completed!")
    print(f"Successful statements: {successful}")
    print(f"Failed statements: {failed}")
    
    # Verify the data
    print("\nVerifying data...")
    conn2 = mysql.connector.connect(
        host="localhost",
        user="root",
        password="SINU@2006",
        database="groceryy"
    )
    cursor2 = conn2.cursor(dictionary=True)
    
    cursor2.execute("SELECT COUNT(*) as count FROM Users")
    user_count = cursor2.fetchone()['count']
    print(f"✓ Users: {user_count}")
    
    cursor2.execute("SELECT COUNT(*) as count FROM Products")
    product_count = cursor2.fetchone()['count']
    print(f"✓ Products: {product_count}")
    
    cursor2.execute("SELECT COUNT(*) as count FROM Categories")
    cat_count = cursor2.fetchone()['count']
    print(f"✓ Categories: {cat_count}")
    
    cursor2.execute("SELECT COUNT(*) as count FROM Stores")
    store_count = cursor2.fetchone()['count']
    print(f"✓ Stores: {store_count}")
    
    # Show sample products
    cursor2.execute("""
        SELECT p.product_name, c.category_name, b.brand_name 
        FROM Products p
        LEFT JOIN Categories c ON p.category_id = c.category_id
        LEFT JOIN Brands b ON p.brand_id = b.brand_id
        LIMIT 3
    """)
    samples = cursor2.fetchall()
    if samples:
        print(f"\nSample products:")
        for p in samples:
            print(f"  - {p['product_name']} ({p['category_name']}, {p['brand_name']})")
    
    cursor2.close()
    conn2.close()
    
    cursor.close()
    conn.close()
    
    print("\n✓ All done! Restart the Flask app to see the changes.")
    
except Error as e:
    print(f"Database error: {e}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

