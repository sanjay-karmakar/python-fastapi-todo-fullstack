from fastapi import FastAPI, Request
from app.database import Base, engine
from app.routers import auth, todos

# For templating
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from fastapi.responses import RedirectResponse
from starlette import status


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
	# return templates.TemplateResponse(request=request, name="layout.html")
	return RedirectResponse(url="/todos/all-todos", status_code=status.HTTP_302_FOUND)


app.include_router(auth.router)
app.include_router(todos.router)
