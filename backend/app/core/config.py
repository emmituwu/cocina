"""
Configuración centralizada del backend
"""
import os
from dotenv import load_dotenv

def load_env():
    """
    Carga variables de entorno con codificación UTF-8 explícita
    """
    try:
        load_dotenv(encoding='utf-8')
    except Exception:
        # Si falla, intentar sin especificar codificación
        load_dotenv()

# Cargar variables de entorno al importar el módulo
load_env()

# Variables de configuración
SECRET_KEY = os.getenv("SECRET_KEY", "tu-clave-secreta-super-segura-cambiar-en-produccion")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./recetas.db"
)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

