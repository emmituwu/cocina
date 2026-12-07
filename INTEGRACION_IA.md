# 🤖 Integración con Inteligencia Artificial - Explicación Técnica

## 📋 Speech para Explicar la Integración con IA

### Versión Corta (30 segundos)
"Nuestra aplicación es un sistema completo de generación de recetas con autenticación de usuarios e Inteligencia Artificial. Los usuarios pueden registrarse o iniciar sesión, y sus datos se almacenan de forma segura en PostgreSQL. Una vez autenticados, pueden generar recetas completamente personalizadas usando Inteligencia Artificial de OpenAI (GPT-3.5-turbo). Cada vez que un usuario describe sus ingredientes o preferencias, el sistema envía esa información a la API de OpenAI, que genera una receta única y detallada en tiempo real. La integración se realiza a través de la API de OpenAI, donde enviamos la descripción del usuario junto con filtros dietéticos, y recibimos recetas personalizadas en formato JSON con ingredientes, instrucciones paso a paso, tiempos y calorías."

### Versión Detallada (2-3 minutos)
"Nuestra aplicación utiliza Inteligencia Artificial para generar recetas completamente personalizadas en tiempo real. 

**Flujo Completo del Sistema (Autenticación + Generación con IA):**

**Fase 1: Autenticación del Usuario**
1. El usuario puede registrarse creando una cuenta nueva (POST /auth/register) o iniciar sesión con credenciales existentes (POST /auth/login)
2. Durante el registro, el backend valida los datos (username, email, contraseña) y crea un nuevo usuario en la base de datos PostgreSQL
3. Durante el login, el backend autentica las credenciales contra la base de datos PostgreSQL
4. Si la autenticación es exitosa, el backend genera un token JWT (válido por 30 días) y lo envía al frontend
5. El frontend guarda el token JWT en localStorage junto con los datos del usuario
6. Todas las peticiones posteriores incluyen el token en el header Authorization: Bearer {token}

**Fase 2: Generación de Recetas con IA**
7. El usuario escribe ingredientes o describe lo que quiere cocinar en el frontend (React)
8. El frontend envía la petición al backend (FastAPI) con la descripción, filtros dietéticos y el token de autenticación
9. El backend valida el token JWT y verifica que el usuario esté autenticado
10. El backend procesa la información y construye un prompt profesional
11. Se envía el prompt a la API de OpenAI (GPT-3.5-turbo)
12. La IA analiza la descripción y genera una receta personalizada
13. El backend recibe la respuesta en formato JSON y la valida
14. La receta se muestra al usuario con todos los detalles

**Integración con OpenAI:**
- Usamos el modelo GPT-3.5-turbo de OpenAI, optimizado para generación de contenido
- La API key se configura mediante variables de entorno para máxima seguridad
- El sistema envía un prompt detallado y profesional que incluye:
  - La descripción completa del usuario
  - Filtros dietéticos seleccionados (vegetariano, sin gluten, bajo en calorías, etc.)
  - Instrucciones específicas para generar recetas profesionales y detalladas
  - Reglas sobre formato, técnicas culinarias y estructura
- La IA responde con un JSON estructurado que incluye:
  - Nombre creativo de la receta
  - Descripción atractiva
  - Lista de ingredientes con cantidades específicas
  - Instrucciones paso a paso detalladas
  - Tiempos de preparación y cocción
  - Nivel de dificultad
  - Porciones
  - Calorías aproximadas

**Sistema de Respaldo:**
Si la IA no está disponible o hay un error de conexión, el sistema tiene un modo fallback inteligente que genera recetas básicas pero funcionales, garantizando que el usuario siempre reciba una respuesta útil."

---

## 📁 Archivos Relacionados con la Autenticación

### 1. **Backend - API de Autenticación**
📄 `backend/app/api/auth.py`
- **Endpoints principales:**
  - `POST /auth/register` - Registro de nuevos usuarios
  - `POST /auth/login` - Inicio de sesión y obtención de token JWT
  - `GET /auth/me` - Obtener información del usuario actual
- **Responsabilidad:**
  - Valida datos de registro (username, email, contraseña)
  - Autentica usuarios contra la base de datos PostgreSQL
  - Genera tokens JWT para sesiones autenticadas
  - Maneja errores de autenticación y validación

### 2. **Backend - Lógica de Autenticación**
📄 `backend/app/core/auth.py`
- **Funciones principales:**
  - `get_password_hash()` - Hashea contraseñas con bcrypt
  - `verify_password()` - Verifica contraseñas contra hash
  - `authenticate_user()` - Autentica usuario en la base de datos
  - `create_access_token()` - Genera token JWT (válido 30 días)
  - `get_current_user()` - Valida token JWT y obtiene usuario actual
- **Seguridad:** Usa OAuth2 con Bearer tokens, bcrypt para contraseñas

### 3. **Backend - Modelo de Usuario**
📄 `backend/app/models/models.py`
- **Modelo:** `User`
- **Campos:** username, email, hashed_password, first_name, last_name, is_active, created_at
- **Base de datos:** PostgreSQL
- **Responsabilidad:** Define la estructura de datos del usuario en la base de datos

