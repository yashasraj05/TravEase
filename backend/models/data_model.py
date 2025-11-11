from pydantic import BaseModel
from typing import Optional, List

# class TravelCombo(BaseModel):
#     id: int
#     title: str
#     description: str
#     category: str
#     base_price: float 
#     inclusions: Optional[List[str]] = []
#     created_at: str


class TravelCombo(BaseModel):

    title: str
    description: str
    category: str
    base_price: float
    inclusions: str  # Comma-separated or JSON string
    created_at: str
