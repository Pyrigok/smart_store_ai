from langchain_openai import ChatOpenAI
from langchain_core.messages import ToolMessage

from app.ai.tools import TOOLS
from app.settings import settings


model = ChatOpenAI(
    model="gpt-4.1-mini",
    api_key=settings.OPENAI_API_KEY,
)

model_with_tools = model.bind_tools(
    list(TOOLS.values())
)


# user_message = "Show me product 2."
user_message = "Tell me the price of product 2 and calculate its discounted price."


response = model_with_tools.invoke(
    user_message
)

print("FIRST RESPONSE:")
print(response)


tool_messages = []

for tool_call in response.tool_calls:

    tool = TOOLS[tool_call["name"]]

    result = tool.invoke(
        tool_call["args"]
    )

    tool_messages.append(
        ToolMessage(
            content=str(result),
            tool_call_id=tool_call["id"],
        )
    )


print("TOOL MESSAGES:")
print(tool_messages)


final_response = model_with_tools.invoke(
    [
        user_message,
        response,
        *tool_messages,
    ]
)


print("FINAL RESPONSE:")
print(final_response)