from fastapi import FastAPI
from router.expenses import router as expenses_router
from router.users import router as users_router

app = FastAPI()


app.include_router(expenses_router)

app.include_router(users_router)


@app.get("/")
def hello_world():
    return {"Hello": "World"}
