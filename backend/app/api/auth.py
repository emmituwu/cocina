from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List
import logging

from app.core.database import get_db
from app.core.auth import (
    get_password_hash,
    authenticate_user,
    create_access_token,
    get_current_user
)
from app.models.models import User
from app.schemas.auth import UserRegister, UserLogin, UserResponse, Token
from app.utils.helpers import user_to_response

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    Registra un nuevo usuario
    """
    try:
        # Verificar si el usuario ya existe
        existing_user = db.query(User).filter(
            (User.username == user_data.username) | (User.email == user_data.email)
        ).first()
        
        if existing_user:
            if existing_user.username == user_data.username:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="El nombre de usuario ya está en uso"
                )
            if existing_user.email == user_data.email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="El correo electrónico ya está registrado"
                )
        
        # Validar contraseña
        if len(user_data.password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La contraseña debe tener al menos 6 caracteres"
            )
        
        # Validar longitud máxima (bcrypt tiene límite de 72 bytes)
        password_bytes = len(user_data.password.encode('utf-8'))
        logger.info(f"Longitud de contraseña en bytes: {password_bytes}, en caracteres: {len(user_data.password)}")
        
        if password_bytes > 72:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"La contraseña es demasiado larga ({password_bytes} bytes). Máximo permitido: 72 bytes."
            )
        
        # Crear nuevo usuario
        hashed_password = get_password_hash(user_data.password)
        db_user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            is_active=True
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        logger.info(f"Usuario registrado exitosamente: {db_user.username}")
        
        return user_to_response(db_user)
    except HTTPException:
        raise
    except UnicodeDecodeError as e:
        logger.error(f"Error de codificación UTF-8: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error de codificación. Verifica que el archivo .env esté guardado en UTF-8 y que no tenga caracteres especiales."
        )
    except Exception as e:
        error_msg = str(e)
        if "utf-8" in error_msg.lower() or "codec" in error_msg.lower():
            logger.error(f"Error de codificación: {error_msg}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error de codificación. Verifica que el archivo .env esté guardado en UTF-8."
            )
        if "password cannot be longer" in error_msg.lower() or "72 bytes" in error_msg.lower():
            logger.error(f"Error de longitud de contraseña: {error_msg}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La contraseña es demasiado larga. Por favor, usa una contraseña de máximo 72 caracteres."
            )
        logger.error(f"Error al registrar usuario: {error_msg}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {error_msg}"
        )

@router.post("/login", response_model=Token)
async def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """
    Inicia sesión y obtiene un token de acceso
    """
    user = authenticate_user(db, login_data.username, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.username})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=user_to_response(user)
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Obtiene la información del usuario actualmente autenticado
    """
    return user_to_response(current_user)

@router.get("/users", response_model=List[UserResponse])
async def get_all_users(db: Session = Depends(get_db)):
    """
    Obtiene todos los usuarios registrados (solo para desarrollo/administración)
    """
    users = db.query(User).filter(User.is_active == True).all()
    return [user_to_response(user) for user in users]

