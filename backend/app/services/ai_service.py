import json
from openai import OpenAI
import logging
from app.core.config import OPENAI_API_KEY

logger = logging.getLogger(__name__)

# Inicializar cliente de OpenAI
api_key = OPENAI_API_KEY
if not api_key:
    logger.warning("OPENAI_API_KEY no encontrada en variables de entorno. Las recetas usarán el modo fallback.")
    client = None
else:
    client = OpenAI(api_key=api_key)

async def generate_recipe_with_ai(ingredients: list) -> dict:
    """
    Genera una receta usando IA basada en los ingredientes proporcionados
    """
    try:
        # verificar que el cliente de OpenAI este configurado
        if not client:
            logger.warning("OpenAI no configurado, usando receta de respaldo")
            return create_fallback_recipe(ingredients)
        
        # Separar la descripción del usuario de los filtros
        user_description = ingredients[0] if ingredients else ""
        filters = ingredients[1:] if len(ingredients) > 1 else []
        
        # crear contexto para el prompt
        context_parts = []
        if user_description:
            context_parts.append(f"Descripción del usuario: {user_description}")
        if filters:
            context_parts.append(f"Filtros/preferencias: {', '.join(filters)}")
        
        context = ". ".join(context_parts)
        
        prompt = f"""Eres un chef profesional experto. El usuario quiere una receta con las siguientes especificaciones: {context}

Tu tarea es crear una receta deliciosa, profesional y detallada basada en la descripción del usuario.

IMPORTANTE - INTERPRETACIÓN DE LA DESCRIPCIÓN:
- Analiza la descripción completa del usuario para entender el contexto
- Si menciona un tipo de comida (ej: "desayuno rápido", "curry vegetariano"), crea una receta apropiada para ese tipo
- Extrae SOLO los ingredientes reales mencionados (NO trates adjetivos como "rápido", "fácil", "caliente" como ingredientes)
- Si el usuario menciona un método de cocción o tipo de cocina, incorpóralo en la receta
- Los filtros indican preferencias dietéticas o de cocción que debes respetar

INSTRUCCIONES PARA LAS RECETAS:
Las instrucciones deben ser claras y detalladas. Cada paso debe explicar:
- QUÉ hacer exactamente
- CÓMO hacerlo (técnicas culinarias)
- CUÁNTO tiempo (si es relevante)
- A QUÉ temperatura o fuego
- CÓMO saber cuando está listo (pistas visuales, olores, texturas)


Responde SOLO con un JSON válido con la siguiente estructura exacta (sin texto adicional):
{{
    "name": "Nombre de la receta",
    "description": "Descripción breve y atractiva de la receta (2-3 líneas)",
    "ingredients": ["ingrediente1 con cantidad (ej: '2 huevos grandes', '1 cebolla mediana picada', '200g de panceta')", "ingrediente2", ...],
    "instructions": [
        "Paso 1: Detallado con técnicas, tiempos, temperaturas y pistas visuales",
        "Paso 2: Detallado con técnicas, tiempos, temperaturas y pistas visuales",
        "Paso 3: Detallado...",
        ...
    ],
    "cooking_time": "Tiempo total de cocción (ej: '25 minutos' o '45 minutos')",
    "prep_time": "Tiempo de preparación previa (ej: '15 minutos')",
    "difficulty": "Fácil/Medio/Difícil",
    "servings": "Para cuántas personas (ej: '2 personas', '4 porciones', '3-4 raciones')",
    "calories": "Calorías aproximadas por porción (ej: '350 kcal por porción' o '450-500 calorías')"
}}

REGLAS CRÍTICAS:
- Responde SOLO con el JSON, sin explicaciones adicionales ni texto fuera del JSON
- Los ingredientes deben incluir CANTIDADES específicas y preparación si aplica (ej: "2 huevos grandes", "1 cebolla mediana picada en cubos pequeños", "200g de panceta cortada en tiras")
- Las instrucciones deben ser PASO A PASO y detalladas (mínimo 6-8 pasos)
- NO incluyas ingredientes que no tengan sentido (como "rápido" o "fácil" como ingredientes)
- Solo usa TIP/IMPORTANTE/CUIDADO cuando sea realmente necesario, no en cada paso
- Sé creativo pero profesional, haz que la receta suene deliciosa"""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un chef profesional con años de experiencia. Creas recetas deliciosas, saludables y detalladas que cualquier persona puede seguir. Analizas cuidadosamente las descripciones del usuario para entender el contexto y crear recetas coherentes. Solo usas TIP, IMPORTANTE o CUIDADO cuando realmente sea necesario y útil. Extraes solo ingredientes reales, no tratas adjetivos como ingredientes. Siempre respondes SOLO con JSON válido, sin texto adicional."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=2500
        )
        
        # Extraer y parsear la respuesta JSON
        content = response.choices[0].message.content.strip()
        
        # Limpiar el contenido si tiene markdown code blocks
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        recipe_data = json.loads(content)
        
        # Validar que tenga los campos necesarios
        required_fields = ["name", "description", "ingredients", "instructions"]
        for field in required_fields:
            if field not in recipe_data:
                logger.warning(f"Campo requerido '{field}' no encontrado, usando valores por defecto")
        
        # Asegurar que los campos opcionales tengan valores por defecto
        recipe_data.setdefault("cooking_time", "No especificado")
        recipe_data.setdefault("prep_time", "No especificado")
        recipe_data.setdefault("difficulty", "No especificado")
        recipe_data.setdefault("servings", "No especificado")
        recipe_data.setdefault("calories", "No especificado")
        
        logger.info(f"Receta generada exitosamente: {recipe_data['name']}")
        return recipe_data
        
    except json.JSONDecodeError as e:
        logger.error(f"Error parseando JSON de la IA: {str(e)}")
        if 'content' in locals():
            logger.error(f"Contenido recibido: {content[:500]}...")  # Limitar a 500 caracteres
        # Fallback: crear una receta simple
        return create_fallback_recipe(ingredients)
    except Exception as e:
        logger.error(f"Error generando receta con IA: {str(e)}")
        logger.error(f"Tipo de error: {type(e).__name__}")
        # Fallback: crear una receta simple
        return create_fallback_recipe(ingredients)

