# 📁 Estructura Completa del Backend

## 🗂️ Estructura General

```
backend/
├── main.py                 # ⭐ Punto de entrada principal
├── app/                    # 📦 Paquete principal de la aplicación
│   ├── api/               # 🌐 Endpoints/Rutas (lo que el frontend llama)
│   ├── core/              # ⚙️ Configuración central (DB, auth, config)
│   ├── models/            # 🗄️ Modelos de base de datos (tablas)
│   ├── schemas/           # 📋 Validación de datos (formularios)
│   ├── services/          # 🔧 Lógica de negocio (IA, etc.)
│   └── utils/             # 🛠️ Funciones auxiliares reutilizables
├── scripts/               # 📜 Scripts de utilidad
├── venv/                  # 🐍 Entorno virtual (dependencias)
└── requirements.txt       # 📦 Lista de dependencias
```

---

## 📄 Archivos Principales

### `main.py` - El Punto de Entrada

**¿Qué hace?**
Es el archivo que ejecutas con `python main.py`. Es el corazón de la aplicación.

**Funciones:**
- ✅ Crea la aplicación FastAPI
- ✅ Configura CORS (permite que el frontend se conecte)
- ✅ Crea las tablas de la base de datos
- ✅ Registra todos los routers (rutas)
- ✅ Inicia el servidor en el puerto 8000

**Ejemplo:**
```python
# Cuando ejecutas: python main.py
# Esto inicia el servidor en http://localhost:8000
```

---

## 📦 Carpeta `app/` - Paquete Principal

### `app/__init__.py`
Archivo que convierte la carpeta en un paquete de Python (permite importar cosas).

---

## 🌐 Carpeta `app/api/` - Endpoints/Rutas

**¿Qué hace?**
Contiene todas las rutas que el frontend puede llamar (ej: `/auth/login`, `/recipes/recommend`).

### `app/api/auth.py`
**Endpoints de autenticación:**
- `POST /auth/register` - Registra un nuevo usuario
- `POST /auth/login` - Inicia sesión
- `GET /auth/me` - Obtiene información del usuario actual
- `GET /auth/users` - Lista todos los usuarios (solo desarrollo)

**Ejemplo de uso:**
```javascript
// Frontend llama esto:
axios.post('http://localhost:8000/auth/register', { username, password })
```

### `app/api/recipes.py`
**Endpoints de recetas:**
- `POST /recipes/recommend` - Genera una receta con IA
- `GET /recipes` - Obtiene todas las recetas guardadas
- `GET /recipes/{id}` - Obtiene una receta específica

**Ejemplo de uso:**
```javascript
// Frontend llama esto:
axios.post('http://localhost:8000/recipes/recommend', { ingredients: ['huevo', 'tomate'] })
```

---

## ⚙️ Carpeta `app/core/` - Configuración Central

**¿Qué hace?**
Contiene toda la configuración y funciones esenciales que se usan en toda la aplicación.

### `app/core/config.py`
**Configuración centralizada:**
- ✅ Carga variables de entorno (`.env`)
- ✅ Guarda `SECRET_KEY` (para JWT)
- ✅ Guarda `DATABASE_URL` (conexión a la base de datos)
- ✅ Guarda `OPENAI_API_KEY` (para la IA)

**¿Por qué existe?**
Antes cada archivo cargaba `.env` por separado. Ahora se hace UNA sola vez aquí.

### `app/core/database.py`
**Configuración de la base de datos:**
- ✅ Crea la conexión a PostgreSQL o SQLite
- ✅ Configura la codificación UTF-8
- ✅ Crea la función `get_db()` que se usa en todos los endpoints

**Ejemplo:**
```python
# En cualquier endpoint:
def mi_funcion(db: Session = Depends(get_db)):
    # db es la conexión a la base de datos
    usuarios = db.query(User).all()
```

