"""
Serviço de recomendação e matching de perfis.
Lida com filtros de gênero, faixa etária, altura, localização e proximidade.
"""
import math
from typing import Optional, List
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.like import Like


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calcula distância em km entre dois pontos (fórmula Haversine)."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def get_recommended_profiles(
    db: Session,
    current_user: User,
    gender_filter: Optional[str] = None,
    age_min: Optional[int] = None,
    age_max: Optional[int] = None,
    height_min: Optional[int] = None,
    height_max: Optional[int] = None,
    estado_filter: Optional[str] = None,
    cidade_filter: Optional[str] = None,
    max_distance_km: Optional[int] = None,
    limit: int = 20
) -> List[dict]:
    """Retorna perfis recomendados com prioridade: mesma cidade > estado > proximidade."""
    age_min = age_min if age_min is not None else (current_user.filter_age_min or 18)
    age_max = age_max if age_max is not None else (current_user.filter_age_max or 60)
    max_distance_km = max_distance_km if max_distance_km is not None else (current_user.filter_max_distance_km or 100)
    h_min = height_min if height_min is not None else current_user.filter_height_min
    h_max = height_max if height_max is not None else current_user.filter_height_max
    target_gender = gender_filter or current_user.looking_for or "T"

    from datetime import datetime, date

    # IDs Interagidos Permanentemente (Likes, Super Likes e Bloqueios)
    permanent_ids = [
        row.liked_id
        for row in db.query(Like.liked_id).filter(
            Like.liker_id == current_user.id,
            Like.action_type.in_(["like", "super_like", "block"])
        ).all()
    ]

    # IDs Interagidos Hoje (Pass e Hide - Reaparecem amanhã)
    today = date.today()
    today_ids = [
        row.liked_id
        for row in db.query(Like.liked_id).filter(
            Like.liker_id == current_user.id,
            Like.action_type.in_(["pass", "hide"]),
            Like.created_at >= datetime.combine(today, datetime.min.time())
        ).all()
    ]

    already_ids = list(set(permanent_ids + today_ids + [current_user.id]))

    query = db.query(User).filter(
        User.id.notin_(already_ids),
        User.age >= age_min,
        User.age <= age_max,
        User.is_active == True,
    )

    if target_gender != "T":
        query = query.filter(User.gender == target_gender)
    if estado_filter:
        query = query.filter(User.estado == estado_filter)
    if cidade_filter:
        query = query.filter(User.cidade == cidade_filter)
    if h_min:
        query = query.filter(User.height_cm >= h_min)
    if h_max:
        query = query.filter(User.height_cm <= h_max)

    candidates = query.limit(limit * 4).all()

    results = []
    for p in candidates:
        priority = 3
        distance_km = None

        if p.cidade and current_user.cidade and p.cidade.lower() == current_user.cidade.lower():
            priority = 1
        elif p.estado and current_user.estado and p.estado.lower() == current_user.estado.lower():
            priority = 2

        if current_user.latitude and current_user.longitude and p.latitude and p.longitude:
            distance_km = haversine_km(
                current_user.latitude, current_user.longitude,
                p.latitude, p.longitude
            )
            if distance_km > max_distance_km:
                continue

        results.append({
            "id": p.id,
            "name": p.name,
            "age": p.age,
            "gender": p.gender,
            "estado": p.estado,
            "cidade": p.cidade,
            "bio": p.bio or "",
            "profile_photo": p.profile_photo,
            "height_cm": p.height_cm,
            "is_premium": p.is_premium,
            "distance_km": round(distance_km, 1) if distance_km is not None else None,
            "priority": priority,
        })

    results.sort(key=lambda x: (x["priority"], x["distance_km"] or 9999))
    return results[:limit]


