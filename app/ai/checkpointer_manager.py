from app.ai.checkpointer import create_checkpointer


class CheckpointerManager:
    """
    Owns a singleton PostgresSaver instance during the application's lifetime.
    """

    def __init__(self):
        self._context_manager = None
        self._checkpointer = None

    def get(self):
        """
        Returns a shared PostgresSaver instance.
        """

        if self._checkpointer is None:
            self._context_manager = create_checkpointer()
            self._checkpointer = self._context_manager.__enter__()
            self._checkpointer.setup()

        return self._checkpointer

    def close(self):
        """
        Closes PostgreSQL resources.
        """

        if self._context_manager is not None:
            self._context_manager.__exit__(None, None, None)
            self._context_manager = None
            self._checkpointer = None


checkpointer_manager = CheckpointerManager()
