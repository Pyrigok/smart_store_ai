
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.ai.checkpointer_manager import checkpointer_manager
from app.ai.async_checkpointer_manager import async_checkpointer_manager
from app.ai.async_graph import build_async_graph
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await async_checkpointer_manager.get()
        app.state.async_graph = await build_async_graph()

        yield
    finally:
        app.state.async_graph = None

        await async_checkpointer_manager.close()
        checkpointer_manager.close()


app = FastAPI(lifespan=lifespan)

app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(health_router)
