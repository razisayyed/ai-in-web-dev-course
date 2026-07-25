from enum import Enum

from pydantic import BaseModel, Field


# {
#     "id": 1,
#     "title": "The Great Gatsby",
#     "author": "F. Scott Fitzgerald",
#     "published_year": 1925,
#     "genre": "Novel",
#     "book_type": "Printed",
# },


class BookType(str, Enum):
    PRINTED = "Printed"
    EBOOK = "E-book"


class BookCreate(BaseModel):
    title: str = Field(max_length=100)
    author: str
    published_year: int = Field(gt=1900, le=2026)
    genre: str
    book_type: BookType


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=100)
    author: str | None = None
    published_year: int | None = Field(default=None, gt=1900, le=2026)
    genre: str | None = None
    book_type: BookType | None = None


class BookPublic(BookCreate):
    id: int
