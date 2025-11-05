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
        # Verificar que el cliente de OpenAI esté configurado
        if not client:
            logger.warning("OpenAI no configurado, usando receta de respaldo")
            return create_fallback_recipe(ingredients)
        
        ingredients_str = ", ".join(ingredients)
        
        prompt = f"""Eres un chef profesional experto con años de experiencia. El usuario tiene los siguientes ingredientes: {ingredients_str}

Tu tarea es crear una receta deliciosa, profesional y completamente detallada usando principalmente estos ingredientes. 
Puedes sugerir algunos ingredientes adicionales básicos comunes (sal, aceite, especias básicas) si son necesarios, 
pero el plato debe poder hacerse principalmente con los ingredientes proporcionados.

IMPORTANTE - INSTRUCCIONES MUY DETALLADAS:
Las instrucciones deben ser EXTREMADAMENTE detalladas y elaboradas. Cada paso debe explicar:
- QUÉ hacer exactamente
- CÓMO hacerlo (técnicas culinarias)
- CUÁNTO tiempo (si es relevante)
- A QUÉ temperatura o fuego
- CÓMO saber cuando está listo (pistas visuales, olores, texturas)
- Errores comunes a evitar
- Tips profesionales de chef

Cada paso debe ser suficientemente detallado para que una persona sin experiencia culinaria pueda seguir la receta perfectamente.

Responde SOLO con un JSON válido con la siguiente estructura exacta (sin texto adicional):
{{
    "name": "Nombre de la receta",
    "description": "Descripción breve y atractiva de la receta (2-3 líneas)",
    "ingredients": ["ingrediente1 con cantidad (ej: '2 huevos grandes', '1 cebolla mediana picada', '200g de panceta')", "ingrediente2", ...],
    "instructions": [
        "Paso 1: Muy detallado con técnicas, tiempos, temperaturas y pistas visuales",
        "Paso 2: Muy detallado con técnicas, tiempos, temperaturas y pistas visuales",
        "Paso 3: Muy detallado...",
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
- Las instrucciones deben ser PASO A PASO, CADA PASO MUY DETALLADO (mínimo 6-10 pasos detallados)
- En cada paso explica: técnica culinaria, temperatura/fuego, tiempo, cómo saber cuando está listo
- Incluye tips profesionales y advertencias sobre errores comunes
- Sé creativo pero profesional, haz que la receta suene deliciosa"""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un chef profesional con años de experiencia, especializado en crear recetas deliciosas, saludables y EXTREMADAMENTE detalladas. Tus instrucciones son tan precisas que cualquier persona, incluso sin experiencia culinaria, puede seguir la receta perfectamente. Cada paso incluye técnicas, temperaturas, tiempos, pistas visuales y tips profesionales. Siempre respondes SOLO con JSON válido, sin texto adicional."},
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
    return {
        "name": f"Plato con {', '.join(ingredients[:3])}",
        "description": f"Una receta simple y deliciosa preparada con {', '.join(ingredients)}. Perfecta para una comida rápida y satisfactoria.",
        "ingredients": ingredients + ["Sal al gusto", "Aceite de oliva", "Pimienta negra"],
        "instructions": [
            f"Preparación inicial: Lava y seca bien todos los ingredientes frescos ({', '.join(ingredients)}). Corta los ingredientes siguiendo las indicaciones de tamaño especificadas. TIP: Ten todos los ingredientes listos antes de empezar a cocinar (mise en place) para que el proceso sea más fluido.",
            "Calentar la sartén: Coloca una sartén o wok grande sobre fuego medio-alto y deja calentar durante 1-2 minutos. Vierte 2-3 cucharadas de aceite de oliva y espera a que el aceite esté caliente (deberías ver pequeñas ondas en el aceite, esto toma unos 30 segundos). IMPORTANTE: No pongas los ingredientes hasta que el aceite esté caliente, de lo contrario se empaparán en grasa.",
            f"Sofreír base aromática: Si tienes cebolla o ajo, añádelos primero al aceite caliente y revuelve constantemente durante 2-3 minutos hasta que estén translúcidos y fragantes. La cebolla debe estar suave pero no dorada todavía. TIP: Si se queman las cebollas, el sabor amargo arruinará el plato.",
            f"Cocinar ingredientes principales: Agrega los ingredientes principales ({', '.join(ingredients[:3])}) en orden de cocción, empezando por los que requieren más tiempo. Revuelve o agita la sartén constantemente para que se cocinen de manera uniforme. COCCIÓN: Mantén el fuego entre medio y medio-alto, esto toma aproximadamente 8-12 minutos dependiendo de los ingredientes.",
            "Desarrollo de sabores: Una vez que los ingredientes principales estén cocidos (deben estar tiernos pero no blandos), baja el fuego a medio y deja cocinar otros 5-7 minutos para que los sabores se integren. TIP: Si sientes que se está secando demasiado, añade 1-2 cucharadas de agua o caldo.",
            "Finalización y sazonado: Retira del fuego y sazona con sal y pimienta negra recién molida al gusto. Prueba y ajusta los condimentos. TIP PROFESIONAL: Sazona gradualmente, prueba cada vez. Es más fácil agregar sal que quitarla.",
            "Emplatado y presentación: Sirve inmediatamente mientras está caliente en platos precalentados si es posible. Decora con hierbas frescas si las tienes. DISFRUTA: Esta receta es mejor recién hecha, cuando todos los sabores están en su punto máximo."
        ],
        "cooking_time": "20 minutos",
        "prep_time": "10 minutos",
        "difficulty": "Fácil",
        "servings": "2-3 porciones",
        "calories": "Aproximadamente 400-500 kcal por porción"
    }

