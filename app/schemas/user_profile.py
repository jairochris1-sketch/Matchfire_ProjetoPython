from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, HttpUrl

class UserProfileSchema(BaseModel):
    user_email: str
    name: str
    age: int
    estado: str   
    cidade: str   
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
    status: str = "active" 
    expires_at: datetime
    delete_requested_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # Permite conversão de models SQLAlchemy em Pydantic (substitui o antigo orm_mode)

class MatchSchema(BaseModel):
    user_a: str
    user_b: str
    user_b_name: str
    user_b_image: HttpUrl
    last_message: Optional[str] = None
    last_message_time: Optional[datetime] = None
    unread_count: int = 0
