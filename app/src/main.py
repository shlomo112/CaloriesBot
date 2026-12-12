from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api.webhook import router
from .dependencies import openai_client, whatsapp_handler
from .logger import setup_logging

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await whatsapp_handler.close()
    await openai_client.close()


app = FastAPI(lifespan=lifespan)
app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok"}
