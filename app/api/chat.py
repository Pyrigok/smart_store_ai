from fastapi import APIRouter
from langchain_core.messages import HumanMessage, AIMessage

from app.ai.client import client
from app.ai.memory_service import MemoryService
from app.ai.schema import function_to_tool
from app.ai.service import AIService
from app.ai.state import AgentState
from app.ai.tools import TOOLS
from app.schemas import ChatRequest, ChatResponse
from app.ai.agent import Agent

from app.ai.graph import build_graph

router = APIRouter()
service = AIService()
agent = Agent()

graph = build_graph()


@router.post(
    "/chat",
    response_model=ChatResponse
)
async def chat(request: ChatRequest):
    answer = service.ask(request.message)
    return ChatResponse(
        response=answer
    )


@router.post("/debug-state")
async def debug_state(request: ChatRequest):
    state = AgentState(request.message)

    state.add_tool_call(
        name="get_product",
        arguments='{"product_id": 2}',
        call_id="call_123",
    )

    state.add_tool_result(
        call_id="call_123",
        result={
            "id": 2,
            "name": "Dell XPS",
            "price": 1800,
            "stock": 8,
        },
    )

    state.add_assistant_message(
        "Product 2 is Dell XPS. "
        "The price is $1800 and there are 8 items in stock."
    )

    return {
        "messages": state.messages
    }


@router.post("/debug-agent-state")
async def debug_agent_state(request: ChatRequest):
    """
    Demonstrates the complete tool execution cycle.

    The endpoint sends a user message to the LLM, processes
    the requested tool, sends the tool result back to the LLM,
    and returns the final response together with the internal
    agent state.
    """

    state = AgentState(request.message)

    tools = [
        function_to_tool(function)
        for function in TOOLS.values()
    ]

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=request.message,
        tools=tools,
    )

    has_tool_calls = False

    for item in response.output:
        if item.type != "function_call":
            continue

        has_tool_calls = True

        state.add_openai_tool_call(item)

        service.execute_tool_call(
            state=state,
            tool_call=item,
        )

    if not has_tool_calls:
        state.add_assistant_message(response.output_text)

        return {
            "messages": state.messages,
        }

    tool_outputs = state.get_tool_outputs()

    response = client.responses.create(
        model="gpt-4.1-mini",
        previous_response_id=response.id,
        input=tool_outputs,
        tools=tools,
    )

    state.add_assistant_message(response.output_text)

    return {
        "messages": state.messages,
        "response": response.output_text,
    }


@router.post("/debug-openai")
async def debug_openai(request: ChatRequest):
    """
    Sends a message directly to the LLM and returns
    the raw structure of the OpenAI response.

    This endpoint is used for learning and debugging.
    It allows us to inspect how the LLM represents
    normal responses and tool calls.
    """

    tools = [
        function_to_tool(function)
        for function in TOOLS.values()
    ]

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=request.message,
        tools=tools,
    )

    return {
        "response_id": response.id,
        "output": [
            {
                "type": item.type,
                "name": getattr(item, "name", None),
                "arguments": getattr(item, "arguments", None),
                "call_id": getattr(item, "call_id", None),
            }
            for item in response.output
        ],
    }


@router.post(
    "/agent",
    response_model=ChatResponse,
)
async def agent_chat(request: ChatRequest):

    config = {
        "configurable": {
            "thread_id": request.thread_id,
            "customer_id": request.customer_id,
            "language": request.language,
        }
    }

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content=request.message
                )
            ]
        },
        config=config,
    )

    def get_last_ai_message(messages):
        """
        Returns the last AIMessage from the conversation history.
        """

        for message in reversed(messages):
            if isinstance(message, AIMessage):
                return message

        raise RuntimeError("AIMessage not found.")

    last_ai = get_last_ai_message(result["messages"])

    return ChatResponse(
        response=last_ai.content
    )


@router.get("/agent/history/{thread_id}")
async def get_history(thread_id: str):
    """
    Returns conversation history for a thread.
    """

    state = MemoryService.get_state(thread_id)

    messages = state.values.get("messages", [])

    history = []

    for message in messages:
        history.append(
            {
                "type": message.__class__.__name__,
                "content": message.content,
            }
        )

    return {
        "thread_id": thread_id,
        "messages": history,
    }


# for devs only
@router.get("/agent/checkpoints/{thread_id}")
async def get_checkpoints(thread_id: str):
    """
    Returns checkpoint history for a conversation thread.
    """

    snapshots = list(
        graph.get_state_history(
            {
                "configurable": {
                    "thread_id": thread_id,
                }
            }
        )
    )

    result = []

    for snapshot in snapshots:
        result.append(
            {
                "checkpoint_id": snapshot.config["configurable"]["checkpoint_id"],
                "messages": len(
                    snapshot.values.get("messages", [])
                ),
            }
        )

    for snapshot in snapshots:
        print("\nCHECKPOINT")
        print("ID:", snapshot.config["configurable"]["checkpoint_id"])
        print("Metadata:", snapshot.metadata)
        print("Messages:")

        for message in snapshot.values.get("messages", []):
            print(
                f"- {message.__class__.__name__}: "
                f"{message.content}"
            )
        print("END CHECKPOINT\n")

    return {
        "thread_id": thread_id,
        "count": len(result),
        "checkpoints": result,
    }
