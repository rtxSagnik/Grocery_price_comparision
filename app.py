from flask import Flask, render_template, request, jsonify
import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
import os

app = Flask(__name__)

# Database connection
def get_db_connection():
    """Establish database connection"""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="SINU@2006",
            database="groceryyyy"
        )
        return conn
    except Error as e:
        print(f"Database connection error: {e}")
        return None

conn = get_db_connection()

def fetch_proc_results(proc_name, args):
    """Call a stored procedure and fetch all result rows."""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc(proc_name, args)
        results = []
        for result in cursor.stored_results():
            results.extend(result.fetchall())
        return results
    except Exception as e:
        print(f"Stored procedure error: {e}")
        return []

def get_user_ip():
    """Get client IP address"""
    if request.environ.get('HTTP_X_FORWARDED_FOR'):
        return request.environ['HTTP_X_FORWARDED_FOR'].split(',')[0]
    return request.remote_addr

def log_usage(user_id, product_id, action_type, store_id=None):
    """Log user action to audit trail"""
    try:
        cursor = conn.cursor(dictionary=True)
        ip_address = get_user_ip()
        if store_id:
            cursor.execute("""
                INSERT INTO Usage_Audit (user_id, product_id, store_id, action_type, ip_address, accessed_at)
                VALUES (%s, %s, %s, %s, %s, NOW())
            """, (user_id, product_id, store_id, action_type, ip_address))
        else:
            cursor.execute("""
                INSERT INTO Usage_Audit (user_id, product_id, action_type, ip_address, accessed_at)
                VALUES (%s, %s, %s, %s, NOW())
            """, (user_id, product_id, action_type, ip_address))
        conn.commit()
    except Exception as e:
        print(f"Error logging usage: {e}")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/products')
def products():
    category = request.args.get('category')
    cursor = conn.cursor(dictionary=True)
    
    if category and category != 'all':
        query = '''
        SELECT 
            p.product_id,
            p.product_name,
            p.image_url,
            c.category_name,
            b.brand_name,
            p.unit
        FROM Products p
        JOIN Categories c ON p.category_id = c.category_id
        JOIN Brands b ON p.brand_id = b.brand_id
        WHERE c.category_name = %s AND p.is_active = TRUE
        ORDER BY p.product_name
        '''
        cursor.execute(query, (category,))
    else:
        query = '''
        SELECT 
            p.product_id,
            p.product_name,
            p.image_url,
            c.category_name,
            b.brand_name,
            p.unit
        FROM Products p
        JOIN Categories c ON p.category_id = c.category_id
        JOIN Brands b ON p.brand_id = b.brand_id
        WHERE p.is_active = TRUE
        ORDER BY p.product_name
        '''
        cursor.execute(query)
    
    data = cursor.fetchall()
    
    # Get categories for filter
    cursor.execute("SELECT DISTINCT category_name FROM Categories ORDER BY category_name")
    categories = cursor.fetchall()
    
    log_usage(1, None, 'VIEW_PRODUCTS_LIST')
    
    return render_template('products.html', products=data, categories=categories, selected_category=category or 'all')

@app.route('/compare/<int:product_id>')
def compare(product_id):
    """Compare product prices across all stores using stored procedure"""
    try:
        data = fetch_proc_results('GetPriceComparison', [product_id])
        
        if not data:
            return render_template('compare.html', prices=[], error="Product not found")
        
        # Get product name
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT product_name FROM Products WHERE product_id = %s", (product_id,))
        product = cursor.fetchone()
        
        log_usage(1, product_id, 'COMPARE_PRICES')
        
        return render_template('compare.html', prices=data, product_name=product['product_name'] if product else 'Product')
    except Exception as e:
        print(f"Error in compare: {e}")
        return render_template('compare.html', prices=[], error=str(e))

@app.route('/compare-stores', methods=['GET', 'POST'])
def compare_stores():
    """Compare specific product across selected stores"""
    cursor = conn.cursor(dictionary=True)
    
    if request.method == 'POST':
        product_id = request.json.get('product_id')
        store_ids = request.json.get('store_ids')  # comma-separated
        
        try:
            data = fetch_proc_results('CompareStores', [product_id, store_ids])
            
            log_usage(1, product_id, 'COMPARE_STORES', None)
            
            return jsonify({'success': True, 'data': data})
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    # GET: Show store comparison form
    cursor.execute("SELECT store_id, store_name FROM Stores WHERE is_active = TRUE ORDER BY store_name")
    stores = cursor.fetchall()
    
    cursor.execute("""
        SELECT p.product_id, p.product_name, c.category_name 
        FROM Products p
        JOIN Categories c ON p.category_id = c.category_id
        WHERE p.is_active = TRUE
        ORDER BY c.category_name, p.product_name
    """)
    products = cursor.fetchall()
    
    return render_template('compare_stores.html', stores=stores, products=products)

