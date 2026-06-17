from pydantic import BaseModel
from typing import List


class UserProfile(BaseModel):
    age: int
    weight: float
    height: float

    goal: str
    diet_type: str

    allergies: List[str]