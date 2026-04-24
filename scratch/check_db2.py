import sqlite3
import sys

conn = sqlite3.connect("matchfire.db")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tabelas:", [t[0] for t in tables])

for table_name in [t[0] for t in tables]:
    cursor.execute(f"PRAGMA table_info({table_name})")
    cols = cursor.fetchall()
    print(f"\n--- {table_name} ---")
    for col in cols:
        print(f"  {col[1]} ({col[2]})")

conn.close()
