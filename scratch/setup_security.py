import sqlite3

def setup_security():
    conn = sqlite3.connect('matchfire.db')
    cursor = conn.cursor()
    
    # Criar tabela de denúncias
    cursor.execute('''CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reporter_id INTEGER,
        reported_id INTEGER,
        reason TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Garantir que a tabela de likes tenha suporte para bloqueio (action_type='block')
    # Já temos a coluna action_type, então estamos prontos.
    
    conn.commit()
    conn.close()
    print("Banco de dados atualizado para segurança!")

if __name__ == "__main__":
    setup_security()
