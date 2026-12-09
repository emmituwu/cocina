"""
Genera recetas con la API de OpenAI.

La respuesta se pide con Structured Outputs (un JSON Schema estricto), así que
siempre llega con los campos que espera la app. Si la IA no está configurada o
falla, se lanza AIUnavailable y la API responde un error claro en lugar de
inventar una receta genérica.
"""
import json
import logging

from openai import AsyncOpenAI

from app.core.config import OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=OPENAI_API_KEY, timeout=45, max_retries=1) if OPENAI_API_KEY else None
if not client:
    logger.warning("Falta OPENAI_API_KEY: solo van a andar las recetas precargadas.")


class AIUnavailable(Exception):
    """La IA no está configurada o no pudo generar la receta."""


TEXT = {"type": "string"}
LIST = {"type": "array", "items": TEXT}

RECIPE_SCHEMA = {
    "type": "object",
    "properties": {
        "name": TEXT,
        "description": TEXT,
        "ingredients": LIST,
        "instructions": LIST,
        "cooking_time": TEXT,
        "prep_time": TEXT,
        "difficulty": {"type": "string", "enum": ["Fácil", "Media", "Difícil"]},
        "servings": TEXT,
        "calories": TEXT,
    },
    "required": [
        "name", "description", "ingredients", "instructions",
        "cooking_time", "prep_time", "difficulty", "servings", "calories",
    ],
    "additionalProperties": False,
}

SYSTEM_PROMPT = """Sos un chef que escribe recetas caseras claras, en español.
Recibís lo que la persona tiene ganas de comer (o los ingredientes que tiene) y,
a veces, filtros como "Vegetariano" o "30 Minutos". Los filtros son obligatorios.

Reglas:
- Usá los ingredientes que nombra la persona como base. Podés sumar básicos de alacena (sal, aceite, especias).
- Palabras como "rápido", "fácil" o "algo rico" describen la receta: no son ingredientes.
- Cada ingrediente lleva cantidad: "2 huevos", "200 g de arroz", "1 cebolla picada".
- Entre 5 y 9 pasos. Cada paso dice qué hacer, a qué fuego y cómo darse cuenta de que está listo.
- Los tiempos van como "15 minutos"; las porciones como "2 porciones"; las calorías como "450 kcal por porción".
- Si el pedido no tiene nada que ver con comida, igual proponé una receta simple relacionada."""

REMIX_HINT = "Ya le mostraste una receta para este pedido. Ahora proponé otra distinta (otro plato o técnica)."


async def generate_recipe_with_ai(description: str, filters: list[str], remix: bool = False) -> dict:
    if not client:
        raise AIUnavailable("La IA no está configurada.")

    pedido = f"Pedido: {description}"
    if filters:
        pedido += f"\nFiltros: {', '.join(filters)}"
    if remix:
        pedido += f"\n{REMIX_HINT}"

    try:
        response = await client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": pedido},
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {"name": "receta", "strict": True, "schema": RECIPE_SCHEMA},
            },
            temperature=0.9 if remix else 0.7,
        )
        message = response.choices[0].message
        if getattr(message, "refusal", None):
            raise AIUnavailable("La IA no quiso generar esta receta.")
        recipe = json.loads(message.content)
    except AIUnavailable:
        raise
    except Exception as e:
        logger.error("Error generando receta con IA (%s): %s", type(e).__name__, e)
        raise AIUnavailable("La IA no respondió.") from e

    if not recipe["ingredients"] or not recipe["instructions"]:
        raise AIUnavailable("La IA devolvió una receta incompleta.")

    logger.info("Receta generada con IA: %s", recipe["name"])
    return recipe
