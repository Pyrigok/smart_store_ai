from langchain_core.messages import BaseMessage, HumanMessage


class ConversationService:
    """
    Stores conversation history for multiple chat sessions.

    Each conversation is identified by a thread_id.
    This is a temporary in-memory implementation before
    introducing LangGraph MemorySaver.
    """

    def __init__(self):
        self._threads: dict[str, list[BaseMessage]] = {}

    def add_user_message(
        self,
        thread_id: str,
        content: str,
    ):
        """
        Adds a user message to a conversation.
        """

        messages = self._threads.setdefault(thread_id, [])

        messages.append(
            HumanMessage(content=content)
        )

    def get_state(self, thread_id: str):
        """
        Returns the current graph state for a conversation.
        """

        return {
            "messages": self._threads.setdefault(thread_id, [])
        }

    def update(
        self,
        thread_id: str,
        messages: list[BaseMessage],
    ):
        """
        Saves the updated conversation history.
        """

        self._threads[thread_id] = messages

    def clear(self, thread_id: str):
        """
        Clears a conversation.
        """

        self._threads.pop(thread_id, None)

    def clear_all(self):
        """
        Removes every conversation.
        """

        self._threads.clear()
