from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.ai.checkpointer_manager import checkpointer_manager
from app.api.chat import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    checkpointer_manager.close()

app = FastAPI(lifespan=lifespan)

app.include_router(router)
