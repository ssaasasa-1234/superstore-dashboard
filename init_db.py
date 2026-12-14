import sqlite3, zipfile, csv, io
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = BASE / 'data' / 'superstore.csv.zip'
DB = BASE / 'data' / 'superstore.db'
NUMERIC = {
    'Discount': 'REAL', 'Profit': 'REAL', 'Sales': 'REAL',
    'Shipping.Cost': 'REAL', '记录数': 'INTEGER', 'Quantity': 'INTEGER',
    'Row.ID': 'INTEGER', 'Year': 'INTEGER', 'weeknum': 'INTEGER'
}

if not SOURCE.exists():
    raise FileNotFoundError(f'Missing dataset: {SOURCE}')

with zipfile.ZipFile(SOURCE) as archive:
    csv_name = next(name for name in archive.namelist() if name.lower().endswith('.csv'))
    reader = csv.DictReader(io.TextIOWrapper(archive.open(csv_name), encoding='utf-8-sig'))
    columns = reader.fieldnames
    con = sqlite3.connect(DB)
    con.execute('DROP TABLE IF EXISTS orders')
    definitions = ','.join(f'"{col}" {NUMERIC.get(col, "TEXT")}' for col in columns)
    con.execute(f'CREATE TABLE orders ({definitions})')
    quoted = ','.join(f'"{col}"' for col in columns)
    marks = ','.join('?' for _ in columns)
    insert = f'INSERT INTO orders ({quoted}) VALUES ({marks})'
    batch = []
    for row in reader:
        values = []
        for col in columns:
            value = row[col]
            if value == '':
                values.append(None)
            elif NUMERIC.get(col) == 'REAL':
                values.append(float(value))
            elif NUMERIC.get(col) == 'INTEGER':
                values.append(int(float(value)))
            else:
                values.append(value)
        batch.append(values)
        if len(batch) >= 2000:
            con.executemany(insert, batch)
            batch.clear()
    if batch:
        con.executemany(insert, batch)
    con.execute('CREATE INDEX IF NOT EXISTS idx_orders_date ON orders("Order.Date")')
    con.execute('CREATE INDEX IF NOT EXISTS idx_orders_market_region ON orders(Market, Region)')
    con.commit()
    count = con.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
    con.close()
    print(f'Database ready: {count:,} records')
