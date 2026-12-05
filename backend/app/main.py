from contextlib import asynccontextmanager

import ollama
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import report_files_router, reports_router
from app.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with ollama.AsyncClient(settings.OLLAMA_URL) as async_llm_client:
        app.state.ollama = async_llm_client
        yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://localhost:80",
        "http://127.0.0.1",
        "http://127.0.0.1:80",
    ],
    allow_credentials=False,
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

app.include_router(report_files_router, prefix="/api/v1")
app.include_router(reports_router, prefix="/api/v1")
