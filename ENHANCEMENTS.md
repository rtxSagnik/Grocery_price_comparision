# Grocery Price Comparison - Enhanced Version

## Overview
This is an enhanced version of the Grocery Price Comparison application with support for multiple stores, comprehensive price comparison, usage tracking, and audit capabilities.

## What's New

### 🏪 New Stores
The application now compares prices across **5 major stores**:
- **Reliance Fresh** - Rating: 4.5/5
- **DMart** - Rating: 4.3/5
- **Big Bazaar** - Rating: 4.2/5
- **Carrefour** - Rating: 4.4/5
- **Local Supermarket** - Rating: 3.8/5

### 🛒 Expanded Product Catalog

#### Beverages (9 Products)
- Coffee (500g)
- Tea (250g)
- Coca-Cola (1L)
- Pepsi (1L)
- Orange Juice (1L)
- Coconut Water (200ml)
- Bournvita (500g)
- And more...

#### Snacks (8+ Products)
- Potato Chips (100g)
- Onion Rings (75g)
- Cheetos (100g)
- Doritos (80g)
- Biscuits (200g)
- Cookies (150g)
- Noodles (85g)
- Samosa (250g)

#### Dairy Products
- Milk (1L)
- Paneer (200g)
- Curd (500g)

### ✨ New Features

#### 1. **Usage Audit & Tracking**
- Track when the application/kit is accessed
- Log all comparison activities with timestamps
- Record IP addresses for security
- View complete audit trail by user

**Tables:**
- `Usage_Audit`: Records every action taken in the system
- `Price_History`: Maintains historical price changes

#### 2. **Stored Procedures** (8 Total)
Advanced SQL procedures for efficient data retrieval:

##### `LogProductComparison(user_id, product_id, action_type, ip_address)`
Logs product comparison activities to the audit trail.

##### `GetPriceComparison(product_id)`
Retrieves price comparison across all stores for a product.

##### `GetCategoryProducts(category_id)`
Gets all products in a category with price ranges across stores.

##### `GetUsageHistory(user_id, days)`
Retrieves audit trail for a specific user over the last N days.

##### `GetBestDeals(limit)`
Fetches products with highest discounts and best prices.

##### `CompareStores(product_id, store_ids)`
Compares specific product prices across selected stores.

##### `GetStoreComparison()`
Generates comprehensive store comparison statistics.

##### `GetPriceHistory(product_id, store_id)`
Shows price change history for a product in a store.

#### 3. **Database Triggers** (4 Total)

##### `update_price_history`
Automatically logs price changes to `Price_History` table whenever prices are updated.

##### `update_product_prices_timestamp`
Auto-updates timestamp whenever a product price record is modified.

##### `check_stock_quantity`
Validates that stock quantities are never negative.

##### `log_price_update_action`
Logs price update events to the audit trail.

#### 4. **DELIMITER Usage**
SQL delimiter (`DELIMITER //`) is properly used to mark procedure and trigger boundaries, enabling multi-statement definitions.

### 📊 New Pages & Views

1. **Category View** (`/category/<name>`)
   - Browse products by category
   - See price ranges across stores
   - Quick comparison access

2. **Best Deals** (`/best-deals`)
   - Top products with highest discounts
   - Display savings amount
   - Sort by discount percentage

3. **Store Comparison** (`/store-comparison`)
   - Compare store ratings and statistics
   - View average prices per store
   - See stock availability
   - Average discount information

4. **Price History** (`/price-history/<product_id>/<store_id>`)
   - Track price changes over time
   - View discount trends
   - Monitor price fluctuations

5. **Usage History** (`/usage-history`)
   - View audit trail with filters
   - Filter by time period (7/30/90/365 days)
   - See all user actions with timestamps
   - Track IP addresses

6. **Compare Stores** (`/compare-stores`)
   - Select specific product and stores
   - Get detailed comparison
   - Side-by-side pricing

7. **Enhanced Dashboard** (`/dashboard`)
   - Key statistics display
   - Store performance metrics
   - Recent activity counts
   - Quick action links

### 🔧 Backend Enhancements

#### New Flask Routes
```python
@app.route('/category/<category_name>')          # Browse by category
@app.route('/best-deals')                        # View best deals
@app.route('/store-comparison')                  # Compare stores
@app.route('/price-history/<id>/<store_id>')   # Price history
@app.route('/usage-history')                    # Audit trail
@app.route('/compare-stores', POST/GET)        # Store comparison tool
@app.route('/api/search')                       # Product search API
@app.route('/api/product-info/<id>')           # Product info API
@app.route('/api/stores')                       # Get stores list
@app.route('/api/categories')                   # Get categories list
```

#### Usage Logging System
- Automatic logging of all user actions
- IP address tracking
- Timestamp recording
- User identification
- Action type categorization

#### Database Schema Enhancements
- **Usage_Audit Table**: Tracks every action with user, product, store, timestamp, and IP
- **Price_History Table**: Maintains complete price change history
- **Indexes**: Optimized queries on commonly searched fields

### 🎯 Key SQL Features Used

