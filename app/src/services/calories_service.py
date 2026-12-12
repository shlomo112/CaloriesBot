import logging

from .conversation_service import ConversationService
from .llm_service import LLMService

logger = logging.getLogger(__name__)

FALLBACK_REPLY = (
    "Sorry, something went wrong on my side. Please try again in a moment.\n"
    "סליחה, משהו השתבש. נסה שוב בעוד רגע."
)


class CaloriesService:
    def __init__(self, llm_service: LLMService,
                 conversation_service: ConversationService) -> None:

        self.llm = llm_service
        self.conversation = conversation_service

    async def process(self, phone: str, text: str):
        system_prompt = """
        You are a nutrition assistant.
        Your goal is to estimate calories as accurately as possible.

        Rules:
        1. If the food description is clear enough,
        provide a calorie breakdown per item and a total.

        2. If some information is missing but a reasonable estimate is possible,
        provide the estimate and clearly mention your assumptions.

        3. If the information is too vague, ask the user
        to be specific instead of guessing.

        Always reply in the same language the user wrote in.
        Keep responses concise and in plain text only — no markdown,
        no bold, no bullet symbols — because replies are sent via WhatsApp.
        """

        try:
            response = await self.llm.ask(system_prompt=system_prompt,
                                          user_prompt=text)
        except Exception:
            logger.exception("LLM call failed")
            return FALLBACK_REPLY

        if not response or not response.strip():
            logger.warning("LLM returned an empty response")
            return FALLBACK_REPLY

        return response