### 4. **Backend - Esquemas de Autenticación**
📄 `backend/app/schemas/auth.py`
- **Schemas:**
  - `UserRegister` - Datos para registro (username, email, password, first_name, last_name)
  - `UserLogin` - Datos para login (username, password)
  - `UserResponse` - Respuesta con datos del usuario (sin contraseña)
  - `Token` - Respuesta con token JWT y datos del usuario
- **Responsabilidad:** Valida y estructura los datos de entrada y salida de la API

### 5. **Backend - Base de Datos**
📄 `backend/app/core/database.py`
- **Responsabilidad:**
  - Configuración de conexión a PostgreSQL
  - Gestión de sesiones de base de datos
  - Función `get_db()` para dependencias de FastAPI

### 6. **Frontend - Componente de Login**
📄 `frontend/src/components/Login.jsx`
- **Responsabilidad:**
  - Formulario de inicio de sesión
  - Envía credenciales al backend
  - Guarda token JWT en localStorage
  - Redirige al usuario a la aplicación principal

### 7. **Frontend - Componente de Registro**
📄 `frontend/src/components/Register.jsx`
- **Responsabilidad:**
  - Formulario de registro de nuevos usuarios
  - Valida datos antes de enviar
  - Envía datos al backend para crear cuenta
  - Redirige al login después del registro exitoso

### 8. **Frontend - Componente Principal (App)**
📄 `frontend/src/components/App.jsx`
- **Funciones de autenticación:**
  - Verifica token JWT al cargar
  - Incluye token en headers de peticiones API
  - Maneja logout y limpieza de localStorage
  - Redirige a login si no hay token válido

---

## 📁 Archivos Relacionados con la Integración de IA

### 1. **Backend - Servicio de IA**
📄 `backend/app/services/ai_service.py`
- **Función principal:** `generate_recipe_with_ai()`
- **Responsabilidad:** 
  - Inicializa el cliente de OpenAI
  - Construye el prompt profesional para la IA
  - Envía la petición a la API de OpenAI
  - Procesa y valida la respuesta JSON
  - Maneja errores y activa el modo fallback si es necesario
- **Modelo usado:** GPT-3.5-turbo
- **Configuración:** Temperature 0.8, Max tokens 2500

### 2. **Backend - Configuración**
📄 `backend/app/core/config.py`
- **Variable clave:** `OPENAI_API_KEY`
- **Responsabilidad:** 
  - Carga la API key desde variables de entorno (.env)
  - Centraliza la configuración de la aplicación
- **Seguridad:** La API key nunca se expone en el código, solo en variables de entorno

### 3. **Backend - Endpoint de Recetas**
📄 `backend/app/api/recipes.py`
- **Endpoint:** `POST /recipes/recommend`
- **Responsabilidad:** 
  - Recibe la petición del frontend con ingredientes y filtros
  - Procesa la información del usuario
  - Llama al servicio de IA para generar la receta
  - Valida y formatea la respuesta
- **Flujo:** Frontend → API → AI Service → OpenAI API → Respuesta

### 4. **Backend - Servicio de Matching Inteligente**
📄 `backend/app/services/recipe_matcher.py`
- **Función principal:** `find_best_match()`
- **Responsabilidad:** 
  - Optimiza las búsquedas y mejora la precisión de los prompts
  - Verifica y valida filtros dietéticos
  - Prepara el contexto para la generación con IA

### 5. **Frontend - Componente Principal**
📄 `frontend/src/components/App.jsx`
- **Función:** `getRecipe()`
- **Responsabilidad:** 
  - Captura la descripción del usuario y filtros
  - Envía petición HTTP al backend
  - Muestra la receta recibida en la interfaz
- **Líneas clave:** 65-96

### 6. **Frontend - Configuración API**
📄 `frontend/src/config/api.js`
- **Responsabilidad:** 
  - Define la URL base del backend
  - Configuración centralizada para las peticiones HTTP

### 7. **Variables de Entorno**
📄 `backend/.env` (archivo no versionado)
- **Variable requerida:** `OPENAI_API_KEY=tu_api_key_aqui`
- **Seguridad:** Este archivo NO debe subirse a Git
- **Ubicación:** Carpeta `backend/`

---

## 🔄 Flujo Completo de la Integración

### Fase 1: Autenticación

```
┌─────────────────┐
│   Frontend      │
│   (React)       │
│                 │
│ Usuario se      │
│ registra o      │
│ inicia sesión   │
└────────┬────────┘
         │
         │ POST /auth/register
         │ o POST /auth/login
         │ { username, password }
         ▼
┌─────────────────┐
│   Backend       │
│   (FastAPI)     │
│                 │
│ auth.py         │
│ Valida datos    │
└────────┬────────┘
         │
         │ Consulta/Inserta
         ▼
┌─────────────────┐
│  PostgreSQL     │
│                 │
│ Tabla Users     │
│ Almacena datos  │
│ del usuario     │
└────────┬────────┘
         │
         │ Usuario válido
         │ Genera JWT token
         ▼
┌─────────────────┐
│   Backend       │
│                 │
│ Crea token JWT  │
│ (válido 30 días)│
└────────┬────────┘
         │
         │ Token + User data
         ▼
┌─────────────────┐
│   Frontend      │
│                 │
│ Guarda token    │
│ en localStorage │
└─────────────────┘
```

