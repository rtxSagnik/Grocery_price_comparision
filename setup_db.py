import mysql.connector
import re

try:
    # Connect to MySQL
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="SINU@2006"
    )
    cursor = conn.cursor()
    cursor.execute("SET GLOBAL max_allowed_packet=67108864")
    
    print("Dropping old database...")
    cursor.execute("DROP DATABASE IF EXISTS groceryy")
    conn.commit()
    print("✓ Old database dropped")
    
    print("Creating new database...")
    cursor.execute("CREATE DATABASE groceryy")
    conn.commit()
    
    # Close and reconnect to the new database
    cursor.close()
    conn.close()
    
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="SINU@2006",
        database="groceryy"
    )
    cursor = conn.cursor()
    print("✓ Database created")
    
    # Read the SQL file
    print("Reading SQL file...")
    with open('database/database.sql', 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # Remove CREATE DATABASE and USE statements
    sql_content = re.sub(r'CREATE DATABASE.*?;', '', sql_content, flags=re.IGNORECASE | re.DOTALL)
    sql_content = re.sub(r'USE\s+groceryy\s*;', '', sql_content, flags=re.IGNORECASE)
    
    # Split by GO or semicolon for procedures, but handle multi-line statements carefully
    statements = []
    current_statement = ""
    in_procedure = False
    
    for line in sql_content.split('\n'):
        line_stripped = line.strip()
        
        # Track if we're in a stored procedure
        if 'DELIMITER' in line_stripped:
            in_procedure = True
            continue
        
        if '$$' in line_stripped and in_procedure:
            in_procedure = False
            current_statement += line + "\n"
            # Don't split yet, handle differently
            continue
        
        current_statement += line + "\n"
        
        if line_stripped.endswith(';') and not in_procedure:
            statements.append(current_statement)
            current_statement = ""
    
    if current_statement.strip():
        statements.append(current_statement)
    
    # Execute each statement
    print(f"Executing {len(statements)} statements...")
    successful = 0
    
    for i, stmt in enumerate(statements):
        stmt = stmt.strip()
        if not stmt or stmt.startswith('--') or stmt.startswith('/*'):
            continue
        
        try:
            if 'DELIMITER' in stmt:
                # Skip delimiter changes
                continue
            
            cursor.execute(stmt)
            successful += 1
            if (i + 1) % 10 == 0:
                print(f"  Executed {i + 1} statements...")
        except Exception as e:
            print(f"  Statement {i}: {str(e)[:100]}")
    
    conn.commit()
    print(f"✓ {successful} statements executed successfully")
    
    # Verify
    print("\nVerifying database contents:")
    cursor.execute("SELECT COUNT(*) as count FROM Users")
    print(f"  Users: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) as count FROM Products")
    print(f"  Products: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) as count FROM Categories")
    print(f"  Categories: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) as count FROM Stores")
    print(f"  Stores: {cursor.fetchone()[0]}")
    
    cursor.close()
    conn.close()
    
    print("\n✓ Database setup complete! Restart Flask app to see products.")
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
