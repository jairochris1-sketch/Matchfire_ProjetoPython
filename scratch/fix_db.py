import sqlite3

def run_migration():
    conn = sqlite3.connect('matchfire.db')
    cursor = conn.cursor()
    
    # Colunas para users
    user_cols = [
        ('filter_height_min', 'INTEGER DEFAULT 140'),
        ('filter_height_max', 'INTEGER DEFAULT 210'),
        ('height_cm', 'INTEGER'),
        ('view_mode', 'TEXT DEFAULT "cards"'),
        ('is_active', 'BOOLEAN DEFAULT 1'),
        ('profile_photo', 'TEXT')
    ]
    
    for col, col_type in user_cols:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col} {col_type}")
            print(f"Coluna {col} adicionada em users.")
        except sqlite3.OperationalError:
            # Coluna já existe
            pass

    # Colunas para likes
    like_cols = [
        ('is_super_like', 'BOOLEAN DEFAULT 0'),
        ('action_type', 'TEXT DEFAULT "like"')
    ]
    
    for col, col_type in like_cols:
        try:
            cursor.execute(f"ALTER TABLE likes ADD COLUMN {col} {col_type}")
            print(f"Coluna {col} adicionada em likes.")
        except sqlite3.OperationalError:
            pass
            
    conn.commit()
    conn.close()
    print("Migração concluída com sucesso!")

if __name__ == "__main__":
    run_migration()
