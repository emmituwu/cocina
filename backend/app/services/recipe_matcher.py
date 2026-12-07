import json
import os
from typing import Dict, List, Optional
import logging
import re

logger = logging.getLogger(__name__)

# Ruta al archivo de recetas
RECIPES_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "recipes.json")

def normalize_text(text: str) -> str:
    """
    Normaliza el texto para comparación: elimina espacios extra, convierte a minúsculas,
    elimina acentos y caracteres especiales
    """
    text = text.lower().strip()
    # Eliminar espacios múltiples
    text = re.sub(r'\s+', ' ', text)
    # Eliminar acentos básicos
    replacements = {
        'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
        'ñ': 'n'
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

def get_preloaded_recipes() -> Dict[str, Dict]:
    """
    Devuelve un diccionario de recetas pre-cargadas con sus claves de búsqueda
    """
    return {
        # Receta 1: Desayuno rápido con huevos
        "desayuno rapido con huevos": {
            "name": "Huevos Revueltos Esponjosos con Tostadas",
            "description": "Un desayuno rápido y nutritivo con huevos esponjosos y tostadas crujientes.",
            "ingredients": [
                "2 huevos",
                "1 chorrito de leche (opcional)",
                "1 cda de manteca o aceite",
                "Sal y pimienta",
                "1 o 2 tostadas"
            ],
            "instructions": [
                "Rompé los huevos en un bowl. Agregá sal, pimienta y un chorrito de leche si querés una textura más cremosa.",
                "Batí con un tenedor durante unos segundos hasta que quede una mezcla uniforme y ligeramente aireada.",
                "Calentá una sartén pequeña a fuego bajo y agregá la manteca o aceite. Dejá que se derrita sin que llegue a dorarse.",
                "Verté la mezcla de huevos en la sartén y esperá unos segundos hasta que empiece a cuajar en los bordes.",
                "Con una espátula, empujá suavemente los huevos desde los bordes hacia el centro, formando pliegues.",
                "Continuá cocinando a fuego bajo hasta que esté firme pero todavía brillante y suave.",
                "Serví inmediatamente encima de tostadas para conservar la textura esponjosa."
            ],
            "cooking_time": "7 minutos",
            "prep_time": None,
            "difficulty": "Fácil",
            "servings": "1",
            "calories": "280 kcal",
            "keywords": ["desayuno", "huevos", "rapido", "tostadas"]
        },
        
        # Receta 2: Pasta con pollo y morrones
        "pollo, 2 morrones, 5 cebollas de verdeo, 5 huevos, pasta": {
            "name": "Pasta con Pollo, Morrones y Huevos Cremosos",
            "description": "Una pasta deliciosa con pollo, morrones y una salsa cremosa de huevos.",
            "ingredients": [
                "250 g de pasta",
                "1 pechuga de pollo en cubitos",
                "2 morrones en tiras",
                "5 cebollas de verdeo picadas (separar parte blanca y verde)",
                "5 huevos",
                "Sal, pimienta, ajo en polvo",
                "Aceite"
            ],
            "instructions": [
                "Herví la pasta en agua con sal siguiendo el tiempo indicado en el paquete. Escurrí y reservá.",
                "Calentá una sartén amplia con un chorro de aceite y agregá el pollo cortado. Condimentá con sal, pimienta y ajo en polvo. Dorá hasta que esté cocido.",
                "Sumá los morrones y la parte blanca del verdeo. Cociná 6–8 minutos para que se ablanden y tomen sabor.",
                "Batí los huevos en un bowl.",
                "Bajá el fuego de la sartén. Agregá la pasta ya cocida y mezclá bien.",
                "Verté los huevos sobre la preparación y revolvé suavemente, permitiendo que se cocinen despacio y formen una salsa cremosa que recubra la pasta.",
                "Retirá del fuego y agregá la parte verde del verdeo. Mezclá y serví caliente."
            ],
            "cooking_time": "25 minutos",
            "prep_time": None,
            "difficulty": "Media",
            "servings": "3",
            "calories": "520 kcal por porción",
            "keywords": ["pasta", "pollo", "morrones", "huevos", "verdeo"]
        },
        
        # Receta 3: Postre con crema batida (requiere filtro "Postre")
        "crema batida, banana, frutilla, mango, gelatina en polvo": {
            "name": "Copa Frutada con Crema y Gelatina",
            "description": "Un postre refrescante con frutas frescas, crema batida y gelatina.",
            "ingredients": [
                "1 banana en rodajas",
                "6 frutillas en cubitos",
                "½ mango en cubitos",
                "1 taza de crema batida",
                "1 sobre de gelatina sin sabor",
                "4 cdas de agua"
            ],
            "instructions": [
                "Cortá todas las frutas en trozos pequeños y reservá.",
                "Mezclá la gelatina con el agua en un recipiente pequeño y dejá hidratar 5 minutos.",
                "Calentala 8–12 segundos en microondas hasta que quede líquida (sin hervir).",
                "En un bowl grande, colocá la crema batida y agregá la gelatina en forma de hilo mientras mezclás suavemente para integrar.",
                "Sumá las frutas y mezclá con movimientos envolventes para no romperlas.",
                "Distribuí la mezcla en vasos o copas.",
                "Llevá a la heladera por al menos 1 hora antes de servir."
            ],
            "cooking_time": "15 minutos + 1 hora de frío",
            "prep_time": None,
            "difficulty": "Fácil",
            "servings": "4",
            "calories": "210 kcal por porción",
            "keywords": ["postre", "crema", "frutas", "gelatina", "banana", "frutilla", "mango"],
            "required_filter": "Postre"
        },
        
        # Receta 4: Ensalada baja en calorías (requiere filtro "Bajo en Calorías")
        "arroz, fideos, pollo, 4 papas, 1 lechuga manteca, zanahoria": {
            "name": "Ensalada Tibia de Pollo con Arroz y Verduras (Baja en Calorías)",
            "description": "Una ensalada nutritiva y baja en calorías con pollo, arroz y verduras frescas.",
            "ingredients": [
                "1 taza de arroz cocido",
                "1 pechuga de pollo",
                "4 papas chicas",
                "1 lechuga manteca",
                "1 zanahoria rallada",
                "Sal, pimienta y jugo de limón"
            ],
            "instructions": [
                "Pelá y cortá las papas en cubos pequeños. Hervilas con agua y sal hasta que estén tiernas. Escurrí y reservá.",
                "Cociná el pollo a la plancha con sal y pimienta hasta dorar. Cortalo en cubitos.",
                "En un bowl grande, colocá el arroz ya cocido, las papas y el pollo.",
                "Agregá la zanahoria rallada.",
                "Cortá la lechuga con las manos para que no se oxide y sumala justo antes de servir.",
                "Aliñá con jugo de limón, una pizca de sal y mezclá suavemente."
            ],
            "cooking_time": "30 minutos",
            "prep_time": None,
            "difficulty": "Fácil",
            "servings": "3",
            "calories": "350 kcal por porción",
            "keywords": ["ensalada", "pollo", "arroz", "verduras", "bajo en calorias"],
            "required_filter": "Bajo en Calorías"
        },
        
        # Receta 5: Postre proteico
        "haceme un postre proteico facil de hacer": {
            "name": "Yogur Proteico con Cacao y Avena",
            "description": "Un postre proteico rápido y fácil de preparar, perfecto para después del entrenamiento.",
            "ingredients": [
                "1 pote de yogur griego o alto en proteína",
                "1 cda de cacao sin azúcar",
                "2 cdas de avena instantánea",
                "Endulzante opcional"
            ],
            "instructions": [
                "Colocá el yogur en un bowl o vaso.",
                "Agregá el cacao y mezclá hasta obtener un color parejo.",
                "Añadí la avena y mezclá otra vez.",
                "Probá y, si necesitás, agregá endulzante a gusto.",
                "Consumí bien frío."
            ],
            "cooking_time": "3 minutos",
            "prep_time": None,
            "difficulty": "Muy fácil",
            "servings": "1",
            "calories": "230 kcal",
            "keywords": ["postre", "proteico", "yogur", "cacao", "avena", "facil"]
        }
    }

def check_preloaded_recipes(user_input: str, filters: List[str] = None) -> Optional[Dict]:
    """
    Verifica si el input del usuario coincide con alguna receta pre-cargada
    
    Args:
        user_input: Texto que escribió el usuario
        filters: Lista de filtros seleccionados (opcional)
    
    Returns:
        La receta pre-cargada si hay coincidencia, None en caso contrario
    """
    preloaded = get_preloaded_recipes()
    user_input_normalized = normalize_text(user_input)
    filters_lower = [f.lower() for f in (filters or [])]
    
    # CASO 1: "desayuno rapido con huevos" o variaciones
    if "desayuno" in user_input_normalized and "huevo" in user_input_normalized:
        if "rapido" in user_input_normalized or "rapida" in user_input_normalized:
            recipe = preloaded["desayuno rapido con huevos"]
            recipe_copy = {k: v for k, v in recipe.items() if k != "required_filter"}
            logger.info(f"Receta pre-cargada encontrada: {recipe['name']}")
            return recipe_copy
    
    # CASO 2: Pasta con pollo, morrones, verdeo, huevos
    # Verificar que tenga los ingredientes principales: pollo, morrones/morron, verdeo, huevos, pasta
    has_pollo = "pollo" in user_input_normalized
    has_morron = "morron" in user_input_normalized
    has_verdeo = "verdeo" in user_input_normalized or "cebolla de verdeo" in user_input_normalized
    has_huevo = "huevo" in user_input_normalized
    has_pasta = "pasta" in user_input_normalized
    
    if has_pollo and has_morron and has_verdeo and has_huevo and has_pasta:
        recipe = preloaded["pollo, 2 morrones, 5 cebollas de verdeo, 5 huevos, pasta"]
        recipe_copy = {k: v for k, v in recipe.items() if k != "required_filter"}
        logger.info(f"Receta pre-cargada encontrada: {recipe['name']}")
        return recipe_copy
    
    # CASO 3: Postre con crema batida, frutas y gelatina (requiere filtro "Postre")
    has_crema_batida = "crema batida" in user_input_normalized or "crema" in user_input_normalized
    has_gelatina = "gelatina" in user_input_normalized
    has_frutas = any(fruta in user_input_normalized for fruta in ["banana", "frutilla", "mango", "fresa", "strawberry"])
    
    if has_crema_batida and has_gelatina and has_frutas:
        if "postre" in filters_lower:
            recipe = preloaded["crema batida, banana, frutilla, mango, gelatina en polvo"]
            recipe_copy = {k: v for k, v in recipe.items() if k != "required_filter"}
            logger.info(f"Receta pre-cargada encontrada: {recipe['name']}")
            return recipe_copy
    
    # CASO 4: Ensalada con arroz/fideos, pollo, papas (requiere filtro "Bajo en Calorías")
    has_arroz_fideos = "arroz" in user_input_normalized or "fideo" in user_input_normalized
    has_pollo_ensalada = "pollo" in user_input_normalized
    has_papas = "papa" in user_input_normalized or "patata" in user_input_normalized
    has_lechuga = "lechuga" in user_input_normalized
    has_zanahoria = "zanahoria" in user_input_normalized
    
    if (has_arroz_fideos or has_pollo_ensalada) and has_papas:
        # Verificar si tiene el filtro "Bajo en Calorías"
        if any("bajo" in f and "caloria" in f for f in filters_lower):
            recipe = preloaded["arroz, fideos, pollo, 4 papas, 1 lechuga manteca, zanahoria"]
            recipe_copy = {k: v for k, v in recipe.items() if k != "required_filter"}
            logger.info(f"Receta pre-cargada encontrada: {recipe['name']}")
            return recipe_copy
    
    # CASO 5: Postre proteico
    has_postre = "postre" in user_input_normalized
    has_proteico = "proteico" in user_input_normalized or "proteina" in user_input_normalized
    
    if has_postre and has_proteico:
        recipe = preloaded["haceme un postre proteico facil de hacer"]
        recipe_copy = {k: v for k, v in recipe.items() if k != "required_filter"}
        logger.info(f"Receta pre-cargada encontrada: {recipe['name']}")
        return recipe_copy
    
    # Búsqueda por coincidencia exacta o muy similar en las claves
    for key, recipe in preloaded.items():
        key_normalized = normalize_text(key)
        
        # Para recetas con filtros requeridos, verificar que el filtro esté presente
        required_filter = recipe.get("required_filter")
        if required_filter:
            if required_filter.lower() not in filters_lower:
                continue
        
        # Verificar si el input contiene la clave completa o es muy similar
        if key_normalized in user_input_normalized:
            recipe_copy = {k: v for k, v in recipe.items() if k != "required_filter"}
            logger.info(f"Receta pre-cargada encontrada (coincidencia exacta): {recipe['name']}")
            return recipe_copy
    
    return None

def load_recipes() -> List[Dict]:
    """
    Carga las recetas desde el archivo JSON
    """
    try:
        with open(RECIPES_FILE, 'r', encoding='utf-8') as f:
            recipes = json.load(f)
            logger.info(f"Recetas cargadas: {len(recipes)}")
            return recipes
    except FileNotFoundError:
        logger.error(f"Archivo de recetas no encontrado: {RECIPES_FILE}")
        return []
    except json.JSONDecodeError as e:
        logger.error(f"Error al parsear JSON de recetas: {str(e)}")
        return []

def find_best_match(user_input: str, filters: List[str] = None) -> Optional[Dict]:
    """
    Encuentra la receta que mejor coincida con el input del usuario
    
    Args:
        user_input: Texto que escribió el usuario
        filters: Lista de filtros seleccionados (opcional)
    
    Returns:
        La receta que mejor coincida o None si no hay coincidencias
    """
    # PRIMERO: Verificar si hay una receta pre-cargada que coincida
    preloaded_recipe = check_preloaded_recipes(user_input, filters)
    if preloaded_recipe:
        return preloaded_recipe
    
    # SEGUNDO: Si no hay receta pre-cargada, buscar en el archivo JSON
    recipes = load_recipes()
    if not recipes:
        logger.warning("No hay recetas disponibles")
        return None
    
    user_input_lower = user_input.lower()
    
    # Si hay filtros, combinarlos con el input del usuario
    search_text = user_input_lower
    if filters:
        search_text += " " + " ".join([f.lower() for f in filters])
    
    best_match = None
    best_score = 0
    
    for recipe in recipes:
        score = 0
        
        # Buscar coincidencias en keywords
        keywords = [kw.lower() for kw in recipe.get("keywords", [])]
        for keyword in keywords:
            if keyword in search_text:
                score += 3  # Coincidencia en keyword vale más
        
        # Buscar coincidencias en el nombre de la receta
        name_lower = recipe.get("name", "").lower()
        if name_lower in search_text or any(word in name_lower for word in search_text.split() if len(word) > 3):
            score += 2
        
        # Buscar coincidencias en ingredientes
        ingredients_text = " ".join([ing.lower() for ing in recipe.get("ingredients", [])])
        for word in search_text.split():
            if len(word) > 3 and word in ingredients_text:
                score += 1
        
        # Buscar coincidencias en la descripción
        description_lower = recipe.get("description", "").lower()
        for word in search_text.split():
            if len(word) > 3 and word in description_lower:
                score += 1
        
        # Si hay coincidencias, actualizar el mejor match
        if score > best_score:
            best_score = score
            best_match = recipe
    
    # Si no hay coincidencias, devolver la primera receta por defecto
    if best_score == 0 and recipes:
        logger.info("No se encontraron coincidencias, devolviendo primera receta")
        return recipes[0]
    
    if best_match:
        logger.info(f"Receta seleccionada: {best_match.get('name')} (score: {best_score})")
    
    return best_match

def get_recipe_by_keywords(user_input: str, filters: List[str] = None) -> Optional[Dict]:
    """
    Alias para find_best_match para mantener compatibilidad
    """
    return find_best_match(user_input, filters)


