from openai import AsyncOpenAI


class OpenAIClient:
    def __init__(self, api_key: str, model: str = "gpt-5-mini") -> None:
        self.client = AsyncOpenAI(api_key=api_key, timeout=60.0, max_retries=2)
        self.model = model

    async def close(self) -> None:
        await self.client.close()

    async def chat(self, system_prompt: str, user_prompt: str) -> str:
        response = await self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]
        )
        return response.output_text