1. **DELIMITER**: Multi-line procedure/trigger definitions
2. **Stored Procedures**: 8 complex queries for data retrieval
3. **Triggers**: 4 automatic data management triggers
4. **Indexes**: Performance optimization on audit tables
5. **Joins**: Multi-table relationships for comprehensive queries
6. **Aggregations**: Group by, count, avg, min, max functions
7. **Date Functions**: DATE_SUB, NOW() for time-based queries
8. **Conditional Logic**: IF/ELSE statements in procedures
9. **Subqueries**: Nested queries in procedures

### 🌐 API Endpoints

#### Search API
```
GET /api/search?q=coffee
Returns: List of products matching query
```

#### Product Info API
```
GET /api/product-info/<product_id>
Returns: Complete product details with all store prices
```

#### Stores API
```
GET /api/stores
Returns: List of all stores with ratings
```

#### Categories API
```
GET /api/categories
Returns: List of all product categories
```

### 📈 Dashboard Metrics

The dashboard now displays:
- Total number of products
- Total number of stores
- Total registered users
- Recent comparisons (last 7 days)
- Store-wise statistics:
  - Average price
  - Number of products
  - In-stock items count
  - Average discount percentage
  - Store ratings and locations

### 🔐 Audit & Compliance

The system tracks:
- **When**: Every action timestamp
- **Who**: User identification
- **Where**: IP address logging
- **What**: Action type and target product/store
- **Duration**: Session information

Perfect for compliance, analytics, and usage monitoring!

## Installation & Setup

### 1. Database Setup
```bash
mysql -u root -p < database/database.sql
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Application
```bash
python app.py
```

### 4. Access Application
Open browser and navigate to: `http://localhost:5000`

## File Structure
```
final_grocery_price_comparison_project/
├── app.py                          # Enhanced Flask application
├── requirements.txt                # Dependencies
├── database/
│   └── database.sql               # Enhanced schema with SP & triggers
├── static/
│   └── style.css                  # Styling
└── templates/
    ├── index.html                 # Home page (enhanced)
    ├── products.html              # Products with filters (updated)
    ├── compare.html               # Price comparison (updated)
    ├── category.html              # NEW - Category view
    ├── best_deals.html            # NEW - Best deals
    ├── store_comparison.html      # NEW - Store comparison
    ├── price_history.html         # NEW - Price history
    ├── usage_history.html         # NEW - Usage audit
    ├── compare_stores.html        # NEW - Store comparison tool
    └── dashboard.html             # Dashboard (enhanced)
```

## Database Enhancements Summary

### Tables Added/Modified
- `Usage_Audit`: NEW - Complete activity logging
- `Price_History`: NEW - Price change tracking
- Product & Store data: EXPANDED with more items

### Stored Procedures (8)
All procedures use complex logic with:
- Parameter handling
- Multiple joins
- Aggregation functions
- Sorting and limiting

### Triggers (4)
- Automatic price history maintenance
- Timestamp management
- Data validation
- Audit logging

### Delimiters & Advanced SQL
- DELIMITER // for multi-line definitions
- Complex SELECT statements
- SET operations
- SIGNAL for error handling
- Recursive subqueries

## Usage Examples

### View Beverages
```
Navigate to: Home → Quick Links → 🥤 Beverages
Or: /products?category=Beverages
```

### Compare DMart & Reliance Fresh
```
Go to: Store Comparison
Select: Product, then both stores
Compare: Prices, discounts, availability
```

### Check Usage Audit
```
Navigate to: 📊 Usage Audit
Filter by: 7/30/90/365 days
View: All actions, timestamps, IP addresses
```

### Find Best Deals
```
Go to: 🎉 Best Deals
Sort by: Highest discount
Save: Money by buying smartest!
```

## Key Metrics Available

For each product across stores, you can see:
- Original price
- Discount percentage
- Final price after discount
- Savings amount
- Stock quantity
- Availability status

For each store:
- Average price
- Average discount
- Total products
- In-stock items
- Store rating
- Location

For usage:
- Total actions logged
- Time-based filtering
- User activity tracking
- IP addresses
- Action categories

## Performance Features

- **Indexes**: Speed up audit trail queries
- **Stored Procedures**: Optimized data retrieval
- **Triggers**: Automatic maintenance
- **Caching**: Frontend data caching
- **API Endpoints**: Fast JSON responses

## Future Enhancements

- User authentication & login
- Wishlist functionality
- Price alerts
- Mobile app
- Advanced analytics
- Export to CSV/PDF
- Real-time price updates via WebSocket
- Notification system

## Database Performance Tips

1. Stored procedures reduce network traffic
2. Triggers ensure data consistency
3. Indexes speed up searches
4. Triggers auto-update timestamps
5. Audit logging for compliance

## Support & Documentation

All stored procedures are well-documented with parameters:
- Input parameters with types
- Return values and structure
- Use cases and examples

---

**Version**: 2.0 Enhanced  
**Last Updated**: 2024  
**Features**: 20+ new components, 8 stored procedures, 4 triggers, audit logging
