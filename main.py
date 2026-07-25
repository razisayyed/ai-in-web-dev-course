from fastapi import FastAPI

from router.books import router as books_router

app = FastAPI()


app.include_router(books_router)


@app.get("/")
def hello_world():
    return {"Hello": "World"}
