from functools import lru_cache
from typing import Annotated

from fastapi import Depends, HTTPException, status
from openai import OpenAI
from sqlmodel import Session

from database import engine
from settings.ai_settings import ai_settings
# from settings.openai_settings import openai_settings


def create_session():
    with Session(bind=engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(create_session)]


def create_openai_client():
    try:
        client = OpenAI(
            api_key=ai_settings.OPENAI_API_KEY,
            base_url=ai_settings.OPENAI_BASE_URL,
        )
        return client
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create OpenAI client: {str(e)}",
        )


OpenAIDep = Annotated[OpenAI, Depends(create_openai_client)]