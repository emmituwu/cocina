#!/usr/bin/env python3
"""
Script para verificar y corregir el archivo .env
"""
import os
import sys

def verificar_corregir_env():
    """Verifica y corrige el archivo .env"""
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    env_example_path = os.path.join(os.path.dirname(__file__), ".env.example")
    
    print("=" * 60)
    print("🔍 Verificando archivo .env...")
    print("=" * 60)
    
    # Verificar si existe .env.example
    if os.path.exists(env_example_path):
        print(f"✅ Archivo .env.example encontrado")
    else:
        print(f"⚠️  Archivo .env.example no encontrado")
    
    # Verificar si existe .env
    if not os.path.exists(env_path):
        print(f"\n❌ Archivo .env NO existe")
        print(f"\n📝 Creando archivo .env desde .env.example...")
        
        if os.path.exists(env_example_path):
            try:
                # Leer .env.example con diferentes codificaciones
                for encoding in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']:
                    try:
                        with open(env_example_path, 'r', encoding=encoding) as f:
                            content = f.read()
                        print(f"✅ Leído .env.example con codificación: {encoding}")
                        break
                    except UnicodeDecodeError:
                        continue
                
                # Escribir .env en UTF-8
                with open(env_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"✅ Archivo .env creado en UTF-8")
                return True
            except Exception as e:
                print(f"❌ Error al crear .env: {e}")
                return False
        else:
            print(f"\n📝 Creando archivo .env básico...")
            contenido_basico = """# Base de datos PostgreSQL
DATABASE_URL=postgresql://postgres:TU_CONTRASEÑA@localhost:5432/recetas_db

# Clave secreta para JWT (cambia esto por una clave segura)
SECRET_KEY=tu-clave-secreta-super-segura-cambiar-en-produccion-123456789

# API Key de OpenAI (opcional)
OPENAI_API_KEY=tu-api-key-aqui
"""
            try:
                with open(env_path, 'w', encoding='utf-8') as f:
                    f.write(contenido_basico)
                print(f"✅ Archivo .env creado en UTF-8")
                print(f"\n⚠️  IMPORTANTE: Edita el archivo .env y reemplaza:")
                print(f"   - TU_CONTRASEÑA con tu contraseña de PostgreSQL")
                return True
            except Exception as e:
                print(f"❌ Error al crear .env: {e}")
                return False
    else:
        print(f"✅ Archivo .env existe")
        
        # Intentar leer el archivo con diferentes codificaciones
        print(f"\n🔍 Verificando codificación del archivo .env...")
        
        for encoding in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']:
            try:
                with open(env_path, 'r', encoding=encoding) as f:
                    content = f.read()
                print(f"✅ Archivo leído con codificación: {encoding}")
                
                # Si no es UTF-8, reescribirlo en UTF-8
                if encoding != 'utf-8':
                    print(f"⚠️  El archivo NO está en UTF-8 (está en {encoding})")
                    print(f"📝 Reescribiendo en UTF-8...")
                    
                    # Hacer backup
                    backup_path = env_path + ".backup"
                    with open(backup_path, 'w', encoding=encoding) as f:
                        f.write(content)
                    print(f"✅ Backup creado: {backup_path}")
                    
                    # Reescribir en UTF-8
                    with open(env_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    print(f"✅ Archivo reescrito en UTF-8")
                    return True
                else:
                    print(f"✅ El archivo ya está en UTF-8")
                    return True
                    
            except UnicodeDecodeError:
                continue
            except Exception as e:
                print(f"❌ Error al leer archivo: {e}")
                return False
        
        print(f"❌ No se pudo leer el archivo con ninguna codificación estándar")
        return False

if __name__ == "__main__":
    success = verificar_corregir_env()
    print()
    if success:
        print("✅ Verificación completada")
        sys.exit(0)
    else:
        print("❌ Verificación falló")
        sys.exit(1)

