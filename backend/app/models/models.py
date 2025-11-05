from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Recipe(Base):
    __tablename__ = "recipes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=False)
    ingredients = Column(Text, nullable=False)  # Almacenado como string separado por comas
    instructions = Column(Text, nullable=False)  # Almacenado como string separado por |
    cooking_time = Column(String(50), nullable=True)
    difficulty = Column(String(20), nullable=True)
    servings = Column(String(20), nullable=True)  # Porciones/raciones
    calories = Column(String(50), nullable=True)  # Calorías aproximadas
    prep_time = Column(String(50), nullable=True)  # Tiempo de preparación
    created_by_ai = Column(Boolean, default=True)
    user_id = Column(Integer, nullable=True)  # ID del usuario que creó la receta (opcional)
    created_at = Column(DateTime, default=datetime.utcnow)

