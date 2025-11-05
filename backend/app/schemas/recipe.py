from pydantic import BaseModel
from typing import List, Optional

class IngredientsRequest(BaseModel):
    ingredients: List[str]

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

