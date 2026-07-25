from fastapi import APIRouter, HTTPException, status

from database import books
from schema.books import BookCreate, BookPublic, BookUpdate


router = APIRouter(tags=["Books"])


@router.get("/books")
def books_list():
    return books


@router.get("/books/{book_id}")
def books_detail(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Book with id {book_id} not found!",
    )


@router.post("/books", response_model=BookPublic)
def books_create(book: BookCreate):
    new_id = max(book["id"] for book in books) + 1  # type: ignore
    new_book = book.model_dump()
    new_book["id"] = new_id
    books.append(new_book)

    return new_book


@router.patch("/books/{book_id}")
def books_update(book_id: int, new_book: BookUpdate):
    for book in books:
        if book["id"] == book_id:
            book.update(new_book.model_dump(exclude_none=True))
            return book

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Book with id {book_id} not found!",
    )


@router.delete("/books/{book_id}")
def books_delete(book_id: int):
    for index, book in enumerate(books):
        if book["id"] == book_id:
            del books[index]
            # books.pop(index)
