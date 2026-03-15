import os
from fastapi import FastAPI, HTTPException, Request
from dotenv import load_dotenv
from typing import List
from contextlib import asynccontextmanager

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend
from fastapi_cache.decorator import cache

from schemas import Book, BookSummary, BookCreate, BookUpdate
from service import book_service

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    FastAPICache.init(InMemoryBackend())
    yield

app = FastAPI(lifespan=lifespan)

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/books", response_model=List[BookSummary])
@limiter.limit("100/minute")
@cache(expire=300)
def get_books(request: Request):
    try:
        return book_service.get_all_books()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/books/{id}", response_model=Book)
@limiter.limit("100/minute")
@cache(expire=300)
def get_book(id: str, request: Request):
    try:
        book = book_service.get_book_by_id(id)
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        return book
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/books")
def create_book(book: BookCreate):
    try:
        created_book = book_service.create_book(book)
        return {
            "message": "Book created successfully",
            "book": created_book
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/books/batch")
def create_books(books: List[BookCreate]):
    try:
        created_books = book_service.create_book_batch(books)
        return {
            "message": f"{len(created_books)} books created successfully",
            "books": created_books
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.patch("/books/{id}")
def update_book(id: str, book: BookUpdate):
    try:
        updated_book = book_service.update_book(id, book)
        if not updated_book:
            raise HTTPException(status_code=404, detail="Book not found")
        return {
            "message": "Book updated successfully",
            "book": updated_book
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/books/{id}")
def delete_book(id: str):
    try:
        deleted_book = book_service.delete_book(id)
        if not deleted_book:
            raise HTTPException(status_code=404, detail="Book not found")
        return {
            "message": "Book deleted successfully",
            "book": deleted_book
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
