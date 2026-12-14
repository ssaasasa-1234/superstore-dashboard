from flask import Flask, render_template, request, jsonify # type: ignore
import sqlite3
from pathlib import Path
import os
from pathlib import Path

app = Flask(__name__)
BASE = Path(__file__).resolve().parent
DB = BASE / 'data' / 'superstore.db'
FILTER_COLUMNS = {
    'year': 'Year', 'market': 'Market', 'region': 'Region',
    'category': 'Category', 'segment': 'Segment', 'ship_mode': 'Ship.Mode'
}

def get_connection():
    if not DB.exists():
        raise FileNotFoundError('Database not found. Run: python init_db.py')
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def get_filters():
    return {key: request.args.get(key, 'All') for key in FILTER_COLUMNS}

def where_clause(filters):
    conditions, params = [], []
    for key, column in FILTER_COLUMNS.items():
        value = filters.get(key, 'All')
        if value and value != 'All':
            conditions.append(f'"{column}" = ?')
            params.append(int(value) if key == 'year' else value)
    return (' WHERE ' + ' AND '.join(conditions) if conditions else ''), params

@app.route('/')
def home():
    con = get_connection()
    options = {}
    for key, column in FILTER_COLUMNS.items():
        options[key] = [row[0] for row in con.execute(
            f'SELECT DISTINCT "{column}" FROM orders WHERE "{column}" IS NOT NULL ORDER BY "{column}"'
        )]
    con.close()
    return render_template('index.html', options=options)

@app.get('/api/dashboard')
def dashboard_data():
    filters = get_filters()
    where, params = where_clause(filters)
    con = get_connection()

    kpi = con.execute(f'''SELECT
        COALESCE(SUM(Sales),0) AS sales,
        COALESCE(SUM(Profit),0) AS profit,
        COALESCE(SUM(Quantity),0) AS units,
        COUNT(DISTINCT "Order.ID") AS orders,
        CASE WHEN COALESCE(SUM(Sales),0)=0 THEN 0
             ELSE SUM(Profit)*100.0/SUM(Sales) END AS margin,
        COUNT(DISTINCT "Customer.ID") AS customers
        FROM orders{where}''', params).fetchone()

    def rows(sql):
        return [dict(row) for row in con.execute(sql, params).fetchall()]

    trend = rows(f'''SELECT substr("Order.Date",1,7) AS month,
        SUM(Sales) AS sales, SUM(Profit) AS profit
        FROM orders{where} GROUP BY month ORDER BY month''')
    subcategory = rows(f'''SELECT "Sub.Category" AS name, SUM(Profit) AS profit
        FROM orders{where} GROUP BY "Sub.Category" ORDER BY profit''')
    segments = rows(f'''SELECT Segment AS name, SUM(Sales) AS sales
        FROM orders{where} GROUP BY Segment ORDER BY sales DESC''')
    products = rows(f'''SELECT "Product.Name" AS name, SUM(Sales) AS sales
        FROM orders{where} GROUP BY "Product.Name" ORDER BY sales DESC LIMIT 10''')
    discount = rows(f'''SELECT Discount AS discount, Category AS category,
        SUM(Profit) AS profit, SUM(Sales) AS sales
        FROM orders{where} GROUP BY Discount, Category ORDER BY Discount''')
    markets = rows(f'''SELECT Market AS name, SUM(Sales) AS sales, SUM(Profit) AS profit
        FROM orders{where} GROUP BY Market ORDER BY sales DESC''')
    shipping = rows(f'''SELECT "Ship.Mode" AS name, COUNT(DISTINCT "Order.ID") AS orders
        FROM orders{where} GROUP BY "Ship.Mode" ORDER BY orders DESC''')
    categories = rows(f'''SELECT Category AS name, SUM(Sales) AS sales, SUM(Profit) AS profit
        FROM orders{where} GROUP BY Category ORDER BY sales DESC''')
    con.close()
    return jsonify(kpis=dict(kpi), trend=trend, subcategory=subcategory,
                   segments=segments, products=products, discount=discount,
                   markets=markets, shipping=shipping, categories=categories,
                   active_filters=filters)

@app.get('/health')
def health():
    return jsonify(status='ok', database_exists=DB.exists())

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
