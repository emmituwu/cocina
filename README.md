# 🍳 Sistema de Recomendación de Recetas con IA

Sistema que recomienda recetas personalizadas basadas en los ingredientes que tienes disponibles, utilizando Inteligencia Artificial para generar recetas creativas y deliciosas.

## ✨ Características

- 🎯 **Recomendaciones con IA**: Genera recetas únicas usando OpenAI GPT
- 📊 **Base de datos PostgreSQL**: Almacena recetas generadas como respaldo
- 🎨 **Interfaz moderna**: Frontend React con diseño atractivo y responsive
- ⚡ **API REST**: Backend FastAPI para gestión de recetas
- 🔄 **Persistencia**: Guarda todas las recetas generadas en la base de datos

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

Crea un archivo `.env` en la carpeta `backend/` basándote en `.env.example`:

```bash
# backend/.env
DATABASE_URL=postgresql://tu_usuario:tu_contraseña@localhost:5432/recetas_db
OPENAI_API_KEY=tu_api_key_de_openai
```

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

## 📖 Uso

1. Abre tu navegador en `http://localhost:3000`
2. Ingresa los ingredientes que tienes disponibles (uno por uno)
3. Haz clic en "🍽️ Generar Receta"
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

### POST `/recipes/recommend`
Genera una receta basada en ingredientes proporcionados.

**Request Body:**
```json
{
  "ingredients": ["pollo", "tomate", "cebolla"]
}
```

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

### GET `/recipes`
Obtiene todas las recetas guardadas en la base de datos.

### GET `/recipes/{recipe_id}`
Obtiene una receta específica por ID.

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
- El sistema tiene un fallback que genera recetas básicas si la IA falla

### Puerto en uso
- Cambia el puerto en `main.py` (backend) o `vite.config.js` (frontend)
- Asegúrate de que los puertos 8000 y 3000 estén libres

## 📝 Notas

- Las recetas se generan usando OpenAI GPT-3.5-turbo
- Todas las recetas generadas se guardan automáticamente en PostgreSQL
- El sistema puede sugerir ingredientes adicionales comunes (sal, aceite, especias)
- Si la IA falla, se genera una receta básica como respaldo

## 📄 Licencia

Este proyecto es de código abierto y está disponible para uso personal.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Siéntete libre de mejorar el proyecto.

