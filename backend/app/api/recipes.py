from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
import logging

from app.core.database import SessionLocal, get_db
from app.models.models import Recipe
from app.schemas.recipe import IngredientsRequest, RecipeResponse
from app.services.ai_service import generate_recipe_with_ai
from app.utils.helpers import recipe_to_response

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/recipes", tags=["recipes"])

@router.post("/recommend", response_model=RecipeResponse)
async def recommend_recipe(request: IngredientsRequest):
    """
    Genera una receta recomendada basada en los ingredientes proporcionados usando IA
    """
    try:
        if not request.ingredients or len(request.ingredients) == 0:
            raise HTTPException(status_code=400, detail="Debes proporcionar al menos un ingrediente")
        
        logger.info(f"Generando receta para ingredientes: {request.ingredients}")
        
        # Generar receta con IA
        recipe_data = await generate_recipe_with_ai(request.ingredients)
        
        # Intentar guardar en base de datos (opcional - si falla, continuamos)
        recipe_id = None
        try:
            db = SessionLocal()
            try:
                db_recipe = Recipe(
                    name=recipe_data["name"],
                    description=recipe_data["description"],
                    ingredients=",".join(recipe_data["ingredients"]),
                    instructions="|".join(recipe_data["instructions"]),
                    cooking_time=recipe_data.get("cooking_time", ""),
                    prep_time=recipe_data.get("prep_time", ""),
                    difficulty=recipe_data.get("difficulty", ""),
                    servings=recipe_data.get("servings", ""),
                    calories=recipe_data.get("calories", ""),
                    created_by_ai=True
                )
                db.add(db_recipe)
                db.commit()
                db.refresh(db_recipe)
                recipe_id = db_recipe.id
            finally:
                db.close()
        except Exception as db_error:
            logger.warning(f"No se pudo guardar en base de datos: {db_error}. Continuando sin guardar.")
        
        # Preparar respuesta
        response = RecipeResponse(
            id=recipe_id,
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
        return response
            
    except Exception as e:
        logger.error(f"Error generando receta: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error al generar receta: {str(e)}")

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

