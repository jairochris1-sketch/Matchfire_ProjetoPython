from fastapi import APIRouter, Request, Form, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import os

from app.database import get_db
from app.models.user import User
from app.auth import get_password_hash, verify_password, create_access_token, get_current_user_from_cookie
from fastapi import UploadFile, File
from typing import List
import shutil
import uuid
from app.utils.security import validate_profile_content

router = APIRouter()
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Dependency para obter usuário logado nas páginas protegidas
def get_logged_user(request: Request, db: Session = Depends(get_db)):
    email = get_current_user_from_cookie(request)
    if not email:
        return None
    return db.query(User).filter(User.email == email).first()

@router.get("/set-language/{lang}")
def set_language(lang: str, request: Request):
    # Redireciona para a página de onde veio ou para a home
    referer = request.headers.get("referer", "/")
    response = RedirectResponse(url=referer, status_code=303)
    response.set_cookie(key="lang", value=lang, httponly=True)
    return response

@router.get("/")
def read_root(request: Request):
    """Landing Page principal"""
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="home.html", context={"lang": lang})

@router.get("/cadastro")
def tela_cadastro(request: Request):
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="cadastro.html", context={"lang": lang})

@router.post("/cadastro")
async def processar_cadastro(
    request: Request,
    nome: str = Form(...),
    idade: int = Form(...),
    email: str = Form(...),
    senha: str = Form(...),
    estado: str = Form(None),
    cidade: str = Form(None),
    genero: str = Form(...),
    buscando: str = Form(...),
    foto_principal: UploadFile = File(...),
    fotos_galeria: List[UploadFile] = File([]),
    db: Session = Depends(get_db)
):
    # 1. Filtro de Segurança (Anti-Pornografia/Palavrões)
    is_valid, msg = validate_profile_content(nome, "") # Bio vazia no cadastro inicial
    if not is_valid:
        lang = getattr(request.state, "lang", "pt")
        return templates.TemplateResponse(request=request, name="cadastro.html", context={"lang": lang, "erro": msg})

    db_user = db.query(User).filter(User.email == email).first()
    if db_user:
        return RedirectResponse(url="/cadastro", status_code=303)
    
    # 2. Processar Foto Principal
    foto_path = f"static/uploads/{uuid.uuid4()}_{foto_principal.filename}"
    with open(f"app/{foto_path}", "wb") as buffer:
        shutil.copyfileobj(foto_principal.file, buffer)
        
    novo_usuario = User(
        name=nome,
        age=idade,
        email=email,
        hashed_password=get_password_hash(senha),
        estado=estado,
        cidade=cidade,
        gender=genero,
        looking_for=buscando,
        profile_photo=f"/{foto_path}"
    )
    db.add(novo_usuario)
    db.commit()
    db.refresh(novo_usuario)

    # 3. Processar Galeria (até 5 fotos extras)
    from app.models.user import UserPhoto
    for i, foto in enumerate(fotos_galeria[:5]):
        if foto.filename:
            gal_path = f"static/uploads/{uuid.uuid4()}_{foto.filename}"
            with open(f"app/{gal_path}", "wb") as buffer:
                shutil.copyfileobj(foto.file, buffer)
            
            nova_foto = UserPhoto(user_id=novo_usuario.id, photo_path=f"/{gal_path}")
            db.add(nova_foto)
    
    db.commit()
    
    access_token = create_access_token(data={"sub": novo_usuario.email})
    response = RedirectResponse(url="/explorar", status_code=303)
    response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
    return response

@router.get("/login")
def tela_login(request: Request):
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="login.html", context={"lang": lang})

@router.post("/login")
def processar_login(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(senha, user.hashed_password):
        lang = getattr(request.state, "lang", "pt")
        return templates.TemplateResponse(
            request=request, 
            name="login.html", 
            context={"erro": "E-mail ou senha incorretos.", "lang": lang}
        )
    
    access_token = create_access_token(data={"sub": user.email})
    response = RedirectResponse(url="/explorar", status_code=303)
    response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
    return response

@router.get("/logout")
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("access_token")
    return response

@router.get("/explorar")
def tela_explorar(request: Request, user: User = Depends(get_logged_user)):
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="explorar.html", context={"user": user, "lang": lang})

@router.get("/matches")
def tela_matches(request: Request, user: User = Depends(get_logged_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    from app.services.match_service import get_my_matches
    matches = get_my_matches(db, user.id)
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="matches.html", context={"user": user, "matches": matches, "lang": lang})

@router.get("/suporte")
async def suporte(request: Request):
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="suporte.html", context={"lang": lang})

@router.get("/bloqueados")
async def tela_bloqueados(request: Request):
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="bloqueados.html", context={"lang": lang})

