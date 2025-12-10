import sqlite3, os

db = os.path.join(os.path.dirname(__file__), '..', 'db.sqlite3')
if not os.path.exists(db):
    db = os.path.join(os.getcwd(), 'db.sqlite3')

conn = sqlite3.connect(db)
cur = conn.cursor()
print('DB file:', db)
cur.execute("PRAGMA table_info(farmapp_product)")
schema = cur.fetchall()
print('Schema:')
for row in schema:
    print(row)

print('\nRaw prices:')
for r in cur.execute('SELECT id, name, price FROM farmapp_product'):
    print(r[0], r[1], '->', repr(r[2]), type(r[2]))

conn.close()
