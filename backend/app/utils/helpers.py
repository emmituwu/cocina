"""
Funciones auxiliares reutilizables
"""
import json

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


def dump_list(items: list[str]) -> str:
    """Guarda una lista como JSON: así un ingrediente con comas ("sal, pimienta") no se parte."""
    return json.dumps(items, ensure_ascii=False)


def load_list(value: str | None, old_separator: str) -> list[str]:
    """Lee una lista guardada como JSON. Las filas viejas usaban comas o "|"; también se leen."""
    if not value:
        return []
    try:
        items = json.loads(value)
        if isinstance(items, list):
            return [str(i) for i in items]
    except ValueError:
        pass
    return [part.strip() for part in value.split(old_separator) if part.strip()]


def recipe_to_response(recipe: Recipe) -> RecipeResponse:
    """
    Convierte un modelo Recipe a RecipeResponse
    """
    return RecipeResponse(
        id=recipe.id,
        name=recipe.name,
        description=recipe.description,
        ingredients=load_list(recipe.ingredients, ","),
        instructions=load_list(recipe.instructions, "|"),
        cooking_time=recipe.cooking_time,
        prep_time=recipe.prep_time,
        difficulty=recipe.difficulty,
        servings=recipe.servings,
        calories=recipe.calories,
        created_by_ai=recipe.created_by_ai
    )
