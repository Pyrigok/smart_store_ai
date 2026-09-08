from app.ai.graph import build_graph


graph = build_graph()


class MemoryService:
    """
    Provides helper methods for reading and modifying
    LangGraph conversation memory.
    """

    @staticmethod
    def _config(thread_id: str):
        return {
            "configurable": {
                "thread_id": thread_id,
            }
        }

    @classmethod
    def get_state(cls, thread_id: str):
        """
        Returns the current graph state for a thread.
        """

        return graph.get_state(cls._config(thread_id))

    @classmethod
    def clear_thread(cls, thread_id: str):
        """
        Clears conversation history for a thread.
        """

        graph.update_state(
            cls._config(thread_id),
            {"messages": []},
        )