@app.route('/category/<category_name>')
def category(category_name):
    """Get products by category with comparisons"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT category_id FROM Categories WHERE category_name = %s", (category_name,))
        cat = cursor.fetchone()
        
        if not cat:
            return render_template('category.html', products=[], category_name=category_name, error="Category not found")
        
        data = fetch_proc_results('GetCategoryProducts', [cat['category_id']])
        
        log_usage(1, None, f'VIEW_CATEGORY_{category_name}')
        
        return render_template('category.html', products=data, category_name=category_name)
    except Exception as e:
        print(f"Error in category: {e}")
        return render_template('category.html', products=[], category_name=category_name, error=str(e))

@app.route('/best-deals')
def best_deals():
    """Get best deals (highest discounts)"""
    try:
        data = fetch_proc_results('GetBestDeals', [20])  # Top 20 deals
        
        log_usage(1, None, 'VIEW_BEST_DEALS')
        
        return render_template('best_deals.html', deals=data)
    except Exception as e:
        print(f"Error in best_deals: {e}")
        return render_template('best_deals.html', deals=[], error=str(e))

@app.route('/store-comparison')
def store_comparison():
    """Get comparison statistics across all stores"""
    try:
        data = fetch_proc_results('GetStoreComparison', [])
        
        log_usage(1, None, 'VIEW_STORE_COMPARISON')
        
        return render_template('store_comparison.html', stores=data)
    except Exception as e:
        print(f"Error in store_comparison: {e}")
        return render_template('store_comparison.html', stores=[], error=str(e))

@app.route('/price-history/<int:product_id>/<int:store_id>')
def price_history(product_id, store_id):
    """Get price history for a product in a specific store"""
    try:
        history = fetch_proc_results('GetPriceHistory', [product_id, store_id])
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.product_name, s.store_name 
            FROM Products p, Stores s
            WHERE p.product_id = %s AND s.store_id = %s
        """, (product_id, store_id))
        info = cursor.fetchone()
        
        log_usage(1, product_id, 'VIEW_PRICE_HISTORY', store_id)
        
        return render_template('price_history.html', 
                             history=history, 
                             product_name=info['product_name'] if info else 'Product',
                             store_name=info['store_name'] if info else 'Store')
    except Exception as e:
        print(f"Error in price_history: {e}")
        return render_template('price_history.html', history=[], error=str(e))

