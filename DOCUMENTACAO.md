# 📱 MATCHFIRE - Documentação Completa

## 🎯 Visão Geral
**MATCHFIRE** é uma plataforma de dating que conecta pessoas do sertão ao litoral. Funciona com perfis gratuitos (5 dias) e sistema premium com redes sociais visíveis apenas para assinantes. Toda a arquitetura do backend segue rigorosamente os padrões da linguagem Python (PEP-8, Type Hinting, Clean Architecture) e utiliza a API pública do IBGE para fornecer e validar dados precisos de estados e municípios.

---

## 🏗️ Arquitetura do Projeto

meu-site-encontros/
├── frontend/          # React + Tailwind + Framer Motion
│   └── src/
├── backend/           # FastAPI (Python 3.10+)
│   ├── app/
│   │   ├── main.py          # Entrypoint da aplicação FastAPI
│   │   ├── api/             # Rotas divididas por módulos (routers)
│   │   ├── core/            # Configurações (Pydantic BaseSettings), Segurança, JWT
│   │   ├── models/          # SQLAlchemy ORM (representação do BD)
│   │   ├── schemas/         # Pydantic schemas (validação de dados - In/Out)
│   │   ├── services/        # Regras de negócio, Integração externa (ex: Integração IBGE)
│   │   └── database.py      # Conexão e sessão com o banco de dados
│   ├── tests/               # Testes automatizados com Pytest
│   ├── requirements.txt     # Dependências (ou Pipfile / pyproject.toml)
│   └── .env                 # Variáveis de ambiente
└── docker-compose.yml       # Orquestração (Frontend + Backend + Database)

---

## 📄 PÁGINAS PRINCIPAIS (Frontend)

### 1. **Home** (`pages/Home.jsx`)
Página inicial com landing page completo.

**Componentes inclusos:**
- `Navbar` - Navegação com tema dark/light
- `HeroSection` - Banner principal com busca por localização (Dados providos do IBGE)
- `FreeProfilesCarousel` - Carousel infinito de perfis grátis
- `HowItWorks` - 3 passos com ícones 3D (Criar Perfil → Destaque → Conectar)
- `Testimonials` - Depoimentos reais de usuários do Nordeste
- `PricingPlans` - Planos de preço
- `FinalCTA` - Call-to-action final
- `Footer` - Rodapé

**Elementos Nordestinos:**
- Cactos animados
- Chapéu de lampião
- Paleta de cores quentes (ouro/âmbar)
- Textos sobre sertão e conexões

---

### 2. **Cadastro** (`pages/Register.jsx`)
Formulário completo para criar/editar perfil gratuito.

**Campos:**
- Foto de perfil (upload)
- Até 5 fotos extras
- Nome completo, idade
- **Estado e Cidade**: Consumidos via **API do IBGE** de forma dinâmica (Dropdowns em cascata, onde ao selecionar o Estado (UF), carrega a respectiva lista de Cidades do Município).
- Profissão, signo, filhos, fuma, bebe
- Bio (com validação contra palavras de "trabalho")
- Interesses (até 15 selecionáveis)
- **NEW**: Instagram e Facebook (opcionais)

**Funcionalidades:**
- Perfil válido por 5 dias
- Pode reativar a qualquer momento
- Status: active/inactive/pending_delete
- Validação de conteúdo na bio usando regex no backend (Python)

---

### 3. **Meu Perfil** (`pages/MyProfile.jsx`)
Painel do usuário premium com abas focadas em Likes, Fotos, Visibilidade, Verificação e Interesses. Usa endpoints do FastAPI.

---

### 4. **Explorar** (`pages/Explore.jsx`)
Sistema de swipe para descobrir perfis.

**Funcionalidades:**
- Algoritmo de match processado pelo Python backend (interesses + proximidade com base nos metadados de localização do IBGE)
- Swipe left (passar) / right (curtir)
- Filtros: cidade listada no formato IBGE, profissão, idade, interesses
- Cards estáticos da região alimentados pelo backend.

---

### 5. **Buscar** (`pages/Search.jsx`)
Busca avançada com filtros em cascata (Estado → Município) usando endpoints do backend integrados na API do IBGE.

---

### 6. **Perfil, Chat e Admin** (`pages/*`)
Utilizam o serviço de subscrição e mensageria implementados com FastAPI WebSockets.

---

## 💾 ENTIDADES (Database / Pydantic)

