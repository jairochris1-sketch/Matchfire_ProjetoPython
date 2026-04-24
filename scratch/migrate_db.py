from app.database import engine, Base
from app.models import user, like
from sqlalchemy import text, inspect

def migrate():
    inspector = inspect(engine)
    
    # 1. Garantir que as tabelas existem
    Base.metadata.create_all(bind=engine)
    
    with engine.connect() as conn:
        # 2. Verificar colunas da tabela users
        columns = [c['name'] for c in inspector.get_columns('users')]
        
        updates = [
            ('filter_height_min', 'INTEGER DEFAULT 140'),
            ('filter_height_max', 'INTEGER DEFAULT 210'),
            ('height_cm', 'INTEGER'),
            ('view_mode', 'TEXT DEFAULT "cards"'),
            ('is_active', 'BOOLEAN DEFAULT 1')
        ]
        
        for col_name, col_type in updates:
            if col_name not in columns:
                print(f"Adicionando coluna {col_name} em users...")
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}"))
        
        # 3. Verificar colunas da tabela likes
        if inspector.has_table('likes'):
            like_columns = [c['name'] for c in inspector.get_columns('likes')]
            like_updates = [
                ('is_super_like', 'BOOLEAN DEFAULT 0'),
                ('action_type', 'TEXT DEFAULT "like"')
            ]
            for col_name, col_type in like_updates:
                if col_name not in like_columns:
                    print(f"Adicionando coluna {col_name} em likes...")
                    conn.execute(text(f"ALTER TABLE likes ADD COLUMN {col_name} {col_type}"))
        
        conn.commit()
    print("Migração concluída com sucesso!")

if __name__ == "__main__":
    migrate()