@app.route('/dashboard')
def dashboard():
    """Enhanced dashboard with statistics"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) AS total_products FROM Products")
        products = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) AS total_stores FROM Stores")
        stores = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) AS total_users FROM Users")
        users = cursor.fetchone()
        
        # Usage statistics - Check if table exists first
        try:
            cursor.execute("""
                SELECT COUNT(*) AS total_comparisons FROM Usage_Audit 
                WHERE action_type = 'COMPARE_PRICES' 
                AND accessed_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            """)
            recent_comparisons = cursor.fetchone()
        except:
            recent_comparisons = {'total_comparisons': 0}
        
        # Store statistics
        try:
            store_stats = fetch_proc_results('GetStoreComparison', [])
        except:
            store_stats = []
        
        log_usage(1, None, 'VIEW_DASHBOARD')

        return render_template(
            'dashboard.html',
            products=products,
            stores=stores,
            users=users,
            recent_comparisons=recent_comparisons,
            store_stats=store_stats
        )
    except Exception as e:
        print(f"Error in dashboard: {e}")
        return render_template('dashboard.html', 
                             products={'total_products': 0},
                             stores={'total_stores': 0},
                             users={'total_users': 0},
                             recent_comparisons={'total_comparisons': 0},
                             error=str(e))

@app.route('/usage-history')
def usage_history():
    """View usage audit trail"""
    try:
        user_id = request.args.get('user_id', 1)
        days = request.args.get('days', 30, type=int)
        
        history = fetch_proc_results('GetUsageHistory', [user_id, days])
        
        return render_template('usage_history.html', history=history, days=days)
    except Exception as e:
        print(f"Error in usage_history: {e}")
        return render_template('usage_history.html', history=[], error=str(e))

@app.route('/api/search')
def api_search():
    """Search products by name"""
    query = request.args.get('q', '')
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT product_id, product_name, category_id FROM Products
            WHERE product_name LIKE %s AND is_active = TRUE
            LIMIT 10
        """, (f'%{query}%',))
        results = cursor.fetchall()
        
        log_usage(1, None, f'SEARCH_{query}')
        
        return jsonify({'success': True, 'results': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/product-info/<int:product_id>')
def api_product_info(product_id):
    """Get detailed product info with all store prices"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.product_id, p.product_name, p.description, p.unit, 
                   c.category_name, b.brand_name
            FROM Products p
            JOIN Categories c ON p.category_id = c.category_id
            JOIN Brands b ON p.brand_id = b.brand_id
            WHERE p.product_id = %s
        """, (product_id,))
        product = cursor.fetchone()
        
        prices = fetch_proc_results('GetPriceComparison', [product_id])
        
        log_usage(1, product_id, 'VIEW_PRODUCT_DETAILS')
        
        return jsonify({'success': True, 'product': product, 'prices': prices})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/categories')
def api_categories():
    """Get list of all categories"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT category_id, category_name FROM Categories ORDER BY category_name")
        categories = cursor.fetchall()
        return jsonify({'success': True, 'categories': categories})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# ============================================================================
# PRODUCTS CRUD OPERATIONS
# ============================================================================

@app.route('/admin/products')
def admin_products():
    """Admin page for managing products"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.product_id, p.product_name, p.unit, c.category_name, 
                   b.brand_name
            FROM Products p
            JOIN Categories c ON p.category_id = c.category_id
            JOIN Brands b ON p.brand_id = b.brand_id
            ORDER BY p.product_name
        """)
        products = cursor.fetchall()
        
        cursor.execute("SELECT category_id, category_name FROM Categories ORDER BY category_name")
        categories = cursor.fetchall()
        
        cursor.execute("SELECT brand_id, brand_name FROM Brands ORDER BY brand_name")
        brands = cursor.fetchall()
        
        return render_template('admin_products.html', products=products, categories=categories, brands=brands)
    except Exception as e:
        return render_template('admin_products.html', error=str(e), products=[], categories=[], brands=[])

@app.route('/api/products')
def api_get_products():
    """Get all products (JSON)"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.product_id, p.product_name, p.unit, c.category_name, 
                   b.brand_name, p.is_active
            FROM Products p
            JOIN Categories c ON p.category_id = c.category_id
            JOIN Brands b ON p.brand_id = b.brand_id
            WHERE p.is_active = TRUE
            ORDER BY p.product_name
        """)
        products = cursor.fetchall()
        return jsonify({'success': True, 'products': products})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/products/add', methods=['POST'])
def api_add_product():
    """Create new product - LIVE MySQL sync"""
    try:
        data = request.get_json()
        
        # Validation
        if not all(k in data for k in ['product_name', 'category_id', 'brand_id', 'unit']):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        cursor = conn.cursor(dictionary=True)
        
        # Use prepared statement to prevent SQL injection
        cursor.execute("""
            INSERT INTO Products (product_name, category_id, brand_id, unit, description, is_active)
            VALUES (%s, %s, %s, %s, %s, TRUE)
        """, (
            data['product_name'],
            int(data['category_id']),
            int(data['brand_id']),
            data['unit'],
            data.get('description', '')
        ))
        
        conn.commit()
        product_id = cursor.lastrowid
        
        log_usage(1, product_id, 'CREATE_PRODUCT')
        
        return jsonify({
            'success': True, 
            'message': 'Product added successfully',
            'product_id': product_id
        }), 201
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>/update', methods=['PUT'])
def api_update_product(product_id):
    """Update product - LIVE MySQL sync"""
    try:
        data = request.get_json()
        
        cursor = conn.cursor(dictionary=True)
        
        # Build dynamic update query
        updates = []
        values = []
        
        if 'product_name' in data:
            updates.append("product_name = %s")
            values.append(data['product_name'])
        if 'category_id' in data:
            updates.append("category_id = %s")
            values.append(int(data['category_id']))
        if 'brand_id' in data:
            updates.append("brand_id = %s")
            values.append(int(data['brand_id']))
        if 'unit' in data:
            updates.append("unit = %s")
            values.append(data['unit'])
        if 'description' in data:
            updates.append("description = %s")
            values.append(data['description'])
        
        if not updates:
            return jsonify({'success': False, 'error': 'No fields to update'}), 400
        
        values.append(product_id)
        
        query = f"UPDATE Products SET {', '.join(updates)} WHERE product_id = %s"
        cursor.execute(query, values)
        conn.commit()
        
        log_usage(1, product_id, 'UPDATE_PRODUCT')
        
        return jsonify({'success': True, 'message': 'Product updated successfully'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>/delete', methods=['DELETE'])
def api_delete_product(product_id):
    """Delete product - LIVE MySQL sync (soft delete/hard delete)"""
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Check if product exists
        cursor.execute("SELECT product_id FROM Products WHERE product_id = %s", (product_id,))
        if not cursor.fetchone():
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        # Hard delete (remove from database)
        cursor.execute("DELETE FROM Products WHERE product_id = %s", (product_id,))
        conn.commit()
        
        log_usage(1, product_id, 'DELETE_PRODUCT')
        
        return jsonify({'success': True, 'message': 'Product deleted successfully'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# STORES CRUD OPERATIONS
# ============================================================================

@app.route('/admin/stores')
def admin_stores():
    """Admin page for managing stores"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT store_id, store_name, location, contact_number, rating
            FROM Stores
            ORDER BY store_name
        """)
        stores = cursor.fetchall()
        return render_template('admin_stores.html', stores=stores)
    except Exception as e:
        return render_template('admin_stores.html', error=str(e), stores=[])

@app.route('/api/stores')
def api_get_stores():
    """Get all stores (JSON)"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT store_id, store_name, location, contact_number, rating
            FROM Stores
            ORDER BY store_name
        """)
        stores = cursor.fetchall()
        return jsonify({'success': True, 'stores': stores})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/stores/add', methods=['POST'])
def api_add_store():
    """Create new store - LIVE MySQL sync"""
    try:
        data = request.get_json()
        
        # Validation
        if not all(k in data for k in ['store_name', 'location']):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        cursor = conn.cursor(dictionary=True)
        
        # Use prepared statement
        cursor.execute("""
            INSERT INTO Stores (store_name, location, contact_number, rating, is_active)
            VALUES (%s, %s, %s, %s, TRUE)
        """, (
            data['store_name'],
            data['location'],
            data.get('contact_number', ''),
            float(data.get('rating', 4.0))
        ))
        
        conn.commit()
        store_id = cursor.lastrowid
        
        log_usage(1, None, 'CREATE_STORE')
        
        return jsonify({
            'success': True, 
            'message': 'Store added successfully',
            'store_id': store_id
        }), 201
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stores/<int:store_id>/update', methods=['PUT'])
def api_update_store(store_id):
    """Update store - LIVE MySQL sync"""
    try:
        data = request.get_json()
        
        cursor = conn.cursor(dictionary=True)
        
        updates = []
        values = []
        
        if 'store_name' in data:
            updates.append("store_name = %s")
            values.append(data['store_name'])
        if 'location' in data:
            updates.append("location = %s")
            values.append(data['location'])
        if 'contact_number' in data:
            updates.append("contact_number = %s")
            values.append(data['contact_number'])
        if 'rating' in data:
            updates.append("rating = %s")
            values.append(float(data['rating']))
        
        if not updates:
            return jsonify({'success': False, 'error': 'No fields to update'}), 400
        
        values.append(store_id)
        
        query = f"UPDATE Stores SET {', '.join(updates)} WHERE store_id = %s"
        cursor.execute(query, values)
        conn.commit()
        
        log_usage(1, None, 'UPDATE_STORE')
        
        return jsonify({'success': True, 'message': 'Store updated successfully'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stores/<int:store_id>/delete', methods=['DELETE'])
def api_delete_store(store_id):
    """Delete store - LIVE MySQL sync"""
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Check if store exists
        cursor.execute("SELECT store_id FROM Stores WHERE store_id = %s", (store_id,))
        if not cursor.fetchone():
            return jsonify({'success': False, 'error': 'Store not found'}), 404
        
        # Hard delete
        cursor.execute("DELETE FROM Stores WHERE store_id = %s", (store_id,))
        conn.commit()
        
        log_usage(1, None, 'DELETE_STORE')
        
        return jsonify({'success': True, 'message': 'Store deleted successfully'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# PRICES CRUD OPERATIONS
# ============================================================================

@app.route('/admin/prices')
def admin_prices():
    """Admin page for managing prices"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT pp.price_id, p.product_name, s.store_name, pp.price, 
                   pp.discount_percent, pp.stock_quantity, pp.availability_status
            FROM Product_Prices pp
            JOIN Products p ON pp.product_id = p.product_id
            JOIN Stores s ON pp.store_id = s.store_id
            ORDER BY p.product_name, s.store_name
        """)
        prices = cursor.fetchall()
        
        cursor.execute("SELECT product_id, product_name FROM Products ORDER BY product_name")
        products = cursor.fetchall()
        
        cursor.execute("SELECT store_id, store_name FROM Stores ORDER BY store_name")
        stores = cursor.fetchall()
        
        return render_template('admin_prices.html', prices=prices, products=products, stores=stores)
    except Exception as e:
        return render_template('admin_prices.html', error=str(e), prices=[], products=[], stores=[])

@app.route('/api/prices')
def api_get_prices():
    """Get all prices with product and store info (JSON)"""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT pp.price_id, pp.product_id, pp.store_id, p.product_name, 
                   s.store_name, pp.price, pp.discount_percent, pp.stock_quantity, 
                   pp.availability_status, pp.updated_at
            FROM Product_Prices pp
            JOIN Products p ON pp.product_id = p.product_id
            JOIN Stores s ON pp.store_id = s.store_id
            ORDER BY p.product_name, s.store_name
        """)
        prices = cursor.fetchall()
        return jsonify({'success': True, 'prices': prices})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/prices/add', methods=['POST'])
