from pydantic import BaseModel, Field, StringConstraints
from typing import Annotated, List, Optional

Short = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
Step = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1200)]
Meta = Optional[Annotated[str, StringConstraints(strip_whitespace=True, max_length=50)]]


class IngredientsRequest(BaseModel):
    # la descripción y los filtros: hasta 20 textos de hasta 300 caracteres
    ingredients: List[Short] = Field(min_length=1, max_length=20)
    # True para pedir otra receta distinta con el mismo pedido
    remix: bool = False


class RecipeSave(BaseModel):
    """Una receta que la persona quiere guardar en "Mis recetas"."""
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    description: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] = ""
    ingredients: List[Short] = Field(min_length=1, max_length=40)
    instructions: List[Step] = Field(min_length=1, max_length=30)
    cooking_time: Meta = None
    prep_time: Meta = None
    difficulty: Optional[Annotated[str, StringConstraints(strip_whitespace=True, max_length=20)]] = None
    servings: Optional[Annotated[str, StringConstraints(strip_whitespace=True, max_length=20)]] = None
    calories: Meta = None
    created_by_ai: bool = True


class RecipeResponse(BaseModel):
    id: Optional[int] = None
    name: str
    description: str
    ingredients: List[str]
    instructions: List[str]
    cooking_time: Optional[str] = None
    prep_time: Optional[str] = None
    difficulty: Optional[str] = None
    servings: Optional[str] = None
    calories: Optional[str] = None
    created_by_ai: bool = True

    model_config = {"from_attributes": True}