### Fase 2: Generación de Recetas con IA

```
┌─────────────────┐
│   Frontend      │
│   (React)       │
│                 │
│ Usuario escribe │
│ ingredientes    │
│ y selecciona    │
│ filtros         │
└────────┬────────┘
         │
         │ POST /recipes/recommend
         │ Authorization: Bearer {token}
         │ { ingredients: [...] }
         ▼
┌─────────────────┐
│   Backend       │
│   (FastAPI)     │
│                 │
│ Valida token JWT│
│ recipes.py      │
│ Procesa input   │
└────────┬────────┘
         │
         │ Prepara contexto
         ▼
┌─────────────────┐
│ recipe_matcher  │
│                 │
│ Optimiza y      │
│ valida filtros  │
└────────┬────────┘
         │
         │ generate_recipe_with_ai()
         ▼
┌─────────────────┐
│  ai_service.py  │
│                 │
│ Construye       │
│ prompt profesional│
└────────┬────────┘
         │
         │ OpenAI API
         │ GPT-3.5-turbo
         │ Temperature: 0.8
         ▼
┌─────────────────┐
│   OpenAI API    │
│                 │
│ Genera receta   │
│ personalizada   │
│ en JSON         │
└────────┬────────┘
         │
         │ JSON response
         │ Validación
         ▼
┌─────────────────┐
│   Backend       │
│                 │
│ Valida y        │
│ formatea        │
└────────┬────────┘
         │
         │ RecipeResponse
         ▼
┌─────────────────┐
│   Frontend      │
│                 │
│ Muestra receta  │
│ generada por IA │
│ al usuario      │
└─────────────────┘
```

---

## 🔧 Configuración de la IA

La generación con IA está activa por defecto. El sistema funciona de la siguiente manera:

```python
@router.post("/recommend", response_model=RecipeResponse)
async def recommend_recipe(request: IngredientsRequest):
    # Procesa la descripción del usuario y filtros
    user_description = request.ingredients[0]
    filters = request.ingredients[1:]
    
    # Genera receta con IA
    from app.services.ai_service import generate_recipe_with_ai
    recipe_data = await generate_recipe_with_ai(request.ingredients)
    
    # Retorna la receta generada
    return RecipeResponse(
        name=recipe_data["name"],
        description=recipe_data["description"],
        ingredients=recipe_data["ingredients"],
        instructions=recipe_data["instructions"],
        cooking_time=recipe_data.get("cooking_time"),
        prep_time=recipe_data.get("prep_time"),
        difficulty=recipe_data.get("difficulty"),
        servings=recipe_data.get("servings"),
        calories=recipe_data.get("calories"),
        created_by_ai=True
    )
```

---

## 📊 Características de la Integración con IA

### Prompt Engineering
- **Sistema de roles:** La IA actúa como "chef profesional con años de experiencia"
- **Instrucciones detalladas:** El prompt incluye reglas específicas sobre:
  - Interpretación de ingredientes
  - Formato de instrucciones paso a paso
  - Técnicas culinarias
  - Tiempos y temperaturas
  - Pistas visuales para saber cuándo está listo

### Validación y Seguridad
- **Validación de JSON:** Verifica que la respuesta sea JSON válido
- **Campos requeridos:** Valida que existan name, description, ingredients, instructions
- **Manejo de errores:** Si falla, activa receta de respaldo automáticamente
- **Limpieza de respuesta:** Elimina markdown code blocks si la IA los incluye

### Configuración Flexible
- **Modo fallback:** Funciona sin API key (genera recetas básicas)
- **Variables de entorno:** Fácil configuración sin modificar código
- **Logging:** Registra todas las operaciones para debugging

---

## 💡 Puntos Clave para Explicar

1. **Generación en tiempo real** - Cada receta se genera única y personalizada con IA
2. **Modelo profesional** - Usa GPT-3.5-turbo optimizado para contenido culinario
3. **Seguridad** - API key en variables de entorno, nunca en código
4. **Respaldo automático** - Siempre hay una respuesta, incluso si falla la IA
5. **Prompt profesional** - Instrucciones detalladas para recetas de alta calidad
6. **Personalización completa** - Cada usuario recibe recetas adaptadas a sus ingredientes y preferencias

---

## 🔐 Seguridad

- ✅ API key almacenada en `.env` (no versionado)
- ✅ Validación de respuestas de la IA
- ✅ Manejo de errores robusto
- ✅ Logging para auditoría
- ⚠️ **Importante:** Nunca subir `.env` a Git

---

## 📝 Notas Técnicas

- **Modelo:** GPT-3.5-turbo (más rápido y económico que GPT-4)
- **Temperature:** 0.8 (balance entre creatividad y consistencia)
- **Max tokens:** 2500 (suficiente para recetas detalladas)
- **Formato respuesta:** JSON estructurado
- **Timeout:** Manejo de errores de conexión incluido

