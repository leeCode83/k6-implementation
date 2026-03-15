from pydantic import BaseModel
from typing import Optional

class Book(BaseModel):
    id: str
    title: str
    author: str
    year: int

class BookSummary(BaseModel):
    id: str
    title: str

class BookCreate(BaseModel):
    title: str
    author: str
    year: int

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    year: Optional[int] = None