@router.get("/assinar")
async def tela_assinar(request: Request, user: User = Depends(get_logged_user)):
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="assinar.html", context={"user": user, "lang": lang})

@router.get("/perfil")
def tela_perfil(request: Request, user: User = Depends(get_logged_user)):
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="perfil.html", context={"user": user, "lang": lang})

@router.post("/perfil/salvar")
async def salvar_perfil(
    request: Request,
    nome: str = Form(...),
    bio: str = Form(""),
    idade: int = Form(...),
    distancia: int = Form(100),
    altura: int = Form(None),
    foto_principal: UploadFile = File(None),
    fotos_galeria: List[UploadFile] = File([]),
    user: User = Depends(get_logged_user),
    db: Session = Depends(get_db)
):
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    # 1. Filtro de Segurança
    is_valid, msg = validate_profile_content(nome, bio)
    if not is_valid:
        lang = getattr(request.state, "lang", "pt")
        return templates.TemplateResponse(request=request, name="perfil.html", context={"user": user, "lang": lang, "erro": msg})

    # 2. Atualizar Dados Básicos
    user.name = nome
    user.bio = bio
    user.age = idade
    user.filter_max_distance_km = distancia
    user.height_cm = altura
    
    # 3. Atualizar Foto Principal se enviada
    if foto_principal and foto_principal.filename:
        path = f"static/uploads/{uuid.uuid4()}_{foto_principal.filename}"
        with open(f"app/{path}", "wb") as buffer:
            shutil.copyfileobj(foto_principal.file, buffer)
        user.profile_photo = f"/{path}"

    # 4. Adicionar Fotos à Galeria
    from app.models.user import UserPhoto
    for foto in fotos_galeria:
        if foto.filename:
            gal_path = f"static/uploads/{uuid.uuid4()}_{foto.filename}"
            with open(f"app/{gal_path}", "wb") as buffer:
                shutil.copyfileobj(foto.file, buffer)
            db.add(UserPhoto(user_id=user.id, photo_path=f"/{gal_path}"))
    
    db.commit()
    return RedirectResponse(url="/perfil?sucesso=1", status_code=303)

# --- LOGIN COM GOOGLE (SIMULAÇÃO) ---
@router.get("/auth/google")
async def login_google_redirect():
    # Aqui seria o redirecionamento real para o Google OAuth
    return RedirectResponse(url="/auth/google/callback")

@router.get("/auth/google/callback")
async def login_google_callback(db: Session = Depends(get_db)):
    # Simulação: O Google retornaria os dados do usuário aqui
    google_email = "usuario_google@gmail.com"
    google_name = "Usuário Google"
    
    # 1. Verificar se o usuário já existe
    user = db.query(User).filter(User.email == google_email).first()
    
    if not user:
        # 2. Se não existe, criar uma conta básica
        # Senha aleatória pois ele usará sempre o Google
        import secrets
        temp_password = secrets.token_hex(8)
        
        user = User(
            name=google_name,
            email=google_email,
            hashed_password=get_password_hash(temp_password),
            age=18, # Valor padrão, ele deve mudar no perfil
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Redirecionar para o perfil para completar dados (idade, gênero, etc)
        access_token = create_access_token(data={"sub": user.email})
        response = RedirectResponse(url="/perfil?completar=1", status_code=303)
        response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
        return response

    # 3. Se existe, fazer login direto
    access_token = create_access_token(data={"sub": user.email})
    response = RedirectResponse(url="/explorar", status_code=303)
    response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
    return response

@router.get("/chat")
def tela_chat(request: Request, user: User = Depends(get_logged_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    
    from app.services.match_service import get_my_matches
    matches = get_my_matches(db, user.id)
    lang = getattr(request.state, "lang", "pt")
    
    return templates.TemplateResponse(
        request=request, 
        name="chat.html", 
        context={"user": user, "matches": matches, "lang": lang}
    )

@router.get("/quem-me-curtiu")
def tela_quem_me_curtiu(request: Request, user: User = Depends(get_logged_user)):
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="quem_me_curtiu.html", context={"user": user, "lang": lang})

@router.get("/perfil/{profile_id}")
def tela_perfil_usuario(profile_id: int, request: Request, db: Session = Depends(get_db), user: User = Depends(get_logged_user)):
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    from app.models.user import User as UserModel
    profile = db.query(UserModel).filter(UserModel.id == profile_id, UserModel.is_active == True).first()
    if not profile:
        return RedirectResponse(url="/explorar", status_code=303)
    lang = getattr(request.state, "lang", "pt")
    return templates.TemplateResponse(request=request, name="perfil_publico.html", context={"user": user, "profile": profile, "lang": lang})