def api_add_price():
    """Create new price entry - LIVE MySQL sync"""
    try:
        data = request.get_json()
        
        # Validation
        required = ['product_id', 'store_id', 'price', 'stock_quantity']
        if not all(k in data for k in required):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            INSERT INTO Product_Prices 
            (product_id, store_id, price, stock_quantity, discount_percent, availability_status)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            int(data['product_id']),
            int(data['store_id']),
            float(data['price']),
            int(data['stock_quantity']),
            float(data.get('discount_percent', 0)),
            data.get('availability_status', 'In Stock')
        ))
        
        conn.commit()
        price_id = cursor.lastrowid
        
        log_usage(1, int(data['product_id']), 'CREATE_PRICE')
        
        return jsonify({
            'success': True, 
            'message': 'Price added successfully',
            'price_id': price_id
        }), 201
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/prices/<int:price_id>/update', methods=['PUT'])
def api_update_price(price_id):
    """Update price - LIVE MySQL sync"""
    try:
        data = request.get_json()
        
        cursor = conn.cursor(dictionary=True)
        
        updates = []
        values = []
        
        if 'price' in data:
            updates.append("price = %s")
            values.append(float(data['price']))
        if 'discount_percent' in data:
            updates.append("discount_percent = %s")
            values.append(float(data['discount_percent']))
        if 'stock_quantity' in data:
            updates.append("stock_quantity = %s")
            values.append(int(data['stock_quantity']))
        if 'availability_status' in data:
            updates.append("availability_status = %s")
            values.append(data['availability_status'])
        
        if not updates:
            return jsonify({'success': False, 'error': 'No fields to update'}), 400
        
        values.append(price_id)
        
        query = f"UPDATE Product_Prices SET {', '.join(updates)} WHERE price_id = %s"
        cursor.execute(query, values)
        conn.commit()
        
        log_usage(1, None, 'UPDATE_PRICE')
        
        return jsonify({'success': True, 'message': 'Price updated successfully'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/prices/<int:price_id>/delete', methods=['DELETE'])
def api_delete_price(price_id):
    """Delete price - LIVE MySQL sync"""
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Check if price exists
        cursor.execute("SELECT price_id FROM Product_Prices WHERE price_id = %s", (price_id,))
        if not cursor.fetchone():
            return jsonify({'success': False, 'error': 'Price entry not found'}), 404
        
        cursor.execute("DELETE FROM Product_Prices WHERE price_id = %s", (price_id,))
        conn.commit()
        
        log_usage(1, None, 'DELETE_PRICE')
        
        return jsonify({'success': True, 'message': 'Price deleted successfully'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# EXISTING ROUTES (KEPT FOR COMPATIBILITY)
# ============================================================================

if __name__ == '__main__':
    app.run(debug=True)
