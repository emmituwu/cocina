"""
Funciones auxiliares reutilizables
"""
from app.schemas.auth import UserResponse
from app.schemas.recipe import RecipeResponse
from app.models.models import User, Recipe

def user_to_response(user: User) -> UserResponse:
    """
    Convierte un modelo User a UserResponse
    """
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name
    )

def recipe_to_response(recipe: Recipe) -> RecipeResponse:
    """
    Convierte un modelo Recipe a RecipeResponse
    """
    return RecipeResponse(
        id=recipe.id,
        name=recipe.name,
        description=recipe.description,
        ingredients=recipe.ingredients.split(",") if recipe.ingredients else [],
        instructions=recipe.instructions.split("|") if recipe.instructions else [],
        cooking_time=recipe.cooking_time,
        prep_time=recipe.prep_time,
        difficulty=recipe.difficulty,
        servings=recipe.servings,
        calories=recipe.calories,
        created_by_ai=recipe.created_by_ai
    )

