from fastapi import FastAPI
from database import Base, engine
from routers import auth, todos

app = FastAPI()

# Creates all tables defined in models.py if they don't exist yet
Base.metadata.create_all(engine)


@app.get("/")
async def root():
	return {"message": "Welcome to the FastAPI todo app!"}


app.include_router(auth.router)
app.include_router(todos.router)
