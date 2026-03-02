from pydantic import BaseModel , ConfigDict
from typing import List , TypeVar , Generic , Any

T = TypeVar('T')

class PaginationResult(BaseModel , Generic[T]):
    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)

    page: int
    page_size: int
    total: int
    total_pages: int
    items: List[T]
