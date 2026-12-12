from .clients.openai_client import OpenAIClient
from .config import settings
from .services.calories_service import CaloriesService
from .services.conversation_service import ConversationService
from .services.llm_service import LLMService
from .services.whatsapp import WhatsAppHandler

# Created once and shared by all requests (each holds an HTTP connection pool)
openai_client = OpenAIClient(api_key=settings.openai_api_key)
whatsapp_handler = WhatsAppHandler(
    access_token=settings.whatsapp_access_token,
    phone_number_id=settings.whatsapp_phone_number_id,
    app_secret=settings.whatsapp_app_secret,
    api_version=settings.graph_api_version,
)
conversation_service = ConversationService()
llm_service = LLMService(openai_client)
calories_service = CaloriesService(llm_service, conversation_service)


def get_whatsapp_handler() -> WhatsAppHandler:
    return whatsapp_handler


def get_conversation_service() -> ConversationService:
    return conversation_service


def get_calories_service() -> CaloriesService:
    return calories_service
