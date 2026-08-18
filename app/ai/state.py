from typing import Any


class AgentState:
    """
    Stores the current state of the AI agent during a conversation.

    The state contains the messages exchanged between the user,
    the assistant, and tools.

    We keep the state explicitly so that we can see and control
    how information flows through the agent. Later, this concept
    will become the foundation for implementing memory and
    state-based workflows with LangGraph.
    """

    def __init__(self, message: str):
        self.messages: list[dict[str, Any]] = [
            {
                "role": "user",
                "content": message,
            }
        ]

    def add_message(self, message: dict[str, Any]) -> None:
        """
        Adds a new message to the agent state.

        Messages can represent communication from the user,
        the assistant, or a tool.
        """

        self.messages.append(message)

    def add_tool_call(
            self,
            name: str,
            arguments: str,
            call_id: str,
    ) -> None:
        """
        Adds an assistant tool call to the agent state.

        A tool call represents a decision made by the LLM
        to execute a specific Python function.

        The call ID is used to associate the tool result
        with the original tool call.
        """

        self.messages.append(
            {
                "role": "assistant",
                "tool_call": {
                    "name": name,
                    "arguments": arguments,
                    "call_id": call_id,
                },
            }
        )

    def add_tool_result(
            self,
            call_id: str,
            result: Any,
    ) -> None:
        """
        Adds the result returned by a tool to the agent state.

        The call ID links the tool result to the assistant's
        original tool call. This allows the agent to keep track
        of which result belongs to which tool invocation.
        """

        self.messages.append(
            {
                "role": "tool",
                "tool_call_id": call_id,
                "content": result,
            }
        )

    def add_assistant_message(self, content: str) -> None:
        """
        Adds a final response from the LLM to the agent state.

        This message represents the assistant's response to the
        user after the agent has completed all required tool calls.
        """

        self.messages.append(
            {
                "role": "assistant",
                "content": content,
            }
        )

    def add_openai_tool_call(self, item: Any) -> None:
        """
        Adds a tool call returned by the OpenAI Responses API
        to the agent state.

        This method translates the OpenAI response object into
        our internal AgentState representation.

        Keeping this conversion inside the agent layer allows
        the rest of the application to work with our own state
        instead of depending directly on the OpenAI response format.
        """

        self.add_tool_call(
            name=item.name,
            arguments=item.arguments,
            call_id=item.call_id,
        )

    def get_tool_outputs(self) -> list[dict[str, Any]]:
        """
        Converts tool results stored in the agent state into the
        format expected by the OpenAI Responses API.

        This method keeps the internal AgentState representation
        separate from the external OpenAI API representation.
        """

        outputs = []

        for message in self.messages:
            if message.get("role") != "tool":
                continue

            outputs.append(
                {
                    "type": "function_call_output",
                    "call_id": message["tool_call_id"],
                    "output": str(message["content"]),
                }
            )

        return outputs

    def get_tool_outputs_since(
            self,
            start_index: int,
    ) -> list[dict[str, Any]]:
        """
        Converts tool results added after the specified message index
        into the format expected by the OpenAI Responses API.

        This allows the agent loop to send only newly generated
        tool results to the LLM.
        """

        outputs = []

        for message in self.messages[start_index:]:
            if message.get("role") != "tool":
                continue

            outputs.append(
                {
                    "type": "function_call_output",
                    "call_id": message["tool_call_id"],
                    "output": str(message["content"]),
                }
            )

        return outputs