### `app/core/auth.py`
**Funciones de autenticación:**
- ✅ `get_password_hash()` - Hashea contraseñas (las encripta)
- ✅ `verify_password()` - Verifica si una contraseña es correcta
- ✅ `create_access_token()` - Crea tokens JWT (para sesiones)
- ✅ `authenticate_user()` - Verifica usuario y contraseña
- ✅ `get_current_user()` - Obtiene el usuario actual desde el token

**Ejemplo:**
```python
# Cuando alguien hace login:
password_hash = get_password_hash("mi_password")  # Encripta
token = create_access_token({"sub": username})   # Crea token
```

---

## 🗄️ Carpeta `app/models/` - Modelos de Base de Datos

**¿Qué hace?**
Define cómo se guardan los datos en la base de datos (las tablas).

### `app/models/models.py`
**Define las tablas:**

#### `User` (Tabla de usuarios):
- `id` - ID único
- `username` - Nombre de usuario
- `email` - Correo electrónico
- `hashed_password` - Contraseña encriptada
- `first_name` - Nombre
- `last_name` - Apellido
- `is_active` - Si el usuario está activo
- `created_at` - Fecha de creación

#### `Recipe` (Tabla de recetas):
- `id` - ID único
- `name` - Nombre de la receta
- `description` - Descripción
- `ingredients` - Ingredientes (guardados como texto separado por comas)
- `instructions` - Instrucciones (guardadas como texto separado por |)
- `cooking_time` - Tiempo de cocción
- `difficulty` - Dificultad
- `servings` - Porciones
- `calories` - Calorías
- `created_by_ai` - Si fue creada por IA
- `user_id` - ID del usuario que la creó
- `created_at` - Fecha de creación

**Ejemplo:**
```python
# Esto crea una tabla en la base de datos:
# CREATE TABLE users (
#     id INTEGER PRIMARY KEY,
#     username VARCHAR(50),
#     ...
# )
```

---

## 📋 Carpeta `app/schemas/` - Validación de Datos

**¿Qué hace?**
Define cómo deben ser los datos que el frontend envía (valida formularios).

### `app/schemas/auth.py`
**Modelos para autenticación:**

- `UserRegister` - Datos para registrar un usuario:
  ```python
  {
    "username": "emma",
    "email": "emma@email.com",
    "password": "password123",
    "first_name": "Emma",
    "last_name": "Seo"
  }
  ```

- `UserLogin` - Datos para iniciar sesión:
  ```python
  {
    "username": "emma",
    "password": "password123"
  }
  ```

- `UserResponse` - Datos que se devuelven al frontend:
  ```python
  {
    "id": 1,
    "username": "emma",
    "email": "emma@email.com",
    "first_name": "Emma",
    "last_name": "Seo"
  }
  ```

- `Token` - Token JWT:
  ```python
  {
    "access_token": "eyJhbGc...",
    "token_type": "bearer",
    "user": { ... }
  }
  ```

### `app/schemas/recipe.py`
**Modelos para recetas:**

- `IngredientsRequest` - Ingredientes que envía el frontend:
  ```python
  {
    "ingredients": ["huevo", "tomate", "cebolla"]
  }
  ```

- `RecipeResponse` - Receta que se devuelve al frontend:
  ```python
  {
    "id": 1,
    "name": "Tortilla de patatas",
    "description": "...",
    "ingredients": ["2 huevos", "1 tomate"],
    "instructions": ["Paso 1...", "Paso 2..."],
    "cooking_time": "20 minutos",
    ...
  }
  ```

**¿Por qué existe?**
Valida que los datos que llegan del frontend sean correctos antes de procesarlos.

---

## 🔧 Carpeta `app/services/` - Lógica de Negocio

**¿Qué hace?**
Contiene la lógica compleja de negocio (no es solo guardar/obtener datos).

### `app/services/ai_service.py`
**Servicio de IA para generar recetas:**

- `generate_recipe_with_ai()` - Función que:
  1. Toma los ingredientes
  2. Llama a OpenAI (GPT-3.5)
  3. Genera una receta detallada
  4. Devuelve la receta en formato JSON

