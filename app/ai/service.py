from app.ai.client import client


class AIService:

    def ask(self, message: str) -> str:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=message,
        )
        return response.output_text