def register_action(
    db: Session,
    liker_id: int,
    liked_id: int,
    action_type: str = "like"
) -> dict:
    """
    Registra uma ação entre usuários.
    action_type: 'like' | 'pass' | 'super_like' | 'block' | 'hide'
    """
    existing = db.query(Like).filter(
        Like.liker_id == liker_id,
        Like.liked_id == liked_id
    ).first()
    if existing:
        # Atualiza a ação se já existir
        existing.action_type = action_type
        existing.is_pass = action_type == "pass"
        existing.is_super_like = action_type == "super_like"
        db.commit()
        return {"already_done": True, "is_match": False}

    new_like = Like(
        liker_id=liker_id,
        liked_id=liked_id,
        is_pass=(action_type == "pass"),
        is_super_like=(action_type == "super_like"),
        action_type=action_type
    )
    db.add(new_like)
    db.commit()

    is_match = False
    if action_type in ("like", "super_like"):
        reverse = db.query(Like).filter(
            Like.liker_id == liked_id,
            Like.liked_id == liker_id,
            Like.action_type.in_(["like", "super_like"])
        ).first()
        is_match = reverse is not None

    return {"already_done": False, "is_match": is_match, "action_type": action_type}


def get_who_liked_me(db: Session, user_id: int) -> List[dict]:
    """Retorna usuários que curtiram (like ou super_like) o perfil."""
    likes = db.query(Like).filter(
        Like.liked_id == user_id,
        Like.action_type.in_(["like", "super_like"])
    ).all()

    result = []
    for like in likes:
        liker = db.query(User).filter(User.id == like.liker_id).first()
        if liker:
            result.append({
                "id": liker.id,
                "name": liker.name,
                "age": liker.age,
                "cidade": liker.cidade,
                "estado": liker.estado,
                "profile_photo": liker.profile_photo,
                "is_super_like": like.is_super_like,
                "liked_at": like.created_at.isoformat(),
            })
    return result


def update_user_filters(
    db: Session,
    user: User,
    looking_for: Optional[str] = None,
    filter_age_min: Optional[int] = None,
    filter_age_max: Optional[int] = None,
    filter_max_distance_km: Optional[int] = None,
    filter_height_min: Optional[int] = None,
    filter_height_max: Optional[int] = None,
    view_mode: Optional[str] = None,
) -> User:
    """Salva preferências de filtro e modo de visualização."""
    if looking_for is not None:
        user.looking_for = looking_for
    if filter_age_min is not None:
        user.filter_age_min = filter_age_min
    if filter_age_max is not None:
        user.filter_age_max = filter_age_max
    if filter_max_distance_km is not None:
        user.filter_max_distance_km = filter_max_distance_km
    if filter_height_min is not None:
        user.filter_height_min = filter_height_min
    if filter_height_max is not None:
        user.filter_height_max = filter_height_max
    if view_mode is not None:
        user.view_mode = view_mode
    db.commit()
    db.refresh(user)
    return user


def toggle_profile_visibility(db: Session, user: User) -> bool:
    """Alterna visibilidade do perfil (ocultar/mostrar). Retorna novo estado."""
    user.is_active = not user.is_active
    db.commit()
    return user.is_active

def get_my_matches(db: Session, user_id: int) -> List[dict]:
    """Retorna usuários que possuem um match mútuo com o usuário logado."""
    from app.models.like import Like
    from app.models.user import User

    # 1. Buscar IDs de quem o usuário curtiu
    my_likes = db.query(Like.liked_id).filter(
        Like.liker_id == user_id,
        Like.action_type.in_(["like", "super_like"])
    ).all()
    my_liked_ids = [l[0] for l in my_likes]

    if not my_liked_ids:
        return []

    # 2. Buscar quem desses IDs curtiu o usuário de volta
    matches = db.query(Like).filter(
        Like.liked_id == user_id,
        Like.liker_id.in_(my_liked_ids),
        Like.action_type.in_(["like", "super_like"])
    ).all()

    result = []
    for match in matches:
        other_user = db.query(User).filter(User.id == match.liker_id).first()
        if other_user:
            result.append({
                "id": other_user.id,
                "name": other_user.name,
                "age": other_user.age,
                "profile_photo": other_user.profile_photo,
                "cidade": other_user.cidade
            })
    return result
