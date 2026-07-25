from sqlmodel import SQLModel, create_engine

from settings.database_settings import database_settings

# "mysql://dbadmin:adjkfha89kNN*Ljkd@databaseserver.najah.edu/demo_api_db"

engine = create_engine(
    database_settings.DATABASE_URL,
    echo=database_settings.ECHO,
    connect_args={"check_same_thread": False},
)


def create_db_tables():
    from models.expenses import Expense  # noqa: F401

    SQLModel.metadata.create_all(bind=engine)


expenses: list[dict] = [
    {
        "id": 101,
        "label": "Bread",
        "expense_date": "2026-07-05",
        "item_price": 3,
        "currency": "NIS",
        "amount": 1,
        "unit": "KG",
        "category": "food",
    },
    {
        "id": 100,  # Unique Identifier
        "label": "Milk",
        "expense_date": "2026-07-05",
        "item_price": 5.5,
        "currency": "NIS",
        "amount": 2,
        "unit": "Littre",
        "category": "food",
    },
]


books = [
    {
        "id": 1,
        "title": "The Great Gatsby",
        "author": "F. Scott Fitzgerald",
        "published_year": 1925,
        "genre": "Novel",
        "book_type": "Printed",
    },
    {
        "id": 2,
        "title": "To Kill a Mockingbird",
        "author": "Harper Lee",
        "published_year": 1960,
        "genre": "Novel",
        "book_type": "E-book",
    },
]

users = [
    {
        "id": 1,
        "username": "ahmad",
        "password": "123456",
    },
    {
        "id": 2,
        "username": "husam",
        "password": "654321",
    },
]
