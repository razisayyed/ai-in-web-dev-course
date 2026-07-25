from sqlmodel import SQLModel, Session, create_engine, select, func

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


def seed_db():
    from models.expenses import Expense  # noqa: F401

    with Session(bind=engine) as session:
        # statement
        # statement = select(Expense)      # BAD STATEMEMT
        statement = select(func.count()).select_from(Expense)
        # execute statement
        expense_count = session.exec(statement).first()
        if expense_count is not None and expense_count > 0:
            return

        session.add_all(
            [
                Expense(
                    id=None,
                    label="Bread",
                    expense_date="2026-07-05",
                    item_price=3,
                    currency="NIS",
                    amount=1,
                    unit="KG",
                    category="food",
                ),
                Expense(
                    id=None,
                    label="Milk",
                    expense_date="2026-07-05",
                    item_price=5.5,
                    currency="NIS",
                    amount=2,
                    unit="Littre",
                    category="food",
                ),
            ]
        )
        session.commit()
