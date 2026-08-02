import contextlib

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import create_db_tables, seed_db
from router.expenses import router as expenses_router
from settings.general_settings import general_settings


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code
    create_db_tables()
    seed_db()
    yield
    print("#################################")
    print("APPLICATION SHUTDOWN")
    print("#################################")
    # Shutdown code


app = FastAPI(
    title=general_settings.APP_TITLE,
    version=general_settings.VERSION,
    lifespan=lifespan,
    # servers=[
    #     {
    #         "url": "http://localhost:8000",
    #         "description": "Production environment",
    #     },
    # ],
)

# 1. Define allowed origins (replace with your frontend domains)
origins = [
    "http://localhost:5173",
]

# 2. Add CORSMiddleware to your FastAPI application
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # Allows specific origins
    allow_credentials=True,  # Allows cookies and auth headers
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, OPTIONS, etc.)
    allow_headers=["*"],  # Allows all custom and standard headers
)


app.include_router(expenses_router)


@app.get("/")
def hello_world():
    return {"Hello": "World"}
