import sqlite3
import os

def setup_uploads():
    # Criar pasta de uploads se não existir
    upload_dir = os.path.join('app', 'static', 'uploads')
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
        print(f"Pasta {upload_dir} criada!")

    conn = sqlite3.connect('matchfire.db')
    cursor = conn.cursor()
    
    # Criar tabela para fotos da galeria (até 5 fotos + a principal que fica no User)
    cursor.execute('''CREATE TABLE IF NOT EXISTS user_photos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        photo_path TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')
    
    conn.commit()
    conn.close()
    print("Banco de dados e sistema de arquivos preparados para Upload!")

if __name__ == "__main__":
    setup_uploads()
