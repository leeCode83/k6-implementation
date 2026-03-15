import pytest
from unittest.mock import MagicMock
from schemas import BookCreate, BookUpdate
from service import BookService

@pytest.fixture
def mock_supabase():
    """Fixture to create a mock of the Supabase client"""
    return MagicMock()

@pytest.fixture
def book_service(mock_supabase):
    """Fixture to inject the mock supabase client into the BookService"""
    return BookService(supabase=mock_supabase)

# =======================
# get_all_books endpoints
# =======================
def test_get_all_books_success(book_service, mock_supabase):
    # Setup mock return data
    mock_supabase.table().select().execute.return_value.data = [
        {"id": "11111111-1111-1111-1111-111111111111", "title": "Buku 1", "author": "Penulis 1", "year": 2021}
    ]
    
    books = book_service.get_all_books()
    assert len(books) == 1
    assert books[0]["id"] == "11111111-1111-1111-1111-111111111111"

def test_get_all_books_empty(book_service, mock_supabase):
    # Setup mock return data empty
    mock_supabase.table().select().execute.return_value.data = []
    
    books = book_service.get_all_books()
    assert isinstance(books, list)
    assert len(books) == 0

# =======================
# get_book_by_id endpoints
# =======================
def test_get_book_by_id_success(book_service, mock_supabase):
    mock_supabase.table().select().eq().execute.return_value.data = [
        {"id": "22222222-2222-2222-2222-222222222222", "title": "Buku 2", "author": "Penulis 2", "year": 2022}
    ]
    
    book = book_service.get_book_by_id("22222222-2222-2222-2222-222222222222")
    assert book is not None
    assert book["id"] == "22222222-2222-2222-2222-222222222222"

def test_get_book_by_id_not_found(book_service, mock_supabase):
    mock_supabase.table().select().eq().execute.return_value.data = []
    
    book = book_service.get_book_by_id("99999999-9999-9999-9999-999999999999")
    assert book is None

# =======================
# create_book endpoints
# =======================
def test_create_book_success(book_service, mock_supabase):
    mock_supabase.table().insert().execute.return_value.data = [
        {"id": "33333333-3333-3333-3333-333333333333", "title": "Buku Baru", "author": "Author 3", "year": 2023}
    ]
    
    book_data = BookCreate(title="Buku Baru", author="Author 3", year=2023)
    book = book_service.create_book(book_data)
    assert book is not None
    assert book["id"] == "33333333-3333-3333-3333-333333333333"
    assert book["title"] == "Buku Baru"

def test_create_book_failure(book_service, mock_supabase):
    mock_supabase.table().insert().execute.return_value.data = []
    
    book_data = BookCreate(title="Buku Baru", author="Author 3", year=2023)
    
    # Asserting ValueError is raised correctly on failure
    with pytest.raises(ValueError, match="Failed to create book"):
        book_service.create_book(book_data)

# =======================
# create_book_batch endpoints
# =======================
def test_create_book_batch_success(book_service, mock_supabase):
    mock_supabase.table().insert().execute.return_value.data = [
        {"id": "44444444-4444-4444-4444-444444444444", "title": "Batch Buku 1", "author": "Batch Author", "year": 2023},
        {"id": "55555555-5555-5555-5555-555555555555", "title": "Batch Buku 2", "author": "Batch Author", "year": 2023}
    ]
    
    books_data = [
        BookCreate(title="Batch Buku 1", author="Batch Author", year=2023),
        BookCreate(title="Batch Buku 2", author="Batch Author", year=2023)
    ]
    
    books = book_service.create_book_batch(books_data)
    assert len(books) == 2
    assert books[0]["id"] == "44444444-4444-4444-4444-444444444444"
    assert books[1]["id"] == "55555555-5555-5555-5555-555555555555"

def test_create_book_batch_failure(book_service, mock_supabase):
    mock_supabase.table().insert().execute.return_value.data = []
    books_data = [BookCreate(title="Batch Buku 1", author="Batch Author", year=2023)]
    
    with pytest.raises(ValueError, match="Failed to create books"):
        book_service.create_book_batch(books_data)

# =======================
# update_book endpoints
# =======================
def test_update_book_success(book_service, mock_supabase):
    mock_supabase.table().update().eq().execute.return_value.data = [
        {"id": "11111111-1111-1111-1111-111111111111", "title": "Updated Title", "author": "Penulis 1", "year": 2021}
    ]
    
    update_data = BookUpdate(title="Updated Title")
    book = book_service.update_book("11111111-1111-1111-1111-111111111111", update_data)
    
    assert book is not None
    assert book["title"] == "Updated Title"

def test_update_book_not_found(book_service, mock_supabase):
    mock_supabase.table().update().eq().execute.return_value.data = []
    
    update_data = BookUpdate(title="Updated Title")
    book = book_service.update_book("99999999-9999-9999-9999-999999999999", update_data)
    
    assert book is None

# =======================
# delete_book endpoints
# =======================
def test_delete_book_success(book_service, mock_supabase):
    mock_supabase.table().delete().eq().execute.return_value.data = [
        {"id": "11111111-1111-1111-1111-111111111111", "title": "Buku Dihapus", "author": "Penulis 1", "year": 2021}
    ]
    
    book = book_service.delete_book("11111111-1111-1111-1111-111111111111")
    assert book is not None
    assert book["id"] == "11111111-1111-1111-1111-111111111111"

def test_delete_book_not_found(book_service, mock_supabase):
    mock_supabase.table().delete().eq().execute.return_value.data = []
    
    book = book_service.delete_book("99999999-9999-9999-9999-999999999999")
    assert book is None

# =======================
# general exceptions scenarios
# =======================
def test_database_connection_error(book_service, mock_supabase):
    # Simulate an arbitrary exception being raised by the database client
    mock_supabase.table().select().execute.side_effect = Exception("Connection Timeout")
    
    with pytest.raises(Exception, match="Connection Timeout"):
        book_service.get_all_books()
