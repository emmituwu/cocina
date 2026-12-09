"""
Configuración centralizada del backend
"""
import logging
import os
import secrets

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
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    # Antes había una clave fija escrita acá, y con ella cualquiera podía
    # fabricar un token válido. Ahora, si falta, se inventa una al arrancar:
    # funciona, pero las sesiones se cierran cada vez que se reinicia.
    SECRET_KEY = secrets.token_urlsafe(48)
    logging.getLogger(__name__).warning(
        "Falta SECRET_KEY en .env: se generó una temporal. Las sesiones se cierran al reiniciar."
    )
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./recetas.db"
)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# El modelo se puede cambiar sin tocar código. gpt-3.5-turbo, el que se usaba antes, ya no existe.
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

