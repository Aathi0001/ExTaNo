
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.databases.connection import engine
from app.databases.base import Base

# Import all ORM models
from app.models import core, expense, notes, task

from app.routers.router import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="ExTaNo API", version="1.0.0", lifespan=lifespan)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200", "http://10.86.200.218:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "ExTaNo API is running"}


app.include_router(router)