**Ejemplo:**
```python
# Cuando alguien pide una receta:
receta = await generate_recipe_with_ai(["huevo", "tomate"])
# Devuelve: { "name": "Tortilla...", "instructions": [...], ... }
```

**También tiene:**
- `create_fallback_recipe()` - Receta de respaldo si la IA falla

---

## 🛠️ Carpeta `app/utils/` - Funciones Auxiliares

**¿Qué hace?**
Funciones reutilizables que evitan repetir código.

### `app/utils/helpers.py`
**Funciones helper:**
- `user_to_response()` - Convierte un usuario de la BD a formato JSON
- `recipe_to_response()` - Convierte una receta de la BD a formato JSON

**Ejemplo:**
```python
# ANTES (código repetido):
return UserResponse(
    id=user.id,
    username=user.username,
    email=user.email,
    first_name=user.first_name,
    last_name=user.last_name
)

# AHORA (más corto):
return user_to_response(user)
```

---

## 📜 Carpeta `scripts/` - Scripts de Utilidad

**¿Qué hace?**
Scripts que puedes ejecutar manualmente para ayudar con el proyecto.

### `scripts/fix_env.py`
**Script para corregir el archivo `.env`:**
- Verifica que esté en UTF-8
- Lo reescribe si tiene problemas de codificación

**Uso:**
```bash
python scripts/fix_env.py
```

### `scripts/verificar_db.py`
**Script para verificar/crear la base de datos:**
- Verifica si `recetas_db` existe
- La crea si no existe
- Muestra mensajes claros

**Uso:**
```bash
python scripts/verificar_db.py
```

---

## 🐍 Carpeta `venv/` - Entorno Virtual

**¿Qué hace?**
Contiene todas las librerías de Python instaladas (FastAPI, SQLAlchemy, etc.).

**No toques nada aquí** - Es generado automáticamente por Python.

---

## 📦 `requirements.txt`

**¿Qué hace?**
Lista todas las dependencias del proyecto.

**Ejemplo:**
```
fastapi>=0.104.1
sqlalchemy>=2.0.23
psycopg2-binary>=2.9.9
...
```

**Uso:**
```bash
pip install -r requirements.txt  # Instala todas las dependencias
```

---

## 🔄 Flujo de una Petición

**Ejemplo: Usuario se registra**

1. **Frontend** → `POST /auth/register` con datos
2. **`main.py`** → Recibe la petición
3. **`app/api/auth.py`** → Endpoint `register()` procesa
4. **`app/schemas/auth.py`** → Valida que los datos sean correctos
5. **`app/core/auth.py`** → Hashea la contraseña
6. **`app/models/models.py`** → Crea el usuario en la BD
7. **`app/core/database.py`** → Guarda en PostgreSQL/SQLite
8. **`app/utils/helpers.py`** → Convierte a formato JSON
9. **Respuesta** → Frontend recibe el usuario creado

---

## 📝 Resumen por Carpeta

| Carpeta | Propósito | Archivos Clave |
|---------|-----------|----------------|
| `api/` | Rutas que el frontend llama | `auth.py`, `recipes.py` |
| `core/` | Configuración esencial | `config.py`, `database.py`, `auth.py` |
| `models/` | Estructura de la BD | `models.py` (User, Recipe) |
| `schemas/` | Validación de datos | `auth.py`, `recipe.py` |
| `services/` | Lógica compleja | `ai_service.py` |
| `utils/` | Funciones auxiliares | `helpers.py` |
| `scripts/` | Herramientas manuales | `fix_env.py`, `verificar_db.py` |

---

## 🎯 Archivos `__init__.py`

**¿Qué son?**
Archivos vacíos (o con comentarios) que convierten las carpetas en "paquetes" de Python.

**¿Para qué sirven?**
Permiten hacer `from app.api import auth` en lugar de rutas complicadas.

**No necesitas modificarlos** - Solo existen para que Python reconozca las carpetas.

---

¡Espero que esto te ayude a entender toda la estructura! 🚀

