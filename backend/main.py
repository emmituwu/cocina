import os
import sys

# Prevenir la generación de archivos __pycache__
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
sys.dont_write_bytecode = True

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.config import load_env
from app.core.database import engine
from app.models.models import Base
from app.api import auth, recipes

# Cargar variables de entorno
load_env()

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crear tablas (solo si no existen)
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    logger.warning(f"No se pudieron crear las tablas: {e}. Continuando sin base de datos.")

# Crear aplicación FastAPI
app = FastAPI(title="Sistema de Recomendación de Recetas", version="1.0.0")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(auth.router)
app.include_router(recipes.router)

@app.get("/")
async def root():
    return {"message": "API de Recomendación de Recetas con IA"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
