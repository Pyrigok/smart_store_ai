from langchain_core.messages import BaseMessage, HumanMessage


class ConversationService:
    """
    Stores conversation history for a single chat session.

    This class is a temporary in-memory implementation used
    to understand how conversational memory works before
    introducing LangGraph MemorySaver.
    """

    def __init__(self):
        self.messages: list[BaseMessage] = []

    def add_user_message(self, content: str):
        """
        Appends a user message to the conversation history.
        """

        self.messages.append(
            HumanMessage(content=content)
        )

    def update(self, messages: list[BaseMessage]):
        """
        Replaces the conversation history with the latest graph state.
        """

        self.messages = messages

    def state(self):
        """
        Returns a GraphState-compatible dictionary.
        """

        return {
            "messages": self.messages
        }

    def clear(self):
        """
        Clears the current conversation history.
        """

        self.messages = []
