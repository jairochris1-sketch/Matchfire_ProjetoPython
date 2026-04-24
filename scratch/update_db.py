from app.database import engine
from sqlalchemy import text

def update():
    with engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE messages ADD COLUMN is_read INTEGER DEFAULT 0"))
            print("Sucesso: Coluna is_read adicionada!")
        except Exception as e:
            if "duplicate column name" in str(e).lower():
                print("Aviso: A coluna is_read já existe.")
            else:
                print(f"Erro: {e}")

if __name__ == "__main__":
    update()
