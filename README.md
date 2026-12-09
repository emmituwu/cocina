# 🍳 Sistema de Recomendación de Recetas con IA

Sistema que recomienda recetas personalizadas basadas en los ingredientes que tienes disponibles, utilizando Inteligencia Artificial para generar recetas creativas y deliciosas.

![Demo: se describe un desayuno rápido con huevos, se elige el filtro Comida Rápida, aparece la receta, se tildan ingredientes y se guarda en Mis recetas](docs/demo.gif)

## ✨ Características

- 🎯 **Recomendaciones con IA**: Primero busca entre recetas precargadas; si ninguna coincide, genera una nueva con la API de OpenAI
- 🧩 **Respuesta siempre completa**: La IA responde con Structured Outputs (un JSON Schema estricto), así la receta llega con todos sus campos
- 🔁 **Otra versión**: Pide otra receta distinta para el mismo pedido
- ⭐ **Mis recetas**: Guardá las recetas que te gustan, volvé a abrirlas o borralas. Cada persona ve solo las suyas
- 🛟 **Errores claros**: Si la IA no responde (por ejemplo, sin crédito), la app lo avisa en lugar de inventar una receta genérica
- 🔐 **Cuentas de usuario**: Registro e inicio de sesión con contraseñas hasheadas (bcrypt) y tokens JWT
- 📊 **Base de datos PostgreSQL**: Guarda los usuarios y sus recetas
- ✅ **Tests**: pytest cubre la generación, los errores de la IA, la validación y la privacidad de las recetas
- 🎨 **Interfaz moderna**: Frontend React con diseño responsive
- ⚡ **API REST**: Backend FastAPI

## 🔒 Seguridad

- Generar recetas pide sesión, así nadie puede gastar el crédito de OpenAI desde afuera.
- Los pedidos tienen límite de tamaño: hasta 20 textos de hasta 300 caracteres.
- Las recetas guardadas son privadas: si pedís una de otra persona, la API responde 404.
- No hay ninguna ruta pública que liste usuarios. Para verlos en desarrollo, se consulta la base (ver `VER_USUARIOS.md`).
- Los tokens se firman con `SECRET_KEY` del `.env`. No hay clave escrita en el código.
- Los errores no muestran detalles internos del servidor.

## 🚀 Tecnologías

### Backend
- **Python 3.9+**
- **FastAPI**: Framework web moderno y rápido
- **SQLAlchemy**: ORM para PostgreSQL
- **OpenAI API**: Para generar recetas con IA
- **PostgreSQL**: Base de datos de respaldo

### Frontend
- **React 18**: Biblioteca de UI
- **Vite**: Build tool rápido
- **Axios**: Cliente HTTP
- **CSS3**: Estilos modernos con gradientes

## 📋 Requisitos Previos

