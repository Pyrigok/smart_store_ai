from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.ai.checkpointer_manager import checkpointer_manager
from app.ai.async_checkpointer_manager import async_checkpointer_manager
from app.api.chat import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await async_checkpointer_manager.get()

    try:
        yield
    finally:
        await async_checkpointer_manager.close()
        checkpointer_manager.close()


app = FastAPI(lifespan=lifespan)

app.include_router(router)