Para estar dentro dos padrões Python (FastAPI), a base de representação em JSON foi alterada para classes Pydantic, garantindo o Type Hinting, Data Validation e documentação automática Swagger (OpenAPI).

### GratuityProfile (Schema de Usuário)
```python
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, HttpUrl

class UserProfileSchema(BaseModel):
    user_email: str
    name: str
    age: int
    estado: str   # Validado pela Sigla do IBGE (Ex: CE, PE, RN)
    cidade: str   # Validado com o catálogo de municípios do IBGE
    bio: Optional[str] = None
    photo_url: HttpUrl
    extra_photos: List[HttpUrl] = []
    profissao: Optional[str] = None
    signo: Optional[str] = None
    interesses: List[str] = []
    fuma: str
    bebe: str
    filhos: str
    instagram: Optional[HttpUrl] = None
    facebook: Optional[HttpUrl] = None
    is_premium: bool = False
    status: str = "active" # active | inactive | pending_delete
    expires_at: datetime
    delete_requested_at: Optional[datetime] = None

    class Config:
        orm_mode = True # No Pydantic v2 use from_attributes=True
```

### Mensagens & Match (Schemas Pydantic)
```python
class MatchSchema(BaseModel):
    user_a: str
    user_b: str
    user_b_name: str
    user_b_image: HttpUrl
    last_message: Optional[str] = None
    last_message_time: Optional[datetime] = None
    unread_count: int = 0
```

---

## 🔧 INTEGRAÇÃO COM SERVIÇO EXTERNO: API DO IBGE

A documentação agora prevê um Service (padrão Solid/Clean Architecture do Python) chamado `ibge_service.py` que fará as chamadas usando `httpx` (assíncrono) para popular estados e municípios da malha geográfica brasileira de forma confiável.

```python
import httpx
from typing import List, Dict

class IBGEService:
    base_url = "https://servicodados.ibge.gov.br/api/v1/localidades"

    @classmethod
    async def get_estados(cls) -> List[Dict]:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{cls.base_url}/estados?orderBy=nome")
            return response.json()

    @classmethod
    async def get_municipios_por_estado(cls, uf: str) -> List[Dict]:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{cls.base_url}/estados/{uf}/municipios?orderBy=nome")
            return response.json()
```
*Recomendação de arquitetura:* Adicionar cache local (`Redis` ou módulo `cachetools`) às chamadas do IBGE, visto que as entidades geográficas não mudam constantemente.

---

## 🔐 SEGURANÇA NO PADRÃO PYTHON

- **Validações Pydantic**: Verifica URLs, IDs e Tipagens antes do processamento.
- **Autenticação FastAPI**: JWT via `OAuth2PasswordBearer` com PyJWT e Passlib.
- **Middleware Rate-Limit**: Garante mitigação de ataques DDOS (Slowloris/Brute-force).
- **Tratamento de Exceções**: Utilização rigorosa da classe `HTTPException(status_code=...)`.

---

## 📦 DEPENDÊNCIAS PRINCIPAIS (Backend Python)

Como mudamos o backend para Python (substituindo a antiga referência Deno), precisamos deste ambiente:
```text
# requirements.txt
fastapi==0.103.2
uvicorn[standard]==0.23.2
sqlalchemy==2.0.21
pydantic==2.4.2
httpx==0.25.0                 # Para chamadas assíncronas na API do IBGE
passlib[bcrypt]==1.7.4        # Hashes de senhas
python-jose[cryptography]==3.3.0 # Tokens JWT
pytest==7.4.2                 # Testes unitários padrão Python
alembic==1.12.0               # Gerenciador de migrações do banco
```

---

## 🛠️ DESENVOLVIMENTO

### Rodando Localmente - Backend Python

Crie um ambiente virtual nativo:
```bash
python -m venv venv
```
Ative no Windows (PowerShell):
```bash
venv\Scripts\activate
```
Instale dependências:
```bash
pip install -r requirements.txt
```
Inicialize o Uvicorn na raiz da pasta `backend`:
```bash
uvicorn app.main:app --reload
```

---

## 📞 SUPORTE

**Contato**: conectado.em.sergipe@email.com
**Status**: MVP - Ajustado para FastAPI + Clean Architecture + Integração IBGE
**Última atualização**: 22/04/2026

---

**Made with ❤️ for the Nordeste 🌵**