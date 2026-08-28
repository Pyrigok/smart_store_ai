from app.ai.langchain_agent import LangChainAgent

agent = LangChainAgent()

response = agent.run(
    "Tell me the price of product 2 and calculate its discounted price."
)

print("\nFINAL ANSWER:")
print(response.content)
