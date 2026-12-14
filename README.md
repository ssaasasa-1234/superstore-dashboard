# Global Superstore Sales & Profitability Dashboard

An interactive business intelligence dashboard built with **Flask, SQLite, and amCharts 5** using the supplied Global Superstore dataset (51,290 records, 2011–2014).

## Features
- KPI cards: Sales, Profit, Profit Margin, Orders, and Customers.
- Six interactive filters: Year, Market, Region, Category, Segment, and Shipping Mode.
- Seven visualizations: monthly Sales & Profit trend, Profit by Sub-Category, Sales by Segment, Top 10 Products, Sales by Market, Orders by Shipping Mode, and Discount vs. Profit.
- All charts and KPIs update together when filters change.
- SQLite database is created locally from the included original CSV ZIP.

## Run locally
1. Extract this ZIP file.
2. Install Python 3.9 or newer.
3. Open a terminal in this folder.
4. Run `pip install -r requirements.txt`.
5. Run `python init_db.py` to build the SQLite database.
6. Run `python app.py`.
7. Open `http://127.0.0.1:5000` in your browser.

The browser needs internet access to load the amCharts 5 library from its CDN. The dashboard reads its data from the SQLite database through the Flask `/api/dashboard` endpoint.

## Deployment note
The supplied package runs locally. If the instructor requires a publicly accessible remote server, deploy the Flask app and SQLite database to an approved hosting service and update the submission's running-application link.
# superstore-dashboard
