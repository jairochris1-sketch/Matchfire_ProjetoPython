from app.database import engine
from sqlalchemy import inspect

inspector = inspect(engine)
print("=== TABELAS ===")
for t in inspector.get_table_names():
    print(f"\nTabela: {t}")
    for c in inspector.get_columns(t):
        print(f"  {c['name']} ({c['type']})")
