from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    age = Column(Integer)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    
    estado = Column(String)
    cidade = Column(String)
    
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    gender = Column(String)         # 'H', 'M', 'NB'
    looking_for = Column(String)    # 'H', 'M', 'T'
    
    filter_age_min = Column(Integer, default=18)
    filter_age_max = Column(Integer, default=50)
    filter_max_distance_km = Column(Integer, default=100)
    filter_height_min = Column(Integer, nullable=True)
    filter_height_max = Column(Integer, nullable=True)

    height_cm = Column(Integer, nullable=True)
    bio = Column(Text, nullable=True)
    profile_photo = Column(String, nullable=True)
    view_mode = Column(String, default='cards')
    is_active = Column(Boolean, default=True)
    is_premium = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamento com a galeria de fotos
    photos = relationship("UserPhoto", back_populates="owner")

class UserPhoto(Base):
    __tablename__ = "user_photos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    photo_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="photos")
