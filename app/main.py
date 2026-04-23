from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from app.services.ibge_service import IBGEService

app = FastAPI(
    title="Matchfire API",
    description="API do Matchfire feita em FastAPI + Pydantic com Integração IBGE",
    version="1.0.0"
)

# Configurar o CORS para permitir que o React (Vite) no frontend comunique com o backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, adicionar os domínios reais (ex: ["https://api.meusite.com"])
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Configurar pastas estáticas (imagens, css extra)
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# Configuração da engine de SSR do Python (Templates HTML)
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

@app.get("/cadastro")
def tela_cadastro(request: Request):
    """
    Entrega a interface gráfica do frontend 100% construída no Back! Nenhuma ligação no Node/Vite necessária!
    """
    return templates.TemplateResponse(request=request, name="cadastro.html", context={})

@app.get("/explorar")
def tela_explorar(request: Request):
    """
    Entrega a interface gráfica de swipes estilo Tinder para o Nordeste!
    """
    return templates.TemplateResponse(request=request, name="explorar.html", context={})

@app.get("/perfil")
def tela_perfil(request: Request):
    """
    Painel de usuário onde se gerenciam fotos e biografia.
    """
    return templates.TemplateResponse(request=request, name="perfil.html", context={})

@app.get("/chat")
def tela_chat(request: Request):
    """
    Ambiente onde usuários se mensageiam.
    """
    return templates.TemplateResponse(request=request, name="chat.html", context={})

@app.get("/")
def read_root(request: Request):
    """Landing Page principal"""
    return templates.TemplateResponse(request=request, name="home.html", context={})

@app.get("/api/localidades/estados")
async def get_estados():
    """
    Lista todos os Estados (UFs) obtidos pela API do IBGE.
    """
    estados = await IBGEService.get_estados()
    return estados

@app.get("/api/localidades/estados/{uf}/municipios")
async def get_municipios(uf: str):
    """
    Lista todos os Municípios de um determinado Estado (UF) usando a API do IBGE.
    Exemplo de uf: CE, PB, RN, PE.
    """
    municipios = await IBGEService.get_municipios_por_estado(uf)
    return municipios
