import base64
from datetime import date
import enum
from functools import lru_cache
from typing import Annotated, Any, Literal

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Path,
    Query,
    UploadFile,
    status,
)
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    LengthFinishReasonError,
    OpenAI,
    OpenAIError,
)
from pydantic import BaseModel, Field, ValidationError, ValidationInfo, field_validator
from sqlmodel import select

from dependencies import OpenAIDep, SessionDep
from models.expenses import Expense, ExpenseCreate, ExpenseUpdate
# from settings.openai_settings import openai_settings

router = APIRouter(tags=["Expenses"])


@router.get("/expenses")
def expenses_list(
    # min_price: float | None = None,
    session: SessionDep,
    min_price: float | None = Query(default=None, gt=0),
):
    statement = select(Expense)
    if min_price is not None:
        statement = select(Expense).where(Expense.item_price >= min_price)
    return session.exec(statement).all()
    # pagination !!!!!   limit (50 item)      skip (start point)


@router.get("/expenses/{id}")
def expenses_detail(
    session: SessionDep,
    id: int = Path(gt=0, le=99999),
):
    statement = select(Expense).where(Expense.id == id)
    expense = session.exec(statement).first()
    if expense is not None:
        return expense

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail=f"Expense with id {id} not found!"
    )


@router.post("/expenses")
def expenses_create(
    session: SessionDep,
    expense: ExpenseCreate,
):
    db_expense = Expense(**expense.model_dump())
    session.add(db_expense)
    session.commit()
    session.refresh(db_expense)
    return db_expense


@router.patch("/expenses/{id}")
def expenses_update(
    session: SessionDep,
    id: int,
    expense: ExpenseUpdate,
):
    # select the expense from database
    statement = select(Expense).where(Expense.id == id)
    db_expense = session.exec(statement).first()
    # raise exception if expense not exist
    if db_expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id {id} not found!",
        )

    db_expense.sqlmodel_update(expense.model_dump(exclude_none=True))
    session.add(db_expense)
    session.commit()
    session.refresh(db_expense)
    return db_expense


@router.delete("/expenses/{id}")
def expenses_delete(
    id: int,
    session: SessionDep,
):
    # Prepare commands
    # select the expense from database
    statement = select(Expense).where(Expense.id == id)
    db_expense = session.exec(statement).first()
    # raise exception if expense not exist
    if db_expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id {id} not found!",
        )
    session.delete(db_expense)
    session.commit()


# --------------------------------------------------------------------------- #
# AI-assisted expense extraction
# --------------------------------------------------------------------------- #


CategoryEnum = Literal[
    "food",
    "transportation",
    "entertainment",
    "others"
]
class ExpenseTextExtractionRequest(BaseModel):
    text : str = Field(min_length=30)

class ExpenseSchema(BaseModel):
    label: str = Field(description="The label of the expense item.")
    expense_date: str = Field(description="The actual date of the expense, return today date if can not be extracted.")
    item_price: float = Field(description="return only the price of the item as numerical value, do not return currency.")
    currency: str = Field(description="the actual currency provided by the user, use ILS if the user did not mention it.")
    amount: int = Field(description="Amount of the items purchased, use one 1 if not present.")
    unit: str = Field(description="The unit of the ammount, ie. KG, Litre, ...f")
    category: CategoryEnum = Field(description="Try to extract the category based on the nature of the item.")


class ExpenseSchemaList(BaseModel):
    items: list[ExpenseSchema] = Field(description="the expenses that have been mentioned by the user.")

