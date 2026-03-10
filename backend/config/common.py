import random
import string

from typing import Generic, TypeVar, Optional
from pydantic import BaseModel


def create_name_user() -> str:
    number = random.randint(1000, 9999)          
    letters = ''.join(random.choices(string.ascii_lowercase, k=2))
    return f"User{number}{letters}"


# API Response
T = TypeVar("T")

class APIResponse(BaseModel, Generic[T]):
    success: bool
    message: str
    data: Optional[T] = None