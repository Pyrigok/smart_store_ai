from app.ai.graph import build_graph

graph = build_graph()


class MemoryService:
    """
    Provides helper methods for reading and modifying
    LangGraph conversation memory stored in PostgreSQL.
    """

    @staticmethod
    def _config(
        thread_id: str,
        checkpoint_id: str | None = None,
    ):
        config = {
            "configurable": {
                "thread_id": thread_id,
            }
        }

        if checkpoint_id is not None:
            config["configurable"]["checkpoint_id"] = checkpoint_id

        return config

    @classmethod
    def get_state(cls, thread_id: str):
        """
        Returns the latest StateSnapshot for a thread.
        """

        return graph.get_state(cls._config(thread_id))

    @classmethod
    def get_latest_checkpoint(cls, thread_id: str):
        """
        Alias for get_state().
        """

        return cls.get_state(thread_id)

    @classmethod
    def get_checkpoint(
        cls,
        thread_id: str,
        checkpoint_id: str,
    ):
        """
        Returns a specific checkpoint.
        """

        return graph.get_state(
            cls._config(thread_id, checkpoint_id)
        )

    @classmethod
    def get_history(cls, thread_id: str):
        """
        Returns checkpoint history (newest first).
        """

        return list(
            graph.get_state_history(cls._config(thread_id))
        )

    @classmethod
    def get_history_oldest_first(cls, thread_id: str):
        """
        Returns checkpoint history (oldest first).
        """

        return list(reversed(cls.get_history(thread_id)))

    @classmethod
    def get_messages(cls, thread_id: str):
        """
        Returns messages from the latest checkpoint.

        Returns an empty list when the thread has no checkpoints
        or does not contain messages.
        """
        snapshot = cls.get_latest_checkpoint(thread_id)

        if snapshot is None:
            return []

        return snapshot.values.get("messages", [])

    @classmethod
    def get_metadata(cls, thread_id: str):
        """
        Returns metadata from the latest checkpoint.
        """

        snapshot = cls.get_latest_checkpoint(thread_id)

        if snapshot is None:
            return {}

        return snapshot.metadata

    @classmethod
    def messages_count(cls, thread_id: str):
        """
        Returns number of stored messages.
        """

        return len(cls.get_messages(thread_id))

    @classmethod
    def clear_thread(cls, thread_id: str):
        """
        Clears conversation memory for a thread.
        """

        graph.update_state(
            cls._config(thread_id),
            {"messages": []},
        )
