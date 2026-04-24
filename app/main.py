from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

# Configurações do App
from app.config import settings

# Conexão Banco de Dados
from app.database import engine, Base
# Importar todos os modelos aqui para que o SQLAlchemy os conheça antes de criar as tabelas
from app.models import user, like, message, report

# Rotas
from app.routes import web, api
from app.i18n import translate

# Cria as tabelas no SQLite se não existirem
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    description="Plataforma de Relacionamentos do Nordeste",
    version="1.0.0"
)

# Adicionar função de tradução ao Jinja2 através do roteador web (onde os templates são definidos)
web.templates.env.globals["_"] = translate

@app.middleware("http")
async def add_lang_to_request(request: Request, call_next):
    # Detectar idioma do cookie ou query, default 'pt'
    lang = request.cookies.get("lang", "pt")
    request.state.lang = lang
    response = await call_next(request)
    return response

# Context processor para injetar o idioma atual em todos os templates
@web.router.get("/dummy_context", include_in_schema=False) # Apenas para registro interno se necessário
def dummy(): pass

# Configurar o CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Configurar pastas estáticas (CSS, JS, Imagens)
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# Incluir rotas
app.include_router(web.router)
app.include_router(api.router)
