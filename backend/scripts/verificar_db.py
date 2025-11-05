#!/usr/bin/env python3
"""
Script para verificar y crear la base de datos recetas_db si no existe
"""
import os
import sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

# Cargar variables de entorno con codificación UTF-8
try:
    load_dotenv(encoding='utf-8')
except:
    load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./recetas.db")

def verificar_crear_db():
    """Verifica si la base de datos existe y la crea si no existe"""
    
    # Si es SQLite, solo verificar que el archivo exista
    if DATABASE_URL.startswith("sqlite"):
        db_file = DATABASE_URL.replace("sqlite:///./", "")
        if os.path.exists(db_file):
            print(f"✅ Base de datos SQLite encontrada: {db_file}")
            return True
        else:
            print(f"⚠️  Base de datos SQLite no encontrada: {db_file}")
            print("   Se creará automáticamente cuando ejecutes el backend.")
            return True
    
    # Para PostgreSQL, necesitamos conectar a la base de datos 'postgres' primero
    if DATABASE_URL.startswith("postgresql"):
        try:
            # Extraer información de la URL
            # Formato: postgresql://usuario:contraseña@host:puerto/nombre_db
            parts = DATABASE_URL.replace("postgresql://", "").split("@")
            if len(parts) != 2:
                print("❌ Error: Formato de DATABASE_URL incorrecto")
                print("   Formato esperado: postgresql://usuario:contraseña@localhost:5432/recetas_db")
                return False
            
            auth_part = parts[0]
            host_db_part = parts[1]
            
            # Separar usuario y contraseña
            user_pass = auth_part.split(":")
            if len(user_pass) != 2:
                print("❌ Error: Usuario o contraseña no encontrados en DATABASE_URL")
                return False
            
            username = user_pass[0]
            password = user_pass[1]
            
            # Separar host:puerto y nombre_db
            host_port = host_db_part.split("/")[0]
            db_name = host_db_part.split("/")[1] if "/" in host_db_part else None
            
            if not db_name:
                print("❌ Error: Nombre de base de datos no encontrado en DATABASE_URL")
                return False
            
            host = host_port.split(":")[0]
            port = host_port.split(":")[1] if ":" in host_port else "5432"
            
            # Conectar a la base de datos 'postgres' (que siempre existe)
            postgres_url = f"postgresql://{username}:{password}@{host}:{port}/postgres"
            
            print(f"🔌 Conectando a PostgreSQL en {host}:{port}...")
            engine = create_engine(postgres_url, pool_pre_ping=True)
            
            with engine.connect() as conn:
                # Verificar si la base de datos existe
                result = conn.execute(
                    text("SELECT 1 FROM pg_database WHERE datname = :db_name"),
                    {"db_name": db_name}
                )
                exists = result.fetchone() is not None
                
                if exists:
                    print(f"✅ Base de datos '{db_name}' ya existe")
                    return True
                else:
                    print(f"⚠️  Base de datos '{db_name}' no existe")
                    print(f"📝 Creando base de datos '{db_name}'...")
                    
                    # Terminar todas las conexiones a la base de datos antes de crearla
                    conn.execute(text("COMMIT"))
                    conn.execute(text(f"CREATE DATABASE {db_name}"))
                    conn.commit()
                    
                    print(f"✅ Base de datos '{db_name}' creada exitosamente")
                    return True
                    
        except OperationalError as e:
            print(f"❌ Error de conexión a PostgreSQL: {e}")
            print("\n💡 Verifica:")
            print("   1. Que PostgreSQL esté corriendo (services.msc)")
            print("   2. Que la contraseña en .env sea correcta")
            print("   3. Que el usuario 'postgres' exista")
            return False
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            return False
    
    print(f"⚠️  Tipo de base de datos no reconocido: {DATABASE_URL}")
    return False

if __name__ == "__main__":
    print("=" * 50)
    print("🔍 Verificando base de datos...")
    print("=" * 50)
    print(f"📊 DATABASE_URL: {DATABASE_URL.replace(DATABASE_URL.split('@')[0].split(':')[-1] if '@' in DATABASE_URL else '', '***') if 'postgresql' in DATABASE_URL else DATABASE_URL}")
    print()
    
    success = verificar_crear_db()
    
    print()
    if success:
        print("✅ Verificación completada")
        sys.exit(0)
    else:
        print("❌ Verificación falló")
        sys.exit(1)

