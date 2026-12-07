from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
import logging

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.models import Recipe, User
from app.schemas.recipe import IngredientsRequest, RecipeResponse
from app.services.recipe_matcher import check_preloaded_recipes
from app.services.ai_service import generate_recipe_with_ai
from app.utils.helpers import recipe_to_response

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/recipes", tags=["recipes"])

@router.post("/recommend", response_model=RecipeResponse)
async def recommend_recipe(request: IngredientsRequest, current_user: User = Depends(get_current_user)):
    """
    Busca una receta predefinida que mejor coincida con la descripción del usuario.
    Si no encuentra una receta pre-cargada, genera una nueva con IA.
    """
    try:
        if not request.ingredients or len(request.ingredients) == 0:
            raise HTTPException(status_code=400, detail="Debes proporcionar al menos un ingrediente")
        
        # Separar la descripción del usuario de los filtros
        user_description = request.ingredients[0] if request.ingredients else ""
        filters = request.ingredients[1:] if len(request.ingredients) > 1 else []
        
        logger.info(f"Buscando receta para: '{user_description}' con filtros: {filters}")
        
        # PRIMERO: Buscar solo recetas pre-cargadas
        recipe_data = check_preloaded_recipes(user_description, filters)
        
        # Si no se encontró una receta pre-cargada, generar con IA
        if not recipe_data:
            logger.info("No se encontró receta pre-cargada, generando con IA...")
            recipe_data = await generate_recipe_with_ai(request.ingredients)
            created_by_ai = True
        else:
            # Si se encontró una receta pre-cargada, no es generada por IA
            created_by_ai = False
        
        # Preparar respuesta (sin guardar en BD, solo mostrar)
        response = RecipeResponse(
            id=None,
            name=recipe_data["name"],
            description=recipe_data["description"],
            ingredients=recipe_data["ingredients"],
            instructions=recipe_data["instructions"],
            cooking_time=recipe_data.get("cooking_time"),
            prep_time=recipe_data.get("prep_time"),
            difficulty=recipe_data.get("difficulty"),
            servings=recipe_data.get("servings"),
            calories=recipe_data.get("calories"),
            created_by_ai=created_by_ai
        )
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generando receta: {str(e)}")
        raise HTTPException(status_code=500, detail="No se pudo generar la receta. Intentá de nuevo.")

@router.get("", response_model=List[RecipeResponse])
async def get_recipes(db: Session = Depends(get_db)):
    """
    Obtiene todas las recetas guardadas en la base de datos
    """
    recipes = db.query(Recipe).all()
    return [recipe_to_response(recipe) for recipe in recipes]

@router.get("/{recipe_id}", response_model=RecipeResponse)
async def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    """
    Obtiene una receta específica por ID
    """
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Receta no encontrada")
    
    return recipe_to_response(recipe)

