from fastapi import FastAPI, Request
from database import Base, engine
from routers import auth, todos

# For templating
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI()

# Creates all tables defined in models.py if they don't exist yet
Base.metadata.create_all(engine)

# For templating
templates = Jinja2Templates(directory="app/templates")
# OR (dynamically using pathlib)
# from pathlib import Path
# BASE_DIR = Path(__file__).resolve().parent
# templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/")
async def root(request: Request):
	return templates.TemplateResponse(request=request, name="layout.html")


app.include_router(auth.router)
app.include_router(todos.router)