1. **Python 3.9 o superior**
2. **Node.js 16 o superior**
3. **PostgreSQL** instalado y corriendo
4. **API Key de OpenAI** (obtén una en https://platform.openai.com/)

## 🛠️ Instalación

### 1. Clonar el repositorio (si aplica)

```bash
cd comida
```

### 2. Configurar Backend

```bash
cd backend

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Configurar Base de Datos PostgreSQL

Crea una base de datos en PostgreSQL:

```sql
CREATE DATABASE recetas_db;
```

### 4. Configurar Variables de Entorno

Crea un archivo `.env` en la carpeta `backend/` basándote en `backend/.env.example`:

```bash
# backend/.env
DATABASE_URL=postgresql://tu_usuario:tu_contraseña@localhost:5432/recetas_db
OPENAI_API_KEY=tu_api_key_de_openai
OPENAI_MODEL=gpt-4.1-mini   # opcional
SECRET_KEY=una_clave_larga_y_aleatoria
```

Para generar `SECRET_KEY`: `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Si falta, el backend inventa una al arrancar y las sesiones se cierran cada vez que se reinicia.

### 5. Configurar Frontend

```bash
cd frontend

# Instalar dependencias
npm install
```

## 🚀 Ejecución

### Iniciar Backend

```bash
cd backend

# Activar entorno virtual si no está activo
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Ejecutar servidor
python main.py
```

El backend estará disponible en: `http://localhost:8000`

Puedes ver la documentación de la API en: `http://localhost:8000/docs`

### Iniciar Frontend

```bash
cd frontend

npm run dev
```

El frontend estará disponible en: `http://localhost:3000`

### Correr los tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

Usan una base SQLite temporal y no llaman a OpenAI.

## 📖 Uso

1. Abre tu navegador en `http://localhost:3000`
2. Crea una cuenta o inicia sesión
3. Describe qué querés comer o qué ingredientes tenés, y elegí filtros si querés
4. Haz clic en "🍽️ Generar Receta"
4. ¡Disfruta de tu receta personalizada generada por IA!

## 📁 Estructura del Proyecto

```
comida/
├── backend/
│   ├── main.py              # Aplicación principal FastAPI
│   ├── models.py            # Modelos de base de datos
│   ├── database.py          # Configuración de PostgreSQL
│   ├── ai_service.py        # Servicio de integración con OpenAI
│   ├── requirements.txt     # Dependencias de Python
│   └── .env.example         # Ejemplo de variables de entorno
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Componente principal
│   │   ├── App.css          # Estilos
│   │   ├── main.jsx         # Punto de entrada
│   │   └── index.css        # Estilos globales
│   ├── index.html
│   ├── package.json         # Dependencias de Node
│   └── vite.config.js       # Configuración de Vite
└── README.md
```

## 🔌 API Endpoints

### POST `/auth/register` y POST `/auth/login`
Crean una cuenta e inician sesión. El login devuelve un token JWT.

### GET `/auth/me`
Devuelve el usuario de la sesión. Pide el token.

### POST `/recipes/recommend`
Busca o genera una receta. Pide el token en el header `Authorization: Bearer <token>`.

**Request Body** (el primer texto es la descripción; los demás, filtros; `remix: true` pide otra versión):
```json
{
  "ingredients": ["pollo con tomate y cebolla", "30 Minutos"],
  "remix": false
}
```

Si la IA no está disponible responde `503` con un mensaje para mostrar.

**Response:**
```json
{
  "id": 1,
  "name": "Pollo con Tomate y Cebolla",
  "description": "Una deliciosa receta...",
  "ingredients": ["pollo", "tomate", "cebolla", "sal", "aceite"],
  "instructions": ["Paso 1", "Paso 2", ...],
  "cooking_time": "30 minutos",
  "difficulty": "Fácil",
  "created_by_ai": true
}
```

### POST `/recipes`
Guarda una receta en "Mis recetas" de la persona que inició sesión.

### GET `/recipes`
Lista las recetas guardadas de la persona que inició sesión.

### GET `/recipes/{recipe_id}` y DELETE `/recipes/{recipe_id}`
Abren o borran una receta guardada propia. Todas estas rutas piden el token.

## 🎨 Características de la Interfaz

- ✨ Diseño moderno con gradientes
- 📱 Responsive (funciona en móviles)
- 🎯 Interfaz intuitiva
- ⚡ Animaciones suaves
- 🏷️ Etiquetas visuales para ingredientes

## 🔧 Solución de Problemas

### Error de conexión a PostgreSQL
- Verifica que PostgreSQL esté corriendo
- Revisa las credenciales en el archivo `.env`
- Asegúrate de que la base de datos `recetas_db` existe

### Error con OpenAI API
- Verifica que tu API key sea válida
- Revisa que tengas créditos disponibles en tu cuenta de OpenAI
- Si la IA falla, las recetas precargadas siguen andando y la app avisa con un mensaje claro

### Puerto en uso
- Cambia el puerto en `main.py` (backend) o `vite.config.js` (frontend)
- Asegúrate de que los puertos 8000 y 3000 estén libres

## 📝 Notas

- Las recetas se generan con `gpt-4.1-mini` por defecto; se cambia con `OPENAI_MODEL`
- El sistema puede sugerir ingredientes adicionales comunes (sal, aceite, especias)

## 📄 Licencia

Este proyecto es de código abierto y está disponible para uso personal.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Siéntete libre de mejorar el proyecto.

