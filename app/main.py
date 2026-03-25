from fastapi import FastAPI
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles

from app.routes import router


load_dotenv()

app = FastAPI(title="AI Blog Generator", version="1.0.0")
app.include_router(router)
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")

