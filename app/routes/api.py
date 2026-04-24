from fastapi import APIRouter, Depends, Query, HTTPException, Request
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from app.database import get_db
from app.models.user import User
from app.models.like import Like
from app.models.message import Message
from app.models.report import Report
from app.services.ibge_service import IBGEService
from app.services.match_service import (
    get_recommended_profiles,
    register_action,
    get_who_liked_me,
    update_user_filters,
    toggle_profile_visibility,
)
from app.auth import get_current_user_from_cookie
from datetime import datetime, date

router = APIRouter(tags=["API"])

# ─── IBGE ──────────────────────────────────────────────────────────────────────
@router.get("/api/localidades/estados")
async def get_estados():
    return await IBGEService.get_estados()

@router.get("/api/localidades/estados/{uf}/municipios")
async def get_municipios(uf: str):
    return await IBGEService.get_municipios_por_estado(uf)

# ─── Helper Auth ───────────────────────────────────────────────────────────────
def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    email = get_current_user_from_cookie(request)
    if not email:
        raise HTTPException(status_code=401, detail="Não autenticado")
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return user

# ─── Perfis Recomendados ───────────────────────────────────────────────────────
@router.get("/api/perfis/recomendados")
def perfis_recomendados(
    request: Request,
    gender: Optional[str] = Query(None),
    age_min: Optional[int] = Query(None, ge=18),
    age_max: Optional[int] = Query(None, le=99),
    height_min: Optional[int] = Query(None, ge=100),
    height_max: Optional[int] = Query(None, le=230),
    estado: Optional[str] = Query(None),
    cidade: Optional[str] = Query(None),
    max_distance_km: Optional[int] = Query(None, ge=1, le=5000),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profiles = get_recommended_profiles(
        db=db,
        current_user=current_user,
        gender_filter=gender,
        age_min=age_min,
        age_max=age_max,
        height_min=height_min,
        height_max=height_max,
        estado_filter=estado,
        cidade_filter=cidade,
        max_distance_km=max_distance_km,
        limit=limit,
    )
    return {"perfis": profiles, "total": len(profiles)}

# ─── Ações (Like / Pass / Super Like / Block / Hide) ──────────────────────────
class ActionRequest(BaseModel):
    liked_id: int
    action_type: str = "like"  # 'like' | 'pass' | 'super_like' | 'block' | 'hide'

@router.post("/api/acao")
def registrar_acao(
    body: ActionRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if body.liked_id == current_user.id:
        raise HTTPException(status_code=400, detail="Ação inválida")
    valid = {"like", "pass", "super_like", "block", "hide"}
    if body.action_type not in valid:
        raise HTTPException(status_code=400, detail=f"action_type deve ser: {valid}")
    result = register_action(db, liker_id=current_user.id, liked_id=body.liked_id, action_type=body.action_type)
    return result

# Manter compatibilidade com o endpoint antigo /api/like
class LikeRequest(BaseModel):
    liked_id: int
    is_pass: bool = False

@router.post("/api/like")
def dar_like(
    body: LikeRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    action = "pass" if body.is_pass else "like"
    result = register_action(db, liker_id=current_user.id, liked_id=body.liked_id, action_type=action)
    return result

# ─── Quem Me Curtiu ────────────────────────────────────────────────────────────
@router.get("/api/quem-me-curtiu")
def quem_me_curtiu(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    likers = get_who_liked_me(db, user_id=current_user.id)
    return {"likers": likers, "total": len(likers)}

# ─── Filtros ───────────────────────────────────────────────────────────────────
class FiltersRequest(BaseModel):
    looking_for: Optional[str] = None
    filter_age_min: Optional[int] = None
    filter_age_max: Optional[int] = None
    filter_max_distance_km: Optional[int] = None
    filter_height_min: Optional[int] = None
    filter_height_max: Optional[int] = None
    view_mode: Optional[str] = None  # 'cards' ou 'grid'

@router.post("/api/filtros")
def salvar_filtros(
    body: FiltersRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    update_user_filters(
        db=db, user=current_user,
        looking_for=body.looking_for,
        filter_age_min=body.filter_age_min,
        filter_age_max=body.filter_age_max,
        filter_max_distance_km=body.filter_max_distance_km,
        filter_height_min=body.filter_height_min,
        filter_height_max=body.filter_height_max,
        view_mode=body.view_mode,
    )
    return {"status": "ok"}

# ─── Geolocalização ────────────────────────────────────────────────────────────
class LocationRequest(BaseModel):
    latitude: float
    longitude: float

@router.post("/api/localizacao")
def salvar_localizacao(
    body: LocationRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    current_user.latitude = body.latitude
    current_user.longitude = body.longitude
    db.commit()
    return {"status": "ok"}

# ─── Visibilidade do Perfil ────────────────────────────────────────────────────
@router.post("/api/perfil/visibilidade")
def alternar_visibilidade(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    is_active = toggle_profile_visibility(db, current_user)
    return {"is_active": is_active, "message": "Perfil visível" if is_active else "Perfil oculto"}

# ─── Perfil de Outro Usuário ───────────────────────────────────────────────────
@router.get("/api/perfil/{user_id}")
def ver_perfil(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Perfil não encontrado")
    return {
        "id": profile.id,
        "name": profile.name,
        "age": profile.age,
        "gender": profile.gender,
        "estado": profile.estado,
        "cidade": profile.cidade,
        "bio": profile.bio,
        "height_cm": profile.height_cm,
        "profile_photo": profile.profile_photo,
        "is_premium": profile.is_premium,
    }
# ─── Chat e Mensagens ──────────────────────────────────────────────────────────
class MessageRequest(BaseModel):
    receiver_id: int
    content: Optional[str] = None
    photo_url: Optional[str] = None

@router.post("/api/chat/enviar")
def enviar_mensagem(
    body: MessageRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Verificar se são um match (Obrigatório para Grátis)
    is_match = False
    match_check = db.query(Like).filter(
        ((Like.liker_id == current_user.id) & (Like.liked_id == body.receiver_id) & (Like.action_type.in_(["like", "super_like"]))) |
        ((Like.liker_id == body.receiver_id) & (Like.liked_id == current_user.id) & (Like.action_type.in_(["like", "super_like"])))
    ).count()
    
    if match_check >= 2:
        is_match = True

    if not is_match and not current_user.is_premium:
        raise HTTPException(status_code=403, detail="Você só pode mandar mensagens para seus Matches! Curta o perfil e aguarde o Match ou seja Premium 🔥")

    # 2. Restrições de Foto (Apenas Premium)
    if body.photo_url and not current_user.is_premium:
        raise HTTPException(status_code=403, detail="Envio de fotos é exclusivo para usuários Premium 🔥")

    # 3. Limite Diário para Grátis (5 mensagens)
    if not current_user.is_premium:
        today = date.today()
        # Contar mensagens enviadas hoje pelo usuário
        count = db.query(Message).filter(
            Message.sender_id == current_user.id,
            Message.created_at >= datetime.combine(today, datetime.min.time())
        ).count()
        
        if count >= 5:
            raise HTTPException(status_code=403, detail="Você atingiu o limite de 5 mensagens diárias. Assine o Premium para conversar sem limites! 🚀")

    # 4. Salvar Mensagem
    new_msg = Message(
        sender_id=current_user.id,
        receiver_id=body.receiver_id,
        content=body.content,
        photo_url=body.photo_url
    )
    db.add(new_msg)
    db.commit()
    
    return {"status": "ok", "message_id": new_msg.id}

@router.get("/api/chat/mensagens/{user_id}")
def buscar_mensagens(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Busca histórico entre os dois usuários
    msgs = db.query(Message).filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.created_at.asc()).all()
    
    # Marcar como lidas as mensagens recebidas
    db.query(Message).filter(
        Message.sender_id == user_id,
        Message.receiver_id == current_user.id,
        Message.is_read == 0
    ).update({"is_read": 1})
    db.commit()
    
    return {
        "mensagens": [
            {
                "id": m.id,
                "sender_id": m.sender_id,
                "content": m.content,
                "photo_url": m.photo_url,
                "is_read": m.is_read,
                "time": m.created_at.strftime("%H:%M")
            } for m in msgs
        ]
    }

# ─── Segurança e Moderação ────────────────────────────────────────────────────
class ReportRequest(BaseModel):
    reported_id: int
    reason: str

@router.post("/api/denunciar")
def denunciar_perfil(
    body: ReportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Registrar denúncia
    new_report = Report(
        reporter_id=current_user.id,
        reported_id=body.reported_id,
        reason=body.reason
    )
    db.add(new_report)
    db.commit()
    
    # Bloquear automaticamente o usuário denunciado para quem denunciou
    register_action(db, liker_id=current_user.id, liked_id=body.reported_id, action_type="block")
    
    return {"status": "ok", "message": "Denúncia registrada com sucesso e perfil bloqueado."}

@router.get("/api/bloqueados")
def listar_bloqueados(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Buscar registros de bloqueio
    from app.models.like import Like as LikeModel
    from app.models.user import User as UserModel
    
    blocked_likes = db.query(LikeModel).filter(
        LikeModel.liker_id == current_user.id,
        LikeModel.action_type == "block"
    ).all()
    
    blocked_users = []
    for like in blocked_likes:
        u = db.query(UserModel).filter(UserModel.id == like.liked_id).first()
        if u:
            blocked_users.append({
                "id": u.id,
                "name": u.name,
                "profile_photo": u.profile_photo,
                "cidade": u.cidade
            })
    
    return {"bloqueados": blocked_users}

@router.post("/api/desbloquear/{user_id}")
def desbloquear_usuario(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from app.models.like import Like as LikeModel
    db.query(LikeModel).filter(
        LikeModel.liker_id == current_user.id,
        LikeModel.liked_id == user_id,
        LikeModel.action_type == "block"
    ).delete()
    db.commit()
    return {"status": "ok"}

@router.post("/api/fotos/deletar/{photo_id}")
def deletar_foto(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from app.models.user import UserPhoto
    foto = db.query(UserPhoto).filter(UserPhoto.id == photo_id, UserPhoto.user_id == current_user.id).first()
    if foto:
        db.delete(foto)
        db.commit()
        return {"status": "ok"}
    return {"status": "error", "message": "Foto não encontrada."}

@router.post("/api/assinar/simular")
def simular_assinatura(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    current_user.is_premium = True
    db.commit()
    return {"status": "ok", "message": "Parabéns! Você agora é Matchfire Premium 🔥"}