@router.post(
    "/expenses/from-text"
)
def create_expenses_from_text(
    session: SessionDep,
    client: OpenAIDep,
    request: ExpenseTextExtractionRequest,
):

    response = client.chat.completions.parse(
        model= "gpt-4.1-mini",
        top_p= 0.9,
        temperature= 0.7,
        messages= [
            {
                "role": "system",
                "content": f"""You are a professional Text Summarizer, your main role is to summarize the text provided by the user. you need to extract the following data: headline, lead paragraph, tags , and main category (politics, sports, or entertainment).

                NOTE: today date is {date.today().isoformat()} 
                """
            },
            {
                "role": "user",
                "content": request.text
            }
        ],
        response_format=ExpenseSchemaList
    )
    print(response.choices[0].message.parsed)
    # list of expenses
    #  
    for expense in response.choices[0].message.parsed.items:
        db_expense = Expense(**expense.model_dump())
        session.add(db_expense)
        session.commit()
        session.refresh(db_expense)
    return {
        "response": response.choices[0].message.parsed
    }


@router.post(
    "/expenses/from-image"
)
def create_expenses_from_image(
    session: SessionDep,
    client: OpenAIDep,
    image: Annotated[UploadFile, File()],
 ):


    content_type = image.content_type.split(";")[0]
    bytes = image.file.read()
    data_url = f"data:{content_type};base64,{base64.b64encode(bytes).decode()}"

    response = client.chat.completions.parse(
        model= "gpt-4.1-mini",
        top_p= 0.9,
        temperature= 0.7,
        messages= [
            {
                "role": "system",
                "content": f"""You are a professional Text Summarizer, your main role is to summarize the text provided by the user. you need to extract the following data: headline, lead paragraph, tags , and main category (politics, sports, or entertainment).
                
                NOTE: today date is {date.today().isoformat()} 
                """
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": data_url,
                            "detail": "high"
                        } 
                    }
                ]
            }
        ],
        response_format=ExpenseSchemaList
    )
    return {
        "response": response.choices[0].message.parsed
    }

# DEFAULT_CURRENCY = "NIS"
# DEFAULT_UNIT = "piece"
# DEFAULT_LABEL = "Unnamed item"

# _BLANK_FALLBACKS = {
#     "currency": DEFAULT_CURRENCY,
#     "unit": DEFAULT_UNIT,
#     "label": DEFAULT_LABEL,
# }

# class ExtractedExpense(BaseModel):
#     """Mirrors the columns of `Expense` so the model fills exactly what we store."""

#     @field_validator("currency", "unit", "label", mode="after")
#     @classmethod
#     def _reject_blank(cls, value: str, info: ValidationInfo) -> str:
#         # Structured Outputs makes every field required, but the model can
#         # still answer with an empty string. Fall back instead of storing "".
#         stripped = value.strip()
#         if stripped:
#             return stripped
#         return _BLANK_FALLBACKS[info.field_name]


# class ExpenseTextExtractionRequest(BaseModel):
#     text: str = Field(min_length=3, max_length=4000)


# date.today().isoformat()

# message = completion.choices[0].message
# if message.refusal:
# message.parsed


# @router.post(
#     "/expenses/from-image",
#     response_model=list[Expense],
#     status_code=status.HTTP_201_CREATED,
# )
# def create_expenses_from_image(
#     session: SessionDep,
#     client: OpenAIDep,
#     image: Annotated[UploadFile, File()],
# ):
#     content_type = (image.content_type or "").split(";")[0].strip().lower()
#     if content_type not in ALLOWED_IMAGE_TYPES:
#         raise HTTPException(
#             status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
#             detail=f"Unsupported image type. Allowed: {sorted(ALLOWED_IMAGE_TYPES)}",
#         )

#     # This endpoint is a sync `def`, so FastAPI runs it in a worker thread and
#     # the blocking file read is safe here.
#     image_bytes = image.file.read()

#     # Vision input travels inside the message content as a base64 data URL —
#     # chat completions has no `files` parameter.
#     data_url = f"data:{content_type};base64,{base64.b64encode(image_bytes).decode()}"
#     user_content = [
#         {
#             "type": "text",
#             "text": "Extract every purchased line item from this receipt image.",
#         },
#         {"type": "image_url", "image_url": {"url": data_url, "detail": "high"}},
#     ]

