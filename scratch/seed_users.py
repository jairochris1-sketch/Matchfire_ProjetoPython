from app.database import SessionLocal
from app.models.user import User
from app.routes.api import get_password_hash
from datetime import datetime
import random

def seed_users():
    db = SessionLocal()
    
    # Lista de perfis de exemplo
    example_users = [
        {"name": "Bia Cavalcante", "age": 24, "gender": "M", "cidade": "Recife", "estado": "PE", "bio": "Apaixonada por frevo e praia. Procuro alguém para dividir uma tapioca em Olinda.", "img": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?q=80&w=500&h=700&fit=crop"},
        {"name": "Ricardo Gomes", "age": 29, "gender": "H", "cidade": "Salvador", "estado": "BA", "bio": "Músico, adoro o Pelourinho. Busco conexões reais e boas conversas.", "img": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?q=80&w=500&h=700&fit=crop"},
        {"name": "Marina Lima", "age": 22, "gender": "M", "cidade": "Fortaleza", "estado": "CE", "bio": "Amo o pôr do sol na Beira Mar. Vamos tomar um sorvete na 50 Sabores?", "img": "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?q=80&w=500&h=700&fit=crop"},
        {"name": "João Silva", "age": 27, "gender": "H", "cidade": "Natal", "estado": "RN", "bio": "Surfista e fã de trilhas. O RN tem as melhores dunas!", "img": "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?q=80&w=500&h=700&fit=crop"},
        {"name": "Carla Souza", "age": 31, "gender": "M", "cidade": "Maceió", "estado": "AL", "bio": "Arquiteta, viajante e fã de um bom cuscuz.", "img": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?q=80&w=500&h=700&fit=crop"},
        {"name": "Tiago Matos", "age": 25, "gender": "H", "cidade": "João Pessoa", "estado": "PB", "bio": "Amo Jampa! Gosto de correr na orla de Cabo Branco.", "img": "https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?q=80&w=500&h=700&fit=crop"},
        {"name": "Aline Rocha", "age": 26, "gender": "M", "cidade": "Teresina", "estado": "PI", "bio": "Estudante de Direito, adoro a culinária piauiense.", "img": "https://images.unsplash.com/photo-1517841905240-472988babdf9?q=80&w=500&h=700&fit=crop"},
        {"name": "Felipe Dantas", "age": 33, "gender": "H", "cidade": "Aracaju", "estado": "SE", "bio": "Engenheiro, gosto de passear na Orla de Atalaia.", "img": "https://images.unsplash.com/photo-1488161628813-04466f872be2?q=80&w=500&h=700&fit=crop"},
    ]
    
    password = get_password_hash("12345678")
    
    for u in example_users:
        # Verificar se já existe pelo e-mail gerado
        email = f"{u['name'].lower().replace(' ', '.')}@exemplo.com"
        exists = db.query(User).filter(User.email == email).first()
        if not exists:
            new_user = User(
                name=u['name'],
                age=u['age'],
                email=email,
                hashed_password=password,
                estado=u['estado'],
                cidade=u['cidade'],
                gender=u['gender'],
                looking_for='T',
                bio=u['bio'],
                profile_photo=u['img'],
                height_cm=random.randint(155, 190),
                is_active=True,
                is_premium=random.choice([True, False]),
                created_at=datetime.utcnow()
            )
            db.add(new_user)
            print(f"Usuário {u['name']} adicionado.")
    
    db.commit()
    db.close()
    print("Seed concluído!")

if __name__ == "__main__":
    seed_users()
