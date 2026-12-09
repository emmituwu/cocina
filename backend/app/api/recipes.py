from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List
import logging

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.models import Recipe, User
from app.schemas.recipe import IngredientsRequest, RecipeResponse, RecipeSave
from app.services.recipe_matcher import check_preloaded_recipes
from app.services.ai_service import AIUnavailable, generate_recipe_with_ai
from app.utils.helpers import dump_list, recipe_to_response

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/recipes", tags=["recipes"])

MAX_SAVED = 200


@router.post("/recommend", response_model=RecipeResponse)
async def recommend_recipe(request: IngredientsRequest, current_user: User = Depends(get_current_user)):
    """
    Busca una receta precargada que coincida con el pedido. Si no hay, la genera con IA.
    Con remix=True salta las precargadas y le pide a la IA otra receta distinta.
    """
    description, filters = request.ingredients[0], request.ingredients[1:]
    logger.info("Pedido de receta: '%s' con filtros %s (remix=%s)", description, filters, request.remix)

    recipe_data = None if request.remix else check_preloaded_recipes(description, filters)
    created_by_ai = recipe_data is None

    if recipe_data is None:
        try:
            recipe_data = await generate_recipe_with_ai(description, filters, remix=request.remix)
        except AIUnavailable:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="La IA no está disponible en este momento. Probá de nuevo en un rato.",
            )

    return RecipeResponse(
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
        created_by_ai=created_by_ai,
    )


@router.post("", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
async def save_recipe(
    recipe: RecipeSave,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Guarda una receta en "Mis recetas" de la persona que inició sesión."""
    if db.query(Recipe).filter(Recipe.user_id == current_user.id).count() >= MAX_SAVED:
        raise HTTPException(status_code=400, detail=f"Podés guardar hasta {MAX_SAVED} recetas. Borrá alguna para sumar otra.")

    row = Recipe(
        name=recipe.name,
        description=recipe.description,
        ingredients=dump_list(recipe.ingredients),
        instructions=dump_list(recipe.instructions),
        cooking_time=recipe.cooking_time,
        prep_time=recipe.prep_time,
        difficulty=recipe.difficulty,
        servings=recipe.servings,
        calories=recipe.calories,
        created_by_ai=recipe.created_by_ai,
        user_id=current_user.id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return recipe_to_response(row)


@router.get("", response_model=List[RecipeResponse])
async def get_my_recipes(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Las recetas guardadas por la persona que inició sesión, de la más nueva a la más vieja."""
    rows = (
        db.query(Recipe)
        .filter(Recipe.user_id == current_user.id)
        .order_by(Recipe.created_at.desc(), Recipe.id.desc())
        .all()
    )
    return [recipe_to_response(r) for r in rows]


def get_own_recipe(recipe_id: int, user: User, db: Session) -> Recipe:
    # Si la receta es de otra persona se responde 404, igual que si no existiera.
    row = db.query(Recipe).filter(Recipe.id == recipe_id, Recipe.user_id == user.id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Receta no encontrada")
    return row


@router.get("/{recipe_id}", response_model=RecipeResponse)
async def get_recipe(recipe_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return recipe_to_response(get_own_recipe(recipe_id, current_user, db))


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recipe(recipe_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(get_own_recipe(recipe_id, current_user, db))
    db.commit()
