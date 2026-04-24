from pydantic import BaseModel, EmailStr
from typing import Optional

class UserCreate(BaseModel):
    name: str
    age: int
    email: EmailStr
    password: str
    estado: str
    cidade: str
    gender: str
    looking_for: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    estado: str
    cidade: str
    is_premium: bool

    class Config:
        from_attributes = True
