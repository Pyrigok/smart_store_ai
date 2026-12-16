from app.ai.langchain_agent import LangChainAgent

agent = LangChainAgent()

state = agent.run(
    "Tell me the price of product 2 and calculate its discounted price."
)

print("\nFINAL ANSWER:")
print(state.messages[-1].content)

print("\nCONVERSATION HISTORY:")

for i, message in enumerate(state.messages, start=1):
    print(f"\n{i}. {message.__class__.__name__}")
    print(message)