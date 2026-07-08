# Quick Start Guide - Grocery Price Comparison

## Prerequisites
- Python 3.7+
- MySQL Server running
- pip package manager

## Setup Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Create Database
Open MySQL command line and run:
```bash
mysql -u root -p < database/database.sql
```

When prompted, enter your MySQL password (default in code: SINU@2006)

### Step 3: Update Database Credentials (if different)
Edit `app.py` and update:
```python
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_PASSWORD",  # Change this
    database="grocery_app"
)
```

### Step 4: Run the Application
```bash
python app.py
```

### Step 5: Access the Application
Open your browser and go to:
```
http://localhost:5000
```

## Features Overview

### Navigation
- **Home** - Project overview and features
- **Products** - Browse all products (filter by category)
- **Best Deals** - Highest discount items
- **Store Comparison** - Compare store ratings & stats
- **Dashboard** - Analytics and statistics

### Key Sections

#### 🛒 Beverages (9 Products)
- Coffee, Tea, Soft Drinks, Juices, Energy Drinks
- Compare across: Reliance Fresh, DMart, Big Bazaar, Carrefour

#### 🍿 Snacks (8+ Products)
- Chips, Biscuits, Cookies, Noodles, Samosa
- Real-time pricing from 5 stores

#### 📊 Dashboard Features
- Store comparison with ratings
- Product availability status
- Average prices per store
- Usage audit trail

### Usage Tracking
All actions are logged with:
- Timestamp (when)
- IP Address (where from)
- Action Type (what)
- Product/Store involved

View at: `/usage-history`

## Database Overview

### Stored Procedures (8 total)
These run complex queries automatically:

1. `GetPriceComparison()` - Compare product across stores
2. `GetCategoryProducts()` - Browse by category
3. `GetBestDeals()` - Find best offers
4. `GetStoreComparison()` - Store statistics
5. `GetPriceHistory()` - Price trends
6. `GetUsageHistory()` - Audit trail
7. `CompareStores()` - Custom store comparison
8. `LogProductComparison()` - Log user actions

### Automatic Triggers (4 total)
These work without manual intervention:

1. Auto-updates price history when prices change
2. Auto-updates timestamps on modifications
3. Validates stock quantities
4. Logs price changes to audit trail

### Tables
- **Products** - 18 items with brand & category
- **Stores** - 5 major stores with ratings
- **Product_Prices** - Pricing across stores
- **Categories** - Dairy, Beverages, Snacks
- **Usage_Audit** - Activity logging
- **Price_History** - Price change tracking

## API Endpoints

### Search Products
```
GET /api/search?q=coffee
```

### Get Product Details
```
GET /api/product-info/1
```

### List Stores
```
GET /api/stores
```

### List Categories
```
GET /api/categories
```

## Common Tasks

### Compare Coke prices across stores
1. Go to Products
2. Find Coca-Cola
3. Click "Compare Prices"
4. See all 5 stores with prices

### Find Best Snack Deals
1. Click "Best Deals"
2. Find highest discount
3. Check savings amount
4. Go to that store

### Check App Usage
1. Click "Usage Audit"
2. Filter by days (7/30/90/365)
3. See all actions with timestamps

### Compare Specific Stores
1. Go to "Store Comparison" 
2. Select product
3. Choose stores
4. Click "Compare Prices"

## Troubleshooting

### Connection Error
Check MySQL is running:
```bash
# Windows
net start MySQL80

# Linux
sudo service mysql start

# Mac
brew services start mysql
```

### Port 5000 Already in Use
Change port in app.py:
```python
app.run(debug=True, port=5001)  # Use 5001 instead
```

### Database Password Error
Update password in app.py line 8:
```python
password="YOUR_ACTUAL_PASSWORD",
```

## File Structure
```
final_grocery_price_comparison_project/
├── app.py                    # Main Flask application
├── requirements.txt          # Python packages
├── database/
│   └── database.sql         # Database schema + data
├── templates/               # HTML pages
│   ├── index.html
│   ├── products.html
│   ├── compare.html
│   ├── category.html
│   ├── best_deals.html
│   ├── store_comparison.html
│   ├── price_history.html
│   ├── usage_history.html
│   ├── compare_stores.html
│   └── dashboard.html
├── static/
│   └── style.css            # Styling
├── ENHANCEMENTS.md          # Detailed docs
└── QUICKSTART.md            # This file
```

## Next Steps

1. ✅ Setup database
2. ✅ Install requirements
3. ✅ Run app.py
4. ✅ Open localhost:5000
5. ✅ Browse products
6. ✅ Compare prices
7. ✅ Check audit trail
8. ✅ View analytics

## Support

For detailed documentation, see: `ENHANCEMENTS.md`

For issues:
1. Check MySQL is running
2. Verify database credentials
3. Check Python version (3.7+)
4. Review Flask logs

---
Ready to compare grocery prices! 🛒📊