def create_fallback_recipe(ingredients: list) -> dict:
    """
    Crea una receta básica como respaldo si la IA falla
    """
    # Extraer descripción del usuario y filtros
    user_description = ingredients[0] if ingredients else "ingredientes disponibles"
    filters = ingredients[1:] if len(ingredients) > 1 else []
    
    # Crear nombre de la receta
    if len(user_description) < 50:
        recipe_name = f"Receta con {user_description[:40]}"
    else:
        recipe_name = "Receta personalizada"
    
    return {
        "name": recipe_name,
        "description": f"Una receta simple y deliciosa basada en {user_description}. Perfecta para una comida rápida y satisfactoria.",
        "ingredients": ["Ingredientes según disponibilidad", "Sal al gusto", "Aceite de oliva", "Pimienta negra"] + filters,
        "instructions": [
            "Preparación inicial: Lava y seca bien todos los ingredientes frescos. Corta los ingredientes siguiendo las indicaciones de tamaño especificadas. Ten todos los ingredientes listos antes de empezar a cocinar para que el proceso sea más fluido.",
            "Calentar la sartén: Coloca una sartén o wok grande sobre fuego medio-alto y deja calentar durante 1-2 minutos. Vierte 2-3 cucharadas de aceite de oliva y espera a que el aceite esté caliente (deberías ver pequeñas ondas en el aceite, esto toma unos 30 segundos). No agregues los ingredientes hasta que el aceite esté caliente, de lo contrario se empaparán en grasa.",
            "Sofreír base aromática: Si tienes cebolla o ajo, añádelos primero al aceite caliente y revuelve constantemente durante 2-3 minutos hasta que estén translúcidos y fragantes. La cebolla debe estar suave pero no dorada todavía.",
            "Cocinar ingredientes principales: Agrega los ingredientes principales en orden de cocción, empezando por los que requieren más tiempo. Revuelve o agita la sartén constantemente para que se cocinen de manera uniforme. Mantén el fuego entre medio y medio-alto, esto toma aproximadamente 8-12 minutos dependiendo de los ingredientes.",
            "Desarrollo de sabores: Una vez que los ingredientes principales estén cocidos (deben estar tiernos pero no blandos), baja el fuego a medio y deja cocinar otros 5-7 minutos para que los sabores se integren. Si sientes que se está secando demasiado, añade 1-2 cucharadas de agua o caldo.",
            "Finalización y sazonado: Retira del fuego y sazona con sal y pimienta negra recién molida al gusto. Prueba y ajusta los condimentos gradualmente, es más fácil agregar sal que quitarla.",
            "Emplatado y presentación: Sirve inmediatamente mientras está caliente en platos precalentados si es posible. Decora con hierbas frescas si las tienes. Esta receta es mejor recién hecha, cuando todos los sabores están en su punto máximo."
        ],
        "cooking_time": "20 minutos",
        "prep_time": "10 minutos",
        "difficulty": "Fácil",
        "servings": "2-3 porciones",
        "calories": "Aproximadamente 400-500 kcal por porción"
    }




