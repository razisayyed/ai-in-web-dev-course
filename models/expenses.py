from sqlmodel import Field, SQLModel


class Expense(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    label: str = Field(min_length=5)
    expense_date: str
    item_price: float
    currency: str
    amount: int
    unit: str
    category: str
