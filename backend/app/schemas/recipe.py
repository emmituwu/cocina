from pydantic import BaseModel, Field, StringConstraints
from typing import Annotated, List, Optional

class IngredientsRequest(BaseModel):
    # la descripción y los filtros: hasta 20 textos de hasta 300 caracteres
    ingredients: List[Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]] = Field(
        min_length=1, max_length=20
    )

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

