from app.ai.checkpointer import create_async_checkpointer


class AsyncCheckpointerManager:
    """
    Manages a shared asynchronous PostgreSQL checkpointer
    during the application's lifetime.
    """

    def __init__(self):
        self._context_manager = None
        self._checkpointer = None

    async def get(self):
        """
        Returns a shared asynchronous PostgresSaver instance.
        """
        if self._checkpointer is None:
            self._context_manager = create_async_checkpointer()
            self._checkpointer = await self._context_manager.__aenter__()
            await self._checkpointer.setup()

        return self._checkpointer

    async def close(self):
        """
        Closes asynchronous PostgreSQL resources.
        """
        if self._context_manager is not None:
            await self._context_manager.__aexit__(None, None, None)
            self._context_manager = None
            self._checkpointer = None


async_checkpointer_manager = AsyncCheckpointerManager()
