from schemas import BookSummary, Book, BookCreate, BookUpdate
import os 
from supabase import create_client, Client
from dotenv import load_dotenv
from typing import List, Optional

load_dotenv()

url: str = os.getenv("SUPABASE_URL")
key: str = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(url, key)

class BookService:
    def __init__(self, supabase: Client):
        self.supabase = supabase

    def get_all_books(self) -> List[BookSummary]:
        response = self.supabase.table("books").select("*").execute()
        if not response.data:
            return []
        return response.data

    def get_book_by_id(self, book_id: str) -> Optional[Book]:
        response = self.supabase.table("books").select("*").eq("id", book_id).execute()
        if response.data:
            return response.data[0]
        return None
            
    def create_book(self, book: BookCreate):
        response = self.supabase.table("books").insert(book.model_dump()).execute()
        if response.data:
            return response.data[0]
        raise ValueError("Failed to create book")

    def create_book_batch(self, books: List[BookCreate]):
        data_to_insert = [book.model_dump() for book in books]
        response = self.supabase.table("books").insert(data_to_insert).execute()
        if response.data:
            return response.data
        raise ValueError("Failed to create books")

    def update_book(self, book_id: str, book: BookUpdate):
        response = self.supabase.table("books").update(book.model_dump(exclude_unset=True)).eq("id", book_id).execute()
        if response.data:
            return response.data[0]
        return None

    def delete_book(self, book_id: str):
        response = self.supabase.table("books").delete().eq("id", book_id).execute()
        if response.data:
            return response.data[0]
        return None

book_service = BookService(supabase)

    